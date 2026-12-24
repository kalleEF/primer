"""Confirms references in public registries.

    python check_refs.py sources.json            check every source of a package
    python check_refs.py sources.json --write    also store the result in the file
    python check_refs.py --find "TITLE WORDS"    look up a reference and its DOI

Crossref confirms title, authors, year and position. OpenAlex and DataCite step in for DOIs that
Crossref does not know, and PubMed gives a second opinion when an entry in Crossref is incomplete.
OpenAlex and PubMed also report retractions and corrections. Sources without a DOI have to be
confirmed by hand on the page of the publisher. For a source whose text has not been read, the script
lists places where an open version may be found, such as a manuscript in a repository.

`--write` stores bad news as well: a source that no registry confirms becomes `open`, a retracted one
`retracted`. An earlier result stays if a registry did not answer.

Exit code: 0 everything confirmed, 1 at least one problem or open item, 2 registries not reachable.
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass, field
from pathlib import Path

from primer_format import load_json, save_json

CROSSREF = "https://api.crossref.org/works"
DATACITE = "https://api.datacite.org/dois"
OPENALEX = "https://api.openalex.org/works"
PUBMED = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

# Notices in PubMed that a reader has to know about
PUBMED_NOTICES = {
    "RetractionIn": "retracted",
    "ExpressionOfConcernIn": "expression of concern",
    "ErratumIn": "correction",
    "CorrectedandRepublishedIn": "corrected and republished",
}


UNKNOWN = "no registry knows this DOI"


class Unreachable(Exception):
    """A registry did not answer."""


# ------------------------------------------------------------------------------------------------
# Access to the registries
# ------------------------------------------------------------------------------------------------


class Web:
    """Fetches addresses slowly enough for the free limits of the registries."""

    def __init__(self, pause: float = 1.0) -> None:
        self.pause = pause
        self.last_call: dict[str, float] = {}

    def fetch(self, url: str) -> bytes | None:
        """Returns the content, or None if the registry does not know the item."""
        host = urllib.parse.urlsplit(url).netloc
        request = urllib.request.Request(url, headers={"User-Agent": "primer-reference-check/1.0"})
        for attempt in range(5):
            # Keep a minimum distance between two calls to the same host, longer after a refusal
            wait = self.last_call.get(host, 0) + self.pause * (1 + 2 * attempt) - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self.last_call[host] = time.monotonic()
            try:
                with urllib.request.urlopen(request, timeout=30) as reply:
                    return reply.read()
            except urllib.error.HTTPError as error:
                if error.code in (404, 410):
                    return None
                if error.code not in (429, 500, 502, 503, 504):
                    raise Unreachable(f"{host} answered with status {error.code}") from error
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                pass
        raise Unreachable(f"{host} did not answer")

    def json(self, url: str) -> dict | None:
        content = self.fetch(url)
        return None if content is None else json.loads(content)


@dataclass
class Record:
    """A reference as stored in a registry."""

    registry: str
    title: str
    authors: list[str]
    years: set[int]
    container: str = ""
    volume: str = ""
    issue: str = ""
    pages: str = ""
    doi: str = ""
    notices: list[str] = field(default_factory=list)


def crossref_record(item: dict) -> Record:
    """Reads one item from Crossref."""
    dates = [item.get(name, {}) for name in ("issued", "published-print", "published-online")]
    years = {
        date["date-parts"][0][0]
        for date in dates
        if date.get("date-parts") and date["date-parts"][0] and date["date-parts"][0][0]
    }
    people = item.get("author") or item.get("editor") or []
    title = html.unescape((item.get("title") or [""])[0])
    subtitle = html.unescape((item.get("subtitle") or [""])[0])
    if subtitle and plain(subtitle) not in plain(title):
        title = f"{title}: {subtitle}"
    notices = [
        f"{update.get('type', 'update').replace('_', ' ')}: doi {update.get('DOI', '')}"
        for update in item.get("updated-by") or []
        if update.get("type") != "new_version"
    ]
    return Record(
        registry="Crossref",
        title=title,
        authors=[person.get("family") or person.get("name") or "" for person in people],
        years=years,
        container=html.unescape((item.get("container-title") or [""])[0]),
        volume=item.get("volume") or "",
        issue=item.get("issue") or "",
        pages=item.get("page") or item.get("article-number") or "",
        doi=item.get("DOI", ""),
        notices=notices,
    )


def datacite_record(reply: dict) -> Record:
    """Reads one item from DataCite."""
    item = reply["data"]["attributes"]
    return Record(
        registry="DataCite",
        title=(item.get("titles") or [{}])[0].get("title", ""),
        authors=[person.get("familyName") or person.get("name", "") for person in item["creators"]],
        years={int(item["publicationYear"])} if item.get("publicationYear") else set(),
        doi=item.get("doi", ""),
    )


def openalex_record(work: dict) -> Record:
    """Reads one item from OpenAlex, which stores authors as `Given Family` or `Family, Given`."""
    people = [entry["author"].get("display_name") or "" for entry in work.get("authorships", [])]
    families = [
        person.split(",")[0] if "," in person else person.split()[-1] if person.split() else ""
        for person in people
    ]
    biblio = work.get("biblio") or {}
    first, last = biblio.get("first_page") or "", biblio.get("last_page") or ""
    source = (work.get("primary_location") or {}).get("source") or {}
    return Record(
        registry="OpenAlex",
        title=work.get("title") or "",
        authors=families,
        years={work["publication_year"]} if work.get("publication_year") else set(),
        container=source.get("display_name") or "",
        volume=biblio.get("volume") or "",
        issue=biblio.get("issue") or "",
        pages=f"{first}-{last}" if last and last != first else first,
        doi=(work.get("doi") or "").removeprefix("https://doi.org/"),
    )


def pubmed_id(doi: str, web: Web) -> str | None:
    """Finds the PubMed number of a DOI if there is exactly one."""
    term = urllib.parse.quote(f'"{doi}"[doi]')
    reply = web.json(f"{PUBMED}/esearch.fcgi?db=pubmed&retmode=json&term={term}")
    ids = reply["esearchresult"].get("idlist", []) if reply else []
    return ids[0] if len(ids) == 1 else None


def pubmed_record(doi: str, web: Web) -> Record | None:
    """Reads one item from PubMed."""
    number = pubmed_id(doi, web)
    if number is None:
        return None
    reply = web.json(f"{PUBMED}/esummary.fcgi?db=pubmed&retmode=json&id={number}")
    item = reply["result"][number] if reply else {}
    people = [author["name"] for author in item.get("authors", []) if author["authtype"] == "Author"]
    return Record(
        registry="PubMed",
        title=html.unescape(item.get("title", "")).rstrip("."),
        authors=[family_name(person) for person in people],
        years={int(year) for year in re.findall(r"^\d{4}", item.get("pubdate", ""))},
        container=item.get("fulljournalname", ""),
        volume=item.get("volume", ""),
        issue=item.get("issue", ""),
        pages=item.get("pages", ""),
        doi=doi,
    )


def look_up(doi: str, web: Web) -> tuple[Record | None, list[str]]:
    """Finds a DOI in the first registry that knows it, and names the registries without an answer."""
    quoted = urllib.parse.quote(doi, safe="")
    readers = [
        ("Crossref", f"{CROSSREF}/{quoted}", lambda reply: crossref_record(reply["message"])),
        ("OpenAlex", f"{OPENALEX}/doi:{quoted}", openalex_record),
        ("DataCite", f"{DATACITE}/{quoted}", datacite_record),
    ]
    silent = []
    for name, url, read in readers:
        try:
            if reply := web.json(url):
                return read(reply), silent
        except Unreachable:
            silent.append(name)
    if len(silent) == len(readers):
        raise Unreachable(", ".join(silent))
    return None, silent


def notices_elsewhere(doi: str, web: Web) -> list[str]:
    """Asks OpenAlex and PubMed for retractions and corrections."""
    notices = []
    work = web.json(f"{OPENALEX}/doi:{urllib.parse.quote(doi, safe='')}?select=is_retracted")
    if work and work.get("is_retracted"):
        notices.append("retracted (OpenAlex)")

    if number := pubmed_id(doi, web):
        content = web.fetch(f"{PUBMED}/efetch.fcgi?db=pubmed&retmode=xml&id={number}")
        for link in ElementTree.fromstring(content or b"<none/>").iter("CommentsCorrections"):
            if label := PUBMED_NOTICES.get(link.get("RefType", "")):
                notices.append(f"{label}: {(link.findtext('RefSource') or '').strip()}")
    return notices


def open_versions(doi: str, web: Web) -> list[str]:
    """Places that OpenAlex lists as open, for example a repository. Some of them offer no file."""
    work = web.json(f"{OPENALEX}/doi:{urllib.parse.quote(doi, safe='')}?select=locations") or {}
    found = []
    for location in work.get("locations") or []:
        address = location.get("pdf_url") or location.get("landing_page_url")
        if location.get("is_oa") and address:
            place = (location.get("source") or {}).get("display_name") or "unknown place"
            version = re.sub(r"([a-z])([A-Z])", r"\1 \2", location.get("version") or "version unknown")
            found.append(f"{address} ({place}, {version.lower()})")
    return found


def without_repeats(notices: list[str]) -> list[str]:
    """Drops a notice whose DOI an earlier notice already names."""
    kept: list[str] = []
    for notice in notices:
        dois = re.findall(r"10\.\d{4,}/[^\s;]+[^\s;.,]", notice)
        if not any(doi.lower() in earlier.lower() for doi in dois for earlier in kept):
            kept.append(notice)
    return kept


# ------------------------------------------------------------------------------------------------
# Comparison
# ------------------------------------------------------------------------------------------------


def plain(text: str) -> str:
    """Lower case letters and digits only, without accents and markup."""
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    text = unicodedata.normalize("NFKD", text.replace("ß", "ss").replace("ø", "o").replace("Ø", "O"))
    text = "".join(char for char in text if not unicodedata.combining(char)).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", text))


def same_title(one: str, other: str) -> bool:
    """Accepts small differences in spelling and a missing subtitle."""
    one, other = plain(one), plain(other)
    if not one or not other:
        return False
    shorter, longer = sorted((one, other), key=len)
    if len(shorter.split()) >= 3 and longer.startswith(shorter):
        return True
    return difflib.SequenceMatcher(None, one, other).ratio() >= 0.9


def family_name(author: str) -> str:
    """`van Doorslaer E` becomes `van doorslaer`."""
    return plain(re.sub(r"\s+[A-ZÄÖÜÅÉ][A-ZÄÖÜÅÉ-]{0,4}$", "", author.strip()))


def same_family(one: str, other: str) -> bool:
    """Accepts `Doorslaer` for `van Doorslaer`, because registries treat such parts differently."""
    return one == other or one.endswith(f" {other}") or other.endswith(f" {one}")


def same_pages(one: str, other: str) -> bool:
    """`504-15` and `504–515` name the same pages."""

    def full(pages: str) -> list[str]:
        parts = re.findall(r"[A-Za-z]*\d+", pages)
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            parts[1] = parts[0][: max(0, len(parts[0]) - len(parts[1]))] + parts[1]
        return parts

    return full(one) == full(other)


def differences(source: dict, record: Record) -> list[str]:
    """Lists what does not match between a source and its registry record."""
    found = []
    if not same_title(source["title"], record.title):
        found.append(f"title in the registry: {record.title}")

    authors = source.get("authors") or [""]
    if record.authors:
        expected = plain(record.authors[0])
        if not any(same_family(name, expected) for name in (family_name(authors[0]), plain(authors[0]))):
            found.append(f"first author in the registry: {record.authors[0]}")
        if len(record.authors) != len(authors) and authors[-1] != "et al.":
            found.append(f"{len(record.authors)} authors in the registry, {len(authors)} here")

    if record.years and source["year"] not in record.years:
        # Books often carry the year after their registration, so one year is a remark
        nearest = min(abs(source["year"] - year) for year in record.years)
        kind = "note, " if nearest == 1 else ""
        found.append(f"{kind}year in the registry: {', '.join(map(str, sorted(record.years)))}")

    for name in ("volume", "issue"):
        if source.get(name) and getattr(record, name) and source[name] != getattr(record, name):
            found.append(f"{name} in the registry: {getattr(record, name)}")
    if source.get("pages") and record.pages and not same_pages(source["pages"], record.pages):
        found.append(f"pages in the registry: {record.pages}")
    container = source.get("container")
    if container and record.container and not same_title(container, record.container):
        found.append(f"note, container in the registry: {record.container}")
    return found


# ------------------------------------------------------------------------------------------------
# Commands
# ------------------------------------------------------------------------------------------------


@dataclass
class Result:
    """What the registries say about a source."""

    status: str  # confirmed, open or retracted
    registry: str = ""
    remarks: list[str] = field(default_factory=list)
    notices: list[str] = field(default_factory=list)
    silent: list[str] = field(default_factory=list)  # registries that did not answer


def check_source(source: dict, web: Web) -> Result:
    """Compares one source with its registry record."""
    if missing := [name for name in ("title", "authors", "year") if not source.get(name)]:
        return Result("open", remarks=[f"the entry lacks {', '.join(missing)}"])
    if not source.get("doi"):
        page = source.get("url", "no address")
        return Result("open", remarks=[f"no DOI, confirm by hand on the page of the publisher: {page}"])
    record, silent = look_up(source["doi"], web)
    if record is None:
        text = f"not found, but {', '.join(silent)} did not answer" if silent else UNKNOWN
        return Result("open", remarks=[text], silent=silent)
    notices = without_repeats(record.notices + notices_elsewhere(source["doi"], web))
    status = "retracted" if any(notice.startswith("retract") for notice in notices) else "confirmed"
    found = differences(source, record)
    if problems(found):
        second = pubmed_record(source["doi"], web)
        if second is None or problems(differences(source, second)):
            status = "retracted" if status == "retracted" else "open"
        else:
            found = [f"note, {record.registry} differs: {text}" for text in problems(found)]
            record = second
    return Result(status, record.registry, found, notices)


def problems(found: list[str]) -> list[str]:
    """Drops remarks that do not question the identity of a source."""
    return [text for text in found if not text.startswith("note, ")]


def confirmed_by_hand(source: dict) -> bool:
    """A source without DOI counts once someone has confirmed it on the publisher's page."""
    identity = source.get("identity") or {}
    by_hand = identity.get("registry") == "Publisher page" and identity.get("status") == "confirmed"
    return not source.get("doi") and by_hand


