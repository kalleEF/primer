//! Conversion of the package dialect of Markdown into safe HTML.
//!
//! The dialect adds five things to `CommonMark`: formulas, section identifiers, blocks such as
//! `:::pitfall`, supported passages such as `[text]{C3}`, and links to other primers such as
//! `[text](primer:g-computation)`. Raw HTML never reaches the output. `docs/package-format.md`
//! describes the rules.

use crate::package::{IssueCode, Package};
use pulldown_cmark::{CowStr, Event, HeadingLevel, LinkType, Options, Parser, Tag, TagEnd, html};
use regex::Regex;
use serde::Serialize;
use std::fmt::Write as _;
use std::sync::LazyLock;

/// Characters that mark passages between scanning and rendering. They count as punctuation in
/// Unicode, so emphasis next to them keeps working. Authors must not use them.
const OPEN: char = '\u{2E28}';
const CLOSE: char = '\u{2E29}';

// Pandoc needs a dot before each identifier, so both forms are read.
static CLAIM_LIST: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"^\{(\.?C[1-9]\d*(?: \.?C[1-9]\d*)*)\}"));
static CLAIM_ANYWHERE: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"\{(\.?C[1-9]\d*(?:[ ,;]+\.?C[1-9]\d*)*)\}"));
static OPEN_MARK: LazyLock<Regex> = LazyLock::new(|| pattern("\u{2E28}(\\d+)\u{2E28}"));
static CLOSE_MARK: LazyLock<Regex> = LazyLock::new(|| pattern("\u{2E29}(\\d+)\u{2E29}"));
static SECTION_ID: LazyLock<Regex> = LazyLock::new(|| pattern(r"^[a-z0-9]+(?:-[a-z0-9]+)*$"));
static FENCE: LazyLock<Regex> = LazyLock::new(|| pattern(r"(?s)```.*?```"));
static DISPLAY_MATH: LazyLock<Regex> = LazyLock::new(|| pattern(r"(?s)\$\$.*?\$\$"));
static INLINE_MATH: LazyLock<Regex> = LazyLock::new(|| pattern(r"\$[^$\n]+\$"));
static BRACES: LazyLock<Regex> = LazyLock::new(|| pattern(r"\{[^}\n]*\}"));
static IMAGE: LazyLock<Regex> = LazyLock::new(|| pattern(r"!\[[^\]\n]*\]\([^)\n]*\)"));
static LINK_TARGET: LazyLock<Regex> = LazyLock::new(|| pattern(r"\]\([^)\n]*\)"));
static WORD: LazyLock<Regex> = LazyLock::new(|| pattern(r"[^\W_]+(?:[\u{2019}'\-.,][^\W_]+)*"));
/// A primer and a section of its explainer: `primer:g-computation#model`.
static PRIMER: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r"^primer:([a-z0-9]+(?:-[a-z0-9]+)*)(?:#([a-z0-9]+(?:-[a-z0-9]+)*))?$")
});
static LINK_TO_PRIMER: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"\]\((primer:[a-z0-9-]+(?:#[a-z0-9-]+)?)\)"));

// Forms that readers of Markdown understand in different ways. The dialect leaves them out.
static MARK_TYPO: LazyLock<Regex> = LazyLock::new(|| pattern(r"^\{[ \t]*\.?[cC][0-9][^{}\n]*\}"));
static MARK_ANYWHERE: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"\{[ \t]*\.?[cC][0-9][^{}\n]*\}"));
static TILDE_FENCE: LazyLock<Regex> = LazyLock::new(|| pattern(r"^ {0,3}~~~"));
static UNDERLINE: LazyLock<Regex> = LazyLock::new(|| pattern(r"^ {0,3}(?:=+|-+)[ \t]*$"));
static REFERENCE: LazyLock<Regex> = LazyLock::new(|| pattern(r"^ {0,3}\[[^\]\n]+\]:"));
static NESTED_HEADING: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r"^[ \t]*(?:(?:[-*+]|[0-9]{1,9}[.)])[ \t]+|>[ \t]*)+#{1,6}(?:[ \t]|$)")
});
static COMMAND: LazyLock<Regex> = LazyLock::new(|| pattern(r"\\[A-Za-z]+(?:\{[^{}]*\})?"));
static AMOUNT: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"^[0-9][0-9.,]*[ \n]+[^A-Za-z0-9]?[A-Za-z]{2,}"));

fn pattern(source: &str) -> Regex {
    Regex::new(source).expect("the pattern is a constant and was tested")
}

/// Address of the web app. A text that leaves the application leads to other primers there.
const WEB_APP: &str = "https://kalleef.github.io/primer/";

/// A problem found while reading a text.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Problem {
    /// Code shared with the Python validator.
    pub code: IssueCode,
    /// Explanation for the author.
    pub message: String,
}

/// A section that starts with a second-level heading.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Section {
    /// Identifier from the heading, without the prefix used in the HTML.
    pub id: String,
    /// Title as plain text.
    pub title: String,
}

/// Number of words, formulas excluded.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct WordCount {
    /// Words outside `formal` blocks.
    pub main: usize,
    /// Words inside `formal` blocks.
    pub formal: usize,
}

/// Result of rendering a text.
#[derive(Debug, Clone, Default)]
pub struct Rendered {
    /// Safe HTML.
    pub html: String,
    /// Sections in order.
    pub sections: Vec<Section>,
    /// Identifiers of all statements that support a passage, in order of first use.
    pub claims: Vec<String>,
    /// Paths of all images.
    pub images: Vec<String>,
    /// Number of words.
    pub words: WordCount,
    /// Number of notes that tell the reader when to skip a section.
    pub skips: usize,
    /// Violations of the dialect.
    pub problems: Vec<Problem>,
}

impl Rendered {
    fn problem(&mut self, code: IssueCode, message: impl Into<String>) {
        self.problems.push(Problem {
            code,
            message: message.into(),
        });
    }
}

/// Which elements a text may contain.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Kind {
    /// Explainer or real-world example: everything.
    Document,
    /// Hint, option or explanation: no headings, blocks, passages or images.
    Fragment,
    /// Quiz question: like a fragment, with images.
    Prompt,
    /// Field of a cheat sheet: like a fragment, with supported passages.
    Note,
    /// Reply of the tutor: tolerant, identifiers become links to the evidence.
    Reply,
}

impl Kind {
    /// Whether the text has no headings, because it belongs to something that has one.
    fn has_no_headings(self) -> bool {
        matches!(self, Self::Fragment | Self::Prompt | Self::Note)
    }

