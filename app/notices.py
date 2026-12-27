"""Collects the licences of all components that end up in the program or in the web app.

    python notices.py            write ui/licences.txt
    python notices.py --check    compare ui/licences.txt with the current components

Both show this file in their settings. Run the script after a change of the dependencies. Texts that a
component does not contain itself lie in the folder licences/. R and its packages, which only the web
app brings along, have a page of their own on its site.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / "ui" / "licences.txt"
OWN = {"primer-app", "primer-commands", "primer-core", "primer-web"}

# What is delivered: the package and the platform for which it is built
DELIVERED = (("primer-app", "x86_64-pc-windows-msvc"), ("primer-web", "wasm32-unknown-unknown"))
NAMES = ("license", "licence", "copying", "copyright", "unlicense")
RULE = "-" * 88

# Components whose package has no licence file, with the file that contains their text
STORED = {
    "webview2-com": "webview2-com.txt",
    "webview2-com-macros": "webview2-com.txt",
    "webview2-com-sys": "webview2-com.txt",
    "alloc-stdlib": "alloc-stdlib.txt",
    "uuid-rng-internal": "uuid-rng-internal.txt",
}

# Parts of the interface, with the file that contains their text
INTERFACE = {
    "KaTeX (https://katex.org)": "ui/vendor/katex/LICENSE",
    "Literata (https://github.com/googlefonts/literata)": "ui/vendor/fonts/LICENSE-Literata.txt",
    "Fira Sans and Fira Mono (https://github.com/mozilla/Fira)": "ui/vendor/fonts/LICENSE-Fira.txt",
}


def components() -> list[dict]:
    """Packages that end up in the program or in the web app."""
    found = {}
    for name, platform in DELIVERED:
        found |= {package["id"]: package for package in components_of(name, platform)}
    return sorted(found.values(), key=lambda package: (package["name"].lower(), package["version"]))


def components_of(delivered: str, platform: str) -> list[dict]:
    """Packages that something is built from, without tools for the build."""
    command = ["cargo", "metadata", "--format-version=1", "--locked", f"--filter-platform={platform}"]
    run = subprocess.run(command, cwd=HERE, capture_output=True, text=True, encoding="utf-8", check=True)
    data = json.loads(run.stdout)
    packages = {package["id"]: package for package in data["packages"]}
    nodes = {node["id"]: node for node in data["resolve"]["nodes"]}
    waiting = [name for name, package in packages.items() if package["name"] == delivered]
    found = set()
    while waiting:
        name = waiting.pop()
        if name in found:
            continue
        found.add(name)
        waiting += [
            entry["pkg"]
            for entry in nodes[name]["deps"]
            if any(kind["kind"] is None for kind in entry["dep_kinds"])
        ]
    return [packages[name] for name in found if packages[name]["name"] not in OWN]


def licence_files(package: dict) -> list[Path]:
    """The licence that applies here. If there is a choice, the MIT licence is taken."""
    if stored := STORED.get(package["name"]):
        return [HERE / "licences" / stored]
    folder = Path(package["manifest_path"]).parent
    files = sorted(path for path in folder.iterdir() if path.is_file())
    texts = [path for path in files if path.name.lower().startswith(NAMES)]
    notices = [path for path in files if path.name.lower().startswith("notice")]
    terms = package["license"] or ""
    if "MIT" in terms and " AND " not in terms:
        texts = [path for path in texts if "mit" in path.name.lower()] or texts
    return texts + notices


def read(path: Path) -> str:
    """Text without differences that only concern spaces and line ends."""
    lines = path.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "").splitlines()
    return "\n".join(line.rstrip() for line in lines).strip()


def collect() -> str:
    """The complete text."""
    users: dict[str, list[str]] = defaultdict(list)
    for name, file in INTERFACE.items():
        users[read(HERE / file)].append(name)
    mozilla = None
    waiting = []
    for package in components():
        name = f"{package['name']} {package['version']} ({package['repository'] or 'https://crates.io'})"
        texts = [read(path) for path in licence_files(package)]
        if package["license"] == "MPL-2.0" and texts:
            mozilla = texts[0]
        if texts:
            users["\n\n".join(texts)].append(name)
        else:
            waiting.append((name, package["license"]))
    for name, terms in waiting:
        if terms != "MPL-2.0" or mozilla is None:
            sys.exit(f"The licence of {name} is missing ({terms}). Put its text into {HERE / 'licences'}.")
        users[mozilla].append(name)
    parts = [
        "Primer contains free software by others. Each list of components is followed by its licence.\n"
        "The source code of every component is available at the address behind its name."
    ]
    for text, names in users.items():
        parts.append(f"{RULE}\n" + "\n".join(names) + f"\n{RULE}\n\n{text}")
    return "\n\n".join(parts) + "\n"


def main() -> int:
    text = collect()
    if "--check" in sys.argv[1:]:
        if TARGET.exists() and TARGET.read_text(encoding="utf-8") == text:
            print("The licences are complete.")
            return 0
        print("The components have changed. Run: python app/notices.py")
        return 1
    TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"{TARGET.name}: {len(text) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