def check_file(path: Path, web: Web, *, write: bool) -> int:
    """Checks all sources of a file and prints one block for each."""
    content = load_json(path)
    today = datetime.date.today().isoformat()
    confirmed = 0
    for source in content.get("sources", []):
        name = f"{(source.get('authors') or ['?'])[0]} {source.get('year', '?')}: {source.get('title', '?')}"
        if confirmed_by_hand(source):
            print(f"{source.get('id')}  confirmed by hand on {source['identity']['checked']}  {name}")
            confirmed += 1
            continue
        result = check_source(source, web)
        confirmed += result.status == "confirmed"
        state = f"confirmed in {result.registry}" if result.status == "confirmed" else result.status.upper()
        print(f"{source.get('id')}  {state}  {name}")
        for text in result.remarks:
            print(f"      {text}")
        for notice in result.notices:
            print(f"      notice: {notice}")
        if source.get("doi") and source.get("read") in ("abstract", "not_read"):
            versions = open_versions(source["doi"], web)
            for version in versions:
                print(f"      possible open version: {version}")
            if not versions and source.get("key"):
                print("      no open version known: ask the learner for the text")
        if write and not result.silent:
            store(source, result, today)
    if write:
        save_json(path, content)
    total = len(content.get("sources", []))
    print(f"\n{confirmed} of {total} sources confirmed.")
    return int(confirmed < total)