    /// Whether the text has no supported passages, because statements are named beside it.
    fn has_no_passages(self) -> bool {
        matches!(self, Self::Fragment | Self::Prompt)
    }

    fn has_no_images(self) -> bool {
        matches!(self, Self::Fragment | Self::Note | Self::Reply)
    }
}

/// Renders `explainer.md` or `case.md`.
///
/// `figure_address` turns a path such as `figures/curve.svg` into an address the window can load.
pub fn render_document(source: &str, figure_address: &dyn Fn(&str) -> String) -> Rendered {
    let mut out = Rendered::default();
    render_segments(source, figure_address, &mut 0, &mut out);
    out
}

/// Renders texts that belong together, such as the texts between the code cells of a practice.
/// Returns the HTML of each text. Everything else, such as sections and statements, is collected
/// for all of them.
pub fn render_series<'a>(
    sources: impl IntoIterator<Item = &'a str>,
    figure_address: &dyn Fn(&str) -> String,
) -> (Vec<String>, Rendered) {
    let mut out = Rendered::default();
    let mut passages = 0;
    let html = sources
        .into_iter()
        .map(|source| {
            render_segments(source, figure_address, &mut passages, &mut out);
            std::mem::take(&mut out.html)
        })
        .collect();
    (html, out)
}

fn render_segments(
    source: &str,
    figure_address: &dyn Fn(&str) -> String,
    passages: &mut usize,
    out: &mut Rendered,
) {
    // The text directly above a block. A block in between ends it.
    let mut above = String::new();
    for segment in split_blocks(source, out) {
        match segment {
            Segment::Text(text) => {
                out.words.main += count_words(&text);
                render_into(&text, Kind::Document, figure_address, passages, out);
                above = text;
            }
            // A note on the way past a section is no part of the lesson, so its words do not count.
            Segment::Block {
                kind: BlockKind::Skip,
                body,
                ..
            } => {
                render_skip(&body, &above, out);
                above.clear();
            }
            Segment::Block {
                kind,
                title,
                body,
                answer,
            } => {
                let words = count_words(&body) + answer.as_deref().map_or(0, count_words);
                if kind == BlockKind::Formal {
                    out.words.formal += words;
                } else {
                    out.words.main += words;
                }
                render_block(
                    kind,
                    &title,
                    &body,
                    answer.as_deref(),
                    figure_address,
                    passages,
                    out,
                );
                above.clear();
            }
        }
    }
}

/// Renders the note that tells the reader when to skip a section. The window adds the way to the
/// next section.
fn render_skip(body: &str, above: &str, out: &mut Rendered) {
    let text = body.trim();
    let below_heading = above
        .lines()
        .rfind(|line| !line.trim().is_empty())
        .is_some_and(|line| line.starts_with("## "));
    if !below_heading {
        out.problem(
            IssueCode::Skip,
            "A skip note stands directly below the heading of its section.",
        );
    }
    if !text.starts_with(SKIP_START) || text.contains("\n\n") || text.chars().count() > SKIP_LIMIT {
        out.problem(
            IssueCode::Skip,
            format!(
                "A skip note is one paragraph of at most {SKIP_LIMIT} characters that starts with \"{SKIP_START}\"."
            ),
        );
    }
    out.skips += 1;
    out.html.push_str(r#"<aside class="skip-note">"#);
    render_into(text, Kind::Fragment, &|path| path.to_owned(), &mut 0, out);
    out.html.push_str("</aside>\n");
}

/// Renders a hint, an option, an explanation or similar.
pub fn render_fragment(source: &str) -> Rendered {
    render_part(source, Kind::Fragment, &|path| path.to_owned())
}

/// Renders the text of a quiz question, which can contain images.
///
/// `figure_address` turns a path such as `figures/curve.svg` into an address the window can load.
pub fn render_prompt(source: &str, figure_address: &dyn Fn(&str) -> String) -> Rendered {
    render_part(source, Kind::Prompt, figure_address)
}

/// Renders a field of a cheat sheet, which can contain supported passages.
pub fn render_note(source: &str) -> Rendered {
    let mut out = render_part(source, Kind::Note, &|path| path.to_owned());
    out.words.main = count_words(source);
    out
}

fn render_part(source: &str, kind: Kind, figure_address: &dyn Fn(&str) -> String) -> Rendered {
    let mut out = Rendered::default();
    render_into(source, kind, figure_address, &mut 0, &mut out);
    out
}

/// Renders a reply of the tutor. Identifiers such as `{C3}` become buttons that open the evidence.
/// The function never fails, because a reply is shown while it is still being written.
pub fn render_reply(source: &str) -> String {
    let out = render_part(source, Kind::Reply, &|path| path.to_owned());
    CLAIM_ANYWHERE
        .replace_all(&out.html, |found: &regex::Captures<'_>| {
            let ids: Vec<&str> = found[1]
                .split([' ', ',', ';'])
                .map(|id| id.trim_start_matches('.'))
                .filter(|id| !id.is_empty())
                .collect();
            format!(
                r#"<button type="button" class="cite" data-claims="{0}">{0}</button>"#,
                ids.join(" ")
            )
        })
        .into_owned()
}

/// Identifiers of all statements that a text names, for example `{C3 C7}`.
pub fn claims_in(text: &str) -> Vec<String> {
    CLAIM_ANYWHERE
        .captures_iter(text)
        .flat_map(|found| {
            found[1]
                .split([' ', ',', ';'])
                .map(|id| id.trim_start_matches('.').to_owned())
                .filter(|id| !id.is_empty())
                .collect::<Vec<_>>()
        })
        .collect()
}

/// Marks that look like an identifier and name no statement, for example `{c3}`.
pub fn wrong_marks(text: &str) -> Vec<&str> {
    MARK_ANYWHERE
        .find_iter(text)
        .map(|found| found.as_str())
        .filter(|mark| {
            let whole = CLAIM_ANYWHERE.find(mark);
            whole.is_none_or(|found| found.as_str() != *mark)
        })
        .collect()
}

/// Address of a primer inside the application, for a target such as `primer:g-computation#model`.
/// Without a section, it leads to the overview.
fn primer_address(target: &str) -> Option<String> {
    let found = PRIMER.captures(target)?;
    let section = found.get(2).map(|section| section.as_str());
    let place = section.map_or_else(String::new, |section| format!("/explainer/{section}"));
    Some(format!("#/package/{}{place}", &found[1]))
}

/// Turns links to other primers into addresses of the web app, for a text that the learner opens in
/// another program.
pub fn with_public_links(source: &str) -> String {
    LINK_TO_PRIMER
        .replace_all(source, |found: &regex::Captures<'_>| {
            primer_address(&found[1]).map_or_else(
                || found[0].to_owned(),
                |address| format!("]({WEB_APP}{address})"),
            )
        })
        .into_owned()
}

/// Counts words the same way as the Python validator. Numbers, formulas and descriptions of images
/// are left out, so a text may contain them without using up its length.
pub fn count_words(text: &str) -> usize {
    let text = FENCE.replace_all(text, " ").replace("\\$", " ");
    let text = DISPLAY_MATH.replace_all(&text, " ");
    let text = INLINE_MATH.replace_all(&text, " ");
    let text = IMAGE.replace_all(&text, " ");
    let text = BRACES.replace_all(&text, " ");
    let text = LINK_TARGET.replace_all(&text, " ");
    WORD.find_iter(&text)
        .filter(|word| word.as_str().chars().any(char::is_alphabetic))
        .count()
}

// ---------------------------------------------------------------------------------------------
// Blocks
// ---------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum BlockKind {
    Formal,
    Example,
    Pitfall,
    Check,
    Skip,
}

/// How each skip note begins. The rest names an ability that the reader can check at once.
const SKIP_START: &str = "Skip this section if you ";

/// Longest skip note, in characters.
const SKIP_LIMIT: usize = 240;

enum Segment {
    Text(String),
    Block {
        kind: BlockKind,
        title: String,
        body: String,
        answer: Option<String>,
    },
}

struct OpenBlock {
    kind: Option<BlockKind>,
    title: String,
    body: String,
    answer: Option<String>,
}

/// Splits a text at its `:::` lines. Code fences are left alone.
fn split_blocks(source: &str, out: &mut Rendered) -> Vec<Segment> {
    let mut segments = Vec::new();
    let mut text = String::new();
    let mut open: Option<OpenBlock> = None;
    let mut in_fence = false;

    for line in source.split_inclusive('\n') {
        let trimmed = line.trim();
        if trimmed.starts_with("```") {
            in_fence = !in_fence;
        }
        if !in_fence && let Some(rest) = trimmed.strip_prefix(":::") {
            let rest = rest.trim();
            match (open.take(), rest.is_empty()) {
                (Some(block), true) => close_block(block, &mut segments, out),
                (None, true) => {
                    out.problem(
                        IssueCode::Block,
                        "A line with ::: closes a block that was never opened.",
                    );
                }
                (Some(block), false) => {
                    out.problem(
                        IssueCode::Block,
                        format!(
                            "Blocks cannot be nested. Close the open block before \":::{rest}\"."
                        ),
                    );
                    close_block(block, &mut segments, out);
                    open = Some(open_block(rest, out));
                }
                (None, false) => {
                    segments.push(Segment::Text(std::mem::take(&mut text)));
                    open = Some(open_block(rest, out));
                }
            }
            continue;
        }
        match open.as_mut() {
            Some(block)
                if !in_fence && trimmed == "+++" && block.kind == Some(BlockKind::Check) =>
            {
                if block.answer.is_some() {
                    out.problem(
                        IssueCode::Block,
                        "A check block contains only one +++ line.",
                    );
                }
                block.answer = Some(String::new());
            }
            Some(block) => block
                .answer
                .as_mut()
                .unwrap_or(&mut block.body)
                .push_str(line),
            None => text.push_str(line),
        }
    }
    if let Some(block) = open {
        out.problem(
            IssueCode::Block,
            "A block is not closed. Add a line with ::: at its end.",
        );
        close_block(block, &mut segments, out);
    }
    segments.push(Segment::Text(text));
    segments
}

fn open_block(rest: &str, out: &mut Rendered) -> OpenBlock {
    let (name, title) = rest.split_once(char::is_whitespace).unwrap_or((rest, ""));
    let kind = match name {
        "formal" => Some(BlockKind::Formal),
        "example" => Some(BlockKind::Example),
        "pitfall" => Some(BlockKind::Pitfall),
        "check" => Some(BlockKind::Check),
        "skip" => Some(BlockKind::Skip),
        _ => {
            out.problem(
                IssueCode::Block,
                format!(
                    "\"{name}\" is not a block type. Use formal, example, pitfall, check or skip."
                ),
            );
            None
        }
    };
    let title = title.trim().to_owned();
    if title.is_empty() && !matches!(kind, None | Some(BlockKind::Check | BlockKind::Skip)) {
        out.problem(
            IssueCode::Block,
            format!("The block \"{name}\" needs a title."),
        );
    }
    OpenBlock {
        kind,
        title,
        body: String::new(),
        answer: None,
    }
}

fn close_block(block: OpenBlock, segments: &mut Vec<Segment>, out: &mut Rendered) {
    let OpenBlock {
        kind,
        title,
        body,
        answer,
    } = block;
    if kind == Some(BlockKind::Check) && answer.as_deref().is_none_or(|text| text.trim().is_empty())
    {
        out.problem(
            IssueCode::Block,
            "A check block needs an answer after a line with +++.",
        );
    }
    segments.push(match kind {
        Some(kind) => Segment::Block {
            kind,
            title,
            body,
            answer,
        },
        None => Segment::Text(body),
    });
}