def store(source: dict, result: Result, today: str) -> None:
    """Writes a result into the entry of the source."""
    earlier = source.get("identity") or {}
    source["identity"] = {
        "status": result.status,
        "registry": result.registry or earlier.get("registry") or "Crossref",
        "checked": "" if result.status == "open" else today,
    }
    if result.notices and not source.get("notice"):
        source["notice"] = "; ".join(result.notices)


def find(words: str, web: Web) -> int:
    """Prints the best matches for a title, with everything a source entry needs."""
    query = urllib.parse.quote(words)
    reply = web.json(f"{CROSSREF}?rows=4&query.bibliographic={query}")
    items = reply["message"]["items"] if reply else []
    for item in items:
        record = crossref_record(item)
        people = ", ".join(
            f"{person.get('family') or person.get('name', '')} {initials(person)}".strip()
            for person in item.get("author") or item.get("editor") or []
        )
        position = f"{record.volume}({record.issue}):{record.pages}" if record.volume else record.pages
        years = "/".join(map(str, sorted(record.years)))
        print(f"{record.doi}\n    {people} ({years}). {record.title}. {record.container} {position}")
        for notice in record.notices:
            print(f"    notice: {notice}")
    return int(not items)


def initials(person: dict) -> str:
    """`Owen A.` becomes `OA`."""
    return "".join(part[0].upper() for part in re.split(r"[\s.\-]+", person.get("given", "")) if part)


def main() -> int:
    parser = argparse.ArgumentParser(description="Confirm references in public registries.")
    parser.add_argument("file", nargs="?", type=Path, help="sources.json of a package")
    parser.add_argument("--write", action="store_true", help="store the result in the file")
    parser.add_argument("--find", metavar="WORDS", help="look up a reference by title and author")
    options = parser.parse_args()
    if bool(options.file) == bool(options.find):
        parser.error("give either a file or --find")

    try:
        if options.find:
            return find(options.find, Web())
        return check_file(options.file, Web(), write=options.write)
    except Unreachable as problem:
        print(f"No answer from {problem}. Nothing was stored. Confirm the sources with a web search instead.")
        return 2


if __name__ == "__main__":
    sys.exit(main())