fn render_block(
    kind: BlockKind,
    title: &str,
    body: &str,
    answer: Option<&str>,
    figure_address: &dyn Fn(&str) -> String,
    passages: &mut usize,
    out: &mut Rendered,
) {
    let heading = render_inline(title);
    let start = match kind {
        BlockKind::Formal => format!(
            r#"<details class="block formal"><summary>{heading}</summary><div class="block-body">"#
        ),
        BlockKind::Example => {
            format!(r#"<section class="block example"><h3>{heading}</h3><div class="block-body">"#)
        }
        BlockKind::Pitfall => {
            format!(r#"<section class="block pitfall"><h3>{heading}</h3><div class="block-body">"#)
        }
        BlockKind::Check => {
            r#"<section class="block check"><h3>Check yourself</h3><div class="block-body">"#
                .to_owned()
        }
        BlockKind::Skip => unreachable!("skip notes have a function of their own"),
    };
    out.html.push_str(&start);
    render_into(body, Kind::Document, figure_address, passages, out);
    if let Some(answer) = answer {
        out.html
            .push_str(r#"<details class="answer"><summary>Show answer</summary><div>"#);
        render_into(answer, Kind::Document, figure_address, passages, out);
        out.html.push_str("</div></details>");
    }
    out.html.push_str(match kind {
        BlockKind::Formal => "</div></details>\n",
        _ => "</div></section>\n",
    });
}

/// Renders a single line without the surrounding paragraph.
fn render_inline(source: &str) -> String {
    let html = render_fragment(source).html;
    let html = html.trim();
    html.strip_prefix("<p>")
        .and_then(|text| text.strip_suffix("</p>"))
        .unwrap_or(html)
        .to_owned()
}

// ---------------------------------------------------------------------------------------------
// Passages
// ---------------------------------------------------------------------------------------------

struct Marked {
    text: String,
    passages: Vec<Vec<String>>,
    problems: Vec<Problem>,
}

/// Replaces `[text]{C3}` by numbered marks, so that the Markdown parser can work on the text
/// inside. Code and formulas are skipped.
fn mark_passages(source: &str, first: usize) -> Marked {
    let mut edits: Vec<(usize, usize, String)> = Vec::new();
    let mut passages: Vec<Vec<String>> = Vec::new();
    let mut spans: Vec<(usize, usize)> = Vec::new();
    let mut code: Vec<(usize, usize)> = Vec::new();
    let mut amounts: Vec<String> = Vec::new();
    let mut problems = Vec::new();
    let mut stack: Vec<usize> = Vec::new();
    let mut report = |message: String| {
        problems.push(Problem {
            code: IssueCode::Passage,
            message,
        });
    };

    if source.contains([OPEN, CLOSE]) {
        report("The characters \u{2E28} and \u{2E29} are reserved.".to_owned());
    }

    let bytes = source.as_bytes();
    let mut position = 0;
    let mut in_heading = is_heading(source, 0);
    let mut in_table = is_table_row(source, 0);
    while position < bytes.len() {
        match bytes[position] {
            b'\\' => {
                position += 1 + source[position + 1..]
                    .chars()
                    .next()
                    .map_or(0, char::len_utf8);
                continue;
            }
            b'`' => {
                let end = skip_code(source, position);
                code.push((position, end));
                position = end;
                continue;
            }
            b'$' => {
                if let Some(end) = formula_end(source, position) {
                    let body = source[position..end].trim_matches('$');
                    if AMOUNT.is_match(&COMMAND.replace_all(body, " ")) {
                        amounts.push(shorten(body, 40));
                    }
                    position = end;
                } else {
                    // The backslash makes sure that the Markdown parser reads the sign as text
                    edits.push((position, position, "\\".to_owned()));
                    amounts.push(line_at(source, position).chars().take(20).collect());
                    position += 1;
                }
                continue;
            }
            b'\n' => {
                let next = position + 1;
                if starts_new_element(source, next) {
                    stack.clear();
                }
                in_heading = is_heading(source, next);
                in_table = is_table_row(source, next);
            }
            b'|' if in_table => stack.clear(),
            b'[' => stack.push(position),
            b']' => {
                let open = stack.pop();
                if let Some(found) = CLAIM_LIST.captures(&source[position + 1..]) {
                    let end = position + 1 + found[0].len();
                    if let Some(open) = open {
                        if in_heading {
                            report("A heading cannot be a supported passage.".to_owned());
                        }
                        if spans.iter().any(|&(start, _)| start > open) {
                            report(format!(
                                "The passage with {} contains another passage.",
                                &found[0]
                            ));
                        }
                        if code.iter().any(|&(start, _)| start > open) {
                            report(format!("The passage with {} contains code.", &found[0]));
                        }
                        let number = first + passages.len();
                        edits.push((open, open + 1, format!("{OPEN}{number}{OPEN}")));
                        edits.push((position, end, format!("{CLOSE}{number}{CLOSE}")));
                        spans.push((open, end));
                        let ids = found[1].split(' ').map(|id| id.trim_start_matches('.'));
                        passages.push(ids.map(str::to_owned).collect());
                    } else {
                        report(format!(
                            "The passage that ends with {} has no opening bracket in the same paragraph, list item or table cell.",
                            &found[0]
                        ));
                    }
                    position = end;
                    continue;
                }
            }
            b'{' => {
                if let Some(message) = loose_mark(&source[position..]) {
                    report(message);
                }
            }
            _ => {}
        }
        position += source[position..].chars().next().map_or(1, char::len_utf8);
    }

    problems.extend(amounts.into_iter().map(|text| Problem {
        code: IssueCode::Formula,
        message: format!(
            "A dollar sign that belongs to no formula needs a backslash, as in \\$5,000: {text}"
        ),
    }));

    Marked {
        text: replace_ranges(source, edits),
        passages,
        problems,
    }
}

/// Explains what is wrong with a mark that no passage precedes. The text starts with a brace.
fn loose_mark(rest: &str) -> Option<String> {
    if let Some(found) = CLAIM_ANYWHERE.find(rest)
        && found.start() == 0
    {
        return Some(format!(
            "{} has to follow directly after a passage in square brackets.",
            found.as_str()
        ));
    }
    let found = MARK_TYPO.find(rest)?;
    Some(format!(
        "{} names no statement. Write identifiers such as {{C3}} or {{C3 C7}}.",
        found.as_str()
    ))
}

/// Replaces parts of a text. Each edit names start, end and replacement; edits never overlap.
fn replace_ranges(source: &str, mut edits: Vec<(usize, usize, String)>) -> String {
    edits.sort_by_key(|&(start, _, _)| start);
    let mut text = String::with_capacity(source.len() + edits.len() * 8);
    let mut copied = 0;
    for (start, end, replacement) in edits {
        text.push_str(&source[copied..start]);
        text.push_str(&replacement);
        copied = end;
    }
    text.push_str(&source[copied..]);
    text
}

/// Returns the position after a code span or fence, or after the backticks if nothing closes it.
fn skip_code(source: &str, start: usize) -> usize {
    let run = source[start..]
        .bytes()
        .take_while(|&byte| byte == b'`')
        .count();
    let mut position = start + run;
    while let Some(offset) = source[position..].find('`') {
        let candidate = position + offset;
        let length = source[candidate..]
            .bytes()
            .take_while(|&byte| byte == b'`')
            .count();
        position = candidate + length;
        if length == run {
            return position;
        }
    }
    start + run
}

/// Position after the formula that starts with the dollar sign at `start`, or `None` if it starts
/// none.
///
/// The next dollar sign decides. It closes the formula unless a space stands before it or a digit
/// after it. A letter or digit before the first sign speaks for an amount, as in US$5,000.
fn formula_end(source: &str, start: usize) -> Option<usize> {
    let body = &source[start + 1..];
    if let Some(display) = body.strip_prefix('$') {
        return display.find("$$").map(|end| start + 2 + end + 2);
    }
    let before = source[..start].chars().next_back();
    if before.is_some_and(char::is_alphanumeric) || body.starts_with(char::is_whitespace) {
        return None;
    }
    let mut previous = ' ';
    for (offset, character) in body.char_indices() {
        let rest = &body[offset + character.len_utf8()..];
        if character == '\n' && rest.trim_start_matches([' ', '\t']).starts_with('\n') {
            return None;
        }
        if character == '$' && previous != '\\' {
            let closes =
                !previous.is_whitespace() && !rest.starts_with(|next: char| next.is_ascii_digit());
            return closes.then_some(start + 1 + offset + 1);
        }
        previous = character;
    }
    None
}

fn line_at(source: &str, start: usize) -> &str {
    source[start..].lines().next().unwrap_or("").trim_start()
}

fn is_heading(source: &str, start: usize) -> bool {
    line_at(source, start).starts_with('#')
}

fn is_table_row(source: &str, start: usize) -> bool {
    line_at(source, start).starts_with('|')
}

/// Whether the line at `start` ends the current paragraph, list item or table cell.
fn starts_new_element(source: &str, start: usize) -> bool {
    let line = line_at(source, start);
    let numbered = line.trim_start_matches(|character: char| character.is_ascii_digit());
    line.is_empty()
        || line.starts_with(['#', '|', '>'])
        || ["- ", "* ", "+ "]
            .iter()
            .any(|marker| line.starts_with(marker))
        || (numbered.len() < line.len()
            && (numbered.starts_with(". ") || numbered.starts_with(") ")))
}

// ---------------------------------------------------------------------------------------------
// Rendering
// ---------------------------------------------------------------------------------------------

/// Reports lines that readers of Markdown understand in different ways. The Python validator applies
/// the same patterns.
fn check_lines(source: &str, out: &mut Rendered) {
    let mut in_fence = false;
    let mut after_text = false;
    for line in source.split('\n') {
        let trimmed = line.trim();
        if trimmed.starts_with("```") {
            in_fence = !in_fence;
            after_text = false;
            continue;
        }
        if in_fence {
            continue;
        }
        if TILDE_FENCE.is_match(line) {
            out.problem(
                IssueCode::Block,
                "Write code between lines with three backticks.",
            );
        }
        if after_text && UNDERLINE.is_match(line) {
            out.problem(
                IssueCode::Heading,
                format!("Leave an empty line above \"{trimmed}\", and write headings with ##."),
            );
        }
        if NESTED_HEADING.is_match(line) {
            out.problem(
                IssueCode::Heading,
                format!("A heading cannot stand in a list or a quotation: \"{trimmed}\""),
            );
        }
        if REFERENCE.is_match(line) {
            out.problem(
                IssueCode::Link,
                format!(
                    "Write the address directly after the text, as in [text](https://…): {}",
                    shorten(trimmed, 80)
                ),
            );
        }
        after_text = !trimmed.is_empty();
    }
}

/// Puts a backslash before every dollar sign that starts no formula, for example in US$5,000.
fn escape_dollars(source: &str) -> String {
    let mut out = String::with_capacity(source.len());
    let mut position = 0;
    while let Some(character) = source[position..].chars().next() {
        let end = match character {
            '`' => skip_code(source, position),
            '\\' => {
                let escaped = source[position + 1..].chars().next();
                position + 1 + escaped.map_or(0, char::len_utf8)
            }
            '$' => formula_end(source, position).unwrap_or_else(|| {
                out.push('\\');
                position + 1
            }),
            other => position + other.len_utf8(),
        };
        out.push_str(&source[position..end]);
        position = end;
    }
    out
}

/// Collects the title of the heading that is being read.
struct Heading {
    level: HeadingLevel,
    id: Option<String>,
    title: String,
}

#[expect(
    clippy::too_many_lines,
    reason = "one arm for each kind of event reads best in one place"
)]
fn render_into(
    source: &str,
    kind: Kind,
    figure_address: &dyn Fn(&str) -> String,
    passage_counter: &mut usize,
    out: &mut Rendered,
) {
    let first = *passage_counter;
    let marked = if kind == Kind::Reply {
        Marked {
            text: escape_dollars(source),
            passages: Vec::new(),
            problems: Vec::new(),
        }
    } else {
        check_lines(source, out);
        mark_passages(source, first)
    };
    *passage_counter += marked.passages.len();
    if kind.has_no_passages() && !marked.passages.is_empty() {
        out.problem(
            IssueCode::Passage,
            "This text cannot contain supported passages.",
        );
    }
    out.problems.extend(marked.problems);
    for id in marked.passages.iter().flatten() {
        if !out.claims.contains(id) {
            out.claims.push(id.clone());
        }
    }

    let mut options =
        Options::ENABLE_TABLES | Options::ENABLE_MATH | Options::ENABLE_HEADING_ATTRIBUTES;
    // Typographic quotation marks follow English rules, while a reply can be in any language.
    options.set(Options::ENABLE_SMART_PUNCTUATION, kind != Kind::Reply);
    let mut events: Vec<Event<'_>> = Vec::new();
    let mut heading: Option<Heading> = None;
    let mut description: Option<String> = None; // of the image that is being read
    for event in Parser::new_ext(&marked.text, options) {
        match event {
            Event::Html(text) | Event::InlineHtml(text) => {
                if !text.trim().is_empty() {
                    out.problem(
                        IssueCode::RawHtml,
                        format!("HTML is not allowed: {}", shorten(text.trim(), 60)),
                    );
                }
                events.push(Event::Text(text));
            }
            Event::InlineMath(formula) => {
                if let Some(heading) = heading.as_mut() {
                    heading.title.push_str(&formula);
                }
                events.push(math(&formula, false));
            }
            Event::DisplayMath(formula) => events.push(math(&formula, true)),
            Event::Start(Tag::Heading { level, id, .. }) => {
                heading = Some(Heading {
                    level,
                    id: id.map(|id| id.to_string()),
                    title: String::new(),
                });
                if kind.has_no_headings() {
                    out.problem(IssueCode::Heading, "This text cannot contain headings.");
                }
                let current = heading.as_ref().and_then(|heading| heading.id.clone());
                events.push(open_heading(level, current.as_deref(), kind));
            }
            Event::End(TagEnd::Heading(level)) => {
                if let Some(finished) = heading.take() {
                    finish_heading(finished, kind, out);
                }
                events.push(Event::Html(CowStr::Borrowed(close_heading(level, kind))));
            }
            Event::Start(Tag::Table(alignment)) => {
                events.push(Event::Html(CowStr::Borrowed("<div class=\"table\">")));
                events.push(Event::Start(Tag::Table(alignment)));
            }
            Event::End(TagEnd::Table) => {
                events.push(Event::End(TagEnd::Table));
                events.push(Event::Html(CowStr::Borrowed("</div>\n")));
            }
            Event::Start(Tag::Link {
                link_type,
                dest_url,
                title,
                id,
            }) => {
                let primer = (link_type == LinkType::Inline).then(|| primer_address(&dest_url));
                let dest_url = if dest_url.starts_with("https://") {
                    dest_url
                } else if let Some(address) = primer.flatten() {
                    CowStr::from(address)
                } else {
                    out.problem(
                        IssueCode::Link,
                        format!(
                            "Links must start with https:// or name a primer, as in primer:g-computation: {}",
                            shorten(&dest_url, 80)
                        ),
                    );
                    CowStr::Borrowed("#")
                };
                events.push(Event::Start(Tag::Link {
                    link_type,
                    dest_url,
                    title,
                    id,
                }));
            }
            Event::Start(Tag::Image {
                link_type,
                dest_url,
                title,
                id,
            }) => {
                if kind.has_no_images() {
                    out.problem(IssueCode::Image, "This text cannot contain images.");
                }
                description = Some(String::new());
                let dest_url = if Package::is_figure(&dest_url) {
                    out.images.push(dest_url.to_string());
                    CowStr::from(figure_address(&dest_url))
                } else {
                    out.problem(
                        IssueCode::Image,
                        format!(
                            "Images must lie in figures/ as .svg or .png: {}",
                            shorten(&dest_url, 80)
                        ),
                    );
                    CowStr::Borrowed("")
                };
                events.push(Event::Start(Tag::Image {
                    link_type,
                    dest_url,
                    title,
                    id,
                }));
            }
            Event::End(TagEnd::Image) => {
                if description
                    .take()
                    .is_some_and(|text| text.trim().is_empty())
                {
                    out.problem(
                        IssueCode::Image,
                        "An image needs a description for people who cannot see it.",
                    );
                }
                events.push(Event::End(TagEnd::Image));
            }
            Event::Text(ref text) | Event::Code(ref text) => {
                if let Some(heading) = heading.as_mut() {
                    heading.title.push_str(text);
                }
                if let Some(description) = description.as_mut() {
                    description.push_str(text);
                }
                events.push(event);
            }
            other => events.push(other),
        }
    }

    let mut rendered = String::with_capacity(source.len() * 3 / 2);
    html::push_html(&mut rendered, events.into_iter());
    let rendered = OPEN_MARK.replace_all(&rendered, |found: &regex::Captures<'_>| {
        let number: usize = found[1].parse().unwrap_or(usize::MAX);
        let ids = number
            .checked_sub(first)
            .and_then(|index| marked.passages.get(index))
            .map(|ids| ids.join(" "))
            .unwrap_or_default();
        format!(r#"<span class="supported" data-passage="{number}" data-claims="{ids}">"#)
    });
    out.html
        .push_str(&CLOSE_MARK.replace_all(&rendered, "</span>"));
}

fn open_heading(level: HeadingLevel, id: Option<&str>, kind: Kind) -> Event<'static> {
    Event::Html(match (kind, id) {
        (Kind::Document, Some(id)) if level == HeadingLevel::H2 => {
            CowStr::from(format!(r#"<h2 id="sec-{}">"#, escape(id)))
        }
        (Kind::Document, _) => CowStr::from(format!("<{level}>")),
        _ => CowStr::Borrowed(r#"<p class="reply-heading">"#),
    })
}

fn close_heading(level: HeadingLevel, kind: Kind) -> &'static str {
    match (kind, level) {
        (Kind::Document, HeadingLevel::H1) => "</h1>\n",
        (Kind::Document, HeadingLevel::H2) => "</h2>\n",
        (Kind::Document, HeadingLevel::H3) => "</h3>\n",
        (Kind::Document, HeadingLevel::H4) => "</h4>\n",
        (Kind::Document, HeadingLevel::H5) => "</h5>\n",
        (Kind::Document, HeadingLevel::H6) => "</h6>\n",
        _ => "</p>\n",
    }
}

/// Checks a finished heading and adds it to the list of sections.
fn finish_heading(heading: Heading, kind: Kind, out: &mut Rendered) {
    if kind != Kind::Document {
        return;
    }
    let title = heading.title.trim().to_owned();
    match (heading.level, heading.id) {
        (HeadingLevel::H1, _) => out.problem(
            IssueCode::Heading,
            format!(
                "Start with second-level headings; the application shows the title: \"{title}\""
            ),
        ),
        (HeadingLevel::H2, Some(id)) => {
            if !SECTION_ID.is_match(&id) {
                out.problem(
                    IssueCode::Heading,
                    format!(
                        "Section identifiers use lower-case letters, digits and hyphens: \"{id}\""
                    ),
                );
            } else if out.sections.iter().any(|section| section.id == id) {
                out.problem(
                    IssueCode::Heading,
                    format!("The section identifier \"{id}\" is used twice."),
                );
            } else {
                out.sections.push(Section { id, title });
            }
        }
        (HeadingLevel::H2, None) => out.problem(
            IssueCode::Heading,
            format!("The heading \"{title}\" needs an identifier such as {{#binary}}."),
        ),
        _ => {}
    }
}

fn math(formula: &str, display: bool) -> Event<'static> {
    let class = if display { "math display" } else { "math" };
    Event::Html(CowStr::from(format!(
        r#"<span class="{class}">{}</span>"#,
        escape(formula.trim())
    )))
}

/// Escapes text for HTML content and attributes.
pub fn escape(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    for character in text.chars() {
        match character {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            other => out.push(other),
        }
    }
    out
}

fn shorten(text: &str, limit: usize) -> String {
    let mut short: String = text.chars().take(limit).collect();
    if text.chars().count() > limit {
        let _ = write!(short, "…");
    }
    short
}

#[cfg(test)]
mod tests {
    use super::*;

    fn document(source: &str) -> Rendered {
        render_document(source, &|path| format!("pkg://test/{path}"))
    }

    fn codes(rendered: &Rendered) -> Vec<IssueCode> {
        rendered
            .problems
            .iter()
            .map(|problem| problem.code)
            .collect()
    }

    #[test]
    fn passage_becomes_a_span_with_its_statements() {
        let out = document("## A {#a}\n\n[The index lies between −1 and 1.]{C3 C7} Fine.\n");
        assert_eq!(out.problems, []);
        assert_eq!(out.claims, ["C3", "C7"]);
        assert!(out.html.contains(
            r#"<span class="supported" data-passage="0" data-claims="C3 C7">The index lies between −1 and 1.</span> Fine."#
        ));
    }

    #[test]
    fn passages_may_contain_formulas_links_and_emphasis() {
        let out = document(
            "[**Bold.** The range is $[\\mu-1, 1-\\mu]$, see [the guide](https://example.org).]{C1}\n",
        );
        assert_eq!(out.problems, []);
        assert_eq!(out.claims, ["C1"]);
        assert!(
            out.html
                .contains(r#"data-claims="C1"><strong>Bold.</strong>"#),
            "{}",
            out.html
        );
        assert!(
            out.html
                .contains(r#"<span class="math">[\mu-1, 1-\mu]</span>"#)
        );
        assert!(
            out.html
                .contains(r#"<a href="https://example.org">the guide</a>.</span>"#)
        );
    }

    #[test]
    fn emphasis_at_the_end_of_a_passage_is_closed() {
        let out = document("[It is **bounded.**]{C1} Next.\n");
        assert!(
            out.html.contains("<strong>bounded.</strong></span> Next."),
            "{}",
            out.html
        );
    }

    #[test]
    fn quotation_marks_become_typographic() {
        let html = document("[\"Pro-rich\" isn't praise.]{C1} He said \"no\", see `a \"b\"`.").html;
        assert!(html.contains(">“Pro-rich” isn’t praise.</span>"), "{html}");
        assert!(html.contains("He said “no”, see"), "{html}");
        assert!(
            html.contains("a &quot;b&quot;") || html.contains("a \"b\""),
            "{html}"
        );
        assert!(!render_reply("Der \"Index\"").contains('“'));
    }

    #[test]
    fn square_roots_are_not_mistaken_for_passages() {
        let out = document("The root $\\sqrt[3]{x}$ is fine.\n");
        assert_eq!(out.problems, []);
        assert!(out.claims.is_empty());
    }

    #[test]
    fn passage_must_stay_within_one_paragraph() {
        let out = document("[First.\n\nSecond.]{C1}\n");
        assert_eq!(codes(&out), [IssueCode::Passage]);
    }

    #[test]
    fn passage_must_stay_within_one_table_cell() {
        let good = document("| A | B |\n| - | - |\n| [x]{C1} | y |\n");
        assert_eq!(good.problems, []);
        let bad = document("| A | B |\n| - | - |\n| [x | y]{C1} |\n");
        assert_eq!(codes(&bad), [IssueCode::Passage]);
    }

    #[test]
    fn nested_passages_and_stray_identifiers_are_reported() {
        assert_eq!(
            codes(&document("[a [b]{C1} c]{C2}\n")),
            [IssueCode::Passage]
        );
        assert_eq!(codes(&document("Text {C1} here.\n")), [IssueCode::Passage]);
        assert_eq!(
            codes(&document("[Uses `code`.]{C1}\n")),
            [IssueCode::Passage]
        );
    }

    #[test]
    fn raw_html_is_escaped_and_reported() {
        let out = document("Hello <script>alert(1)</script> there.\n");
        assert!(
            out.problems
                .iter()
                .all(|problem| problem.code == IssueCode::RawHtml)
        );
        assert!(!out.problems.is_empty());
        assert!(!out.html.contains("<script>"));
        let block = document("<div onclick=\"x()\">\nHi\n</div>\n");
        assert!(!block.html.contains("<div onclick"));
        assert!(codes(&block).contains(&IssueCode::RawHtml));
    }

    #[test]
    fn links_to_other_primers_lead_to_their_pages() {
        let out = document(
            "[See the [slope index](primer:slope-index).]{C1} More on [trends](primer:slope-index#trend).\n",
        );
        assert_eq!(out.problems, []);
        assert!(
            out.html
                .contains(r##"<a href="#/package/slope-index">slope index</a>"##),
            "{}",
            out.html
        );
        assert!(
            out.html
                .contains(r##"<a href="#/package/slope-index/explainer/trend">trends</a>"##),
            "{}",
            out.html
        );
        assert!(
            render_reply("See [the primer](primer:slope-index).").contains("#/package/slope-index")
        );
        assert_eq!(
            codes(&document("<primer:slope-index>\n")),
            [IssueCode::Link]
        );
    }

    #[test]
    fn links_to_other_primers_leave_the_application_as_addresses() {
        assert_eq!(
            with_public_links("[a](primer:slope-index#trend) and [b](https://example.org)"),
            "[a](https://kalleef.github.io/primer/#/package/slope-index/explainer/trend) and [b](https://example.org)"
        );
    }

    #[test]
    fn only_https_links_and_packaged_images_are_accepted() {
        assert_eq!(
            codes(&document("[x](javascript:alert(1))\n")),
            [IssueCode::Link]
        );
        assert_eq!(
            codes(&document("[x](http://example.org)\n")),
            [IssueCode::Link]
        );
        assert_eq!(
            codes(&document("![x](https://example.org/a.png)\n")),
            [IssueCode::Image]
        );
        assert_eq!(
            codes(&document("![x](figures/../secret.png)\n")),
            [IssueCode::Image]
        );
        let good = document("![A curve](figures/curve.svg)\n");
        assert_eq!(good.problems, []);
        assert_eq!(good.images, ["figures/curve.svg"]);
        assert!(
            good.html
                .contains(r#"src="pkg://test/figures/curve.svg" alt="A curve""#)
        );
    }

    #[test]
    fn sections_are_collected() {
        let out = document("## First *idea* {#first}\n\n### Detail\n\n## Second {#second}\n");
        assert_eq!(out.problems, []);
        assert_eq!(
            out.sections,
            [
                Section {
                    id: "first".into(),
                    title: "First idea".into()
                },
                Section {
                    id: "second".into(),
                    title: "Second".into()
                },
            ]
        );
        assert!(
            out.html
                .contains(r#"<h2 id="sec-first">First <em>idea</em></h2>"#)
        );
    }

    #[test]
    fn heading_rules_are_enforced() {
        assert_eq!(codes(&document("# Title\n")), [IssueCode::Heading]);
        assert_eq!(codes(&document("## No identifier\n")), [IssueCode::Heading]);
        assert_eq!(
            codes(&document("## A {#x}\n\n## B {#x}\n")),
            [IssueCode::Heading]
        );
        assert_eq!(codes(&document("## A {#Bad_Id}\n")), [IssueCode::Heading]);
    }

    #[test]
    fn blocks_are_rendered_and_counted() {
        let out = document(
            "One two.\n\n:::formal Proof of $x$\nThree four five.\n:::\n\n:::check\nWhy?\n+++\nBecause.\n:::\n",
        );
        assert_eq!(out.problems, []);
        assert_eq!(out.words, WordCount { main: 4, formal: 3 });
        assert!(out.html.contains(
            r#"<details class="block formal"><summary>Proof of <span class="math">x</span></summary>"#
        ));
        assert!(
            out.html
                .contains(r#"<details class="answer"><summary>Show answer</summary>"#)
        );
    }

    #[test]
    fn block_rules_are_enforced() {
        assert_eq!(
            codes(&document(":::wrong Title\nText\n:::\n")),
            [IssueCode::Block]
        );
        assert_eq!(
            codes(&document(":::formal Title\nText\n")),
            [IssueCode::Block]
        );
        assert_eq!(
            codes(&document(":::formal\nText\n:::\n")),
            [IssueCode::Block]
        );
        assert_eq!(
            codes(&document(":::check\nNo answer\n:::\n")),
            [IssueCode::Block]
        );
        assert_eq!(codes(&document(":::\n")), [IssueCode::Block]);
        assert_eq!(
            codes(&document(":::formal A\nx\n:::example B\ny\n:::\n")),
            [IssueCode::Block]
        );
    }

    #[test]
    fn a_skip_note_stands_below_a_heading() {
        let note = ":::skip\nSkip this section if you can calculate a mean.\n:::\n";
        let out = document(&format!("## A {{#a}}\n\n{note}\nText.\n"));
        assert_eq!(out.problems, []);
        assert_eq!(out.skips, 1);
        assert!(out.html.contains(
            r#"<aside class="skip-note"><p>Skip this section if you can calculate a mean.</p>"#
        ));

        for wrong in [
            format!("## A {{#a}}\n\nText.\n\n{note}"),
            format!("## A {{#a}}\n\n:::pitfall T\nx\n:::\n\n{note}"),
            "## A {#a}\n\n:::skip\nYou know this.\n:::\n".to_owned(),
            "## A {#a}\n\n:::skip\nSkip this section if you can.\n\nOr not.\n:::\n".to_owned(),
        ] {
            assert_eq!(codes(&document(&wrong)), [IssueCode::Skip], "{wrong}");
        }
        assert_eq!(
            codes(&document(
                "## A {#a}\n\n:::skip\nSkip this section if you know [it]{C1}.\n:::\n"
            )),
            [IssueCode::Passage]
        );
    }

    #[test]
    fn block_markers_inside_code_are_text() {
        let out = document("```\n:::formal\n```\n");
        assert_eq!(out.problems, []);
        assert!(out.html.contains(":::formal"));
    }

    #[test]
    fn passage_numbers_continue_across_blocks() {
        let out = document("[a]{C1}\n\n:::pitfall T\n[b]{C2}\n:::\n\n[c]{C3}\n");
        assert_eq!(out.claims, ["C1", "C2", "C3"]);
        for (number, id) in [(0, "C1"), (1, "C2"), (2, "C3")] {
            assert!(
                out.html
                    .contains(&format!(r#"data-passage="{number}" data-claims="{id}""#))
            );
        }
    }

    #[test]
    fn identifiers_may_carry_the_dot_of_pandoc() {
        let out = document("[a]{.C1} and [b]{.C2 .C3}\n");
        assert_eq!(out.problems, []);
        assert_eq!(out.claims, ["C1", "C2", "C3"]);
        assert!(out.html.contains(r#"data-claims="C2 C3""#));
        assert!(render_reply("See {.C4}.").contains(r#"data-claims="C4">C4<"#));
    }

    #[test]
    fn a_series_shares_sections_and_passage_numbers() {
        let texts = [
            "## A {#a}\n\n[x]{C1}\n",
            "## B {#b}\n\n[y]{C2}\n",
            "## C {#a}\n",
        ];
        let (html, out) = render_series(texts, &|path| path.to_owned());
        assert_eq!(html.len(), 3);
        assert!(html[1].contains(r#"data-passage="1" data-claims="C2""#));
        assert_eq!(out.sections.len(), 2);
        assert_eq!(
            codes(&out),
            [IssueCode::Heading],
            "the identifier a is used twice"
        );
    }

    #[test]
    fn formulas_are_escaped() {
        let out = document("$a < b$ and $$c \\& d$$\n");
        assert!(out.html.contains(r#"<span class="math">a &lt; b</span>"#));
        assert!(
            out.html
                .contains(r#"<span class="math display">c \&amp; d</span>"#)
        );
    }

    #[test]
    fn fragments_reject_document_elements() {
        assert_eq!(codes(&render_fragment("[a]{C1}")), [IssueCode::Passage]);
        assert_eq!(codes(&render_fragment("## A {#a}")), [IssueCode::Heading]);
        assert_eq!(render_fragment("The value of $C$.").problems, []);
    }

    #[test]
    fn replies_link_to_the_evidence() {
        let html = render_reply("The range shrinks {C4, C5}.\n\n## Title\n\n<b>x</b>");
        assert!(
            html.contains(
                r#"<button type="button" class="cite" data-claims="C4 C5">C4 C5</button>"#
            )
        );
        assert!(html.contains(r#"<p class="reply-heading">Title</p>"#));
        assert!(!html.contains("<b>"));
    }

    #[test]
    fn unfinished_replies_are_rendered() {
        for source in ["**bo", "[link](htt", "$x", "| a | b", "```r\nx <- 1", "{C1"] {
            let _ = render_reply(source);
        }
    }

    #[test]
    fn words_are_counted_without_numbers_formulas_and_markup() {
        assert_eq!(
            count_words("The index $C = 1$ is well-known, isn't it? [Yes.]{C1}"),
            7
        );
        assert_eq!(
            count_words("Value 0.039 in [this table](https://example.org/a b), 3rd row."),
            6
        );
        assert_eq!(count_words("See ![a curve](figures/curve.svg) below."), 2);
    }
}
