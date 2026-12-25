//! Command line of Claude Code.

use std::path::{Path, PathBuf};
use uuid::Uuid;

/// Tools the tutor may have. Everything else leads to an immediate stop.
pub const PERMITTED_TOOLS: [&str; 2] = ["WebSearch", "WebFetch"];

/// Tools of a marking. Claude Code lists the form for the result as a tool.
pub const MARKING_TOOLS: [&str; 1] = ["StructuredOutput"];

/// Variables that are removed from the environment of the process. With them, Claude Code would
/// bill the API and ignore the learner's Claude plan.
pub const REMOVED_VARIABLES: [&str; 2] = ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"];

/// Options without which the connection cannot work safely.
const REQUIRED_OPTIONS: [&str; 10] = [
    "--system-prompt-file",
    "--output-format",
    "--include-partial-messages",
    "--tools",
    "--allowedTools",
    "--disallowedTools",
    "--strict-mcp-config",
    "--disable-slash-commands",
    "--session-id",
    "--json-schema",
];

/// Abilities of the installed version, read from `claude --help`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Abilities {
    safe_mode: bool,
}

impl Abilities {
    /// Reads the help text. The result is an error if a required option is missing; it names the
    /// first missing option.
    pub fn from_help(help: &str) -> Result<Self, &'static str> {
        let has = |option: &str| {
            help.split(|character: char| {
                character.is_whitespace() || matches!(character, ',' | '=' | '<' | '[')
            })
            .any(|word| word == option)
        };
        match REQUIRED_OPTIONS
            .into_iter()
            .find(|option| !has(option) && !hidden(option))
        {
            Some(missing) => Err(missing),
            None => Ok(Self {
                safe_mode: has("--safe-mode"),
            }),
        }
    }
}

/// `claude --help` does not list every option, as the documentation states. These options exist
/// in all versions that have the others.
fn hidden(option: &str) -> bool {
    option == "--system-prompt-file"
}

/// Start or continuation of a conversation.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Session {
    /// A new session with this identifier.
    New(Uuid),
    /// Continuation of an earlier session.
    Resume(Uuid),
}

/// Arguments for a message to the tutor. The message itself goes through standard input.
pub fn chat(
    abilities: Abilities,
    instructions: &Path,
    session: Session,
    model: &str,
    web_search: bool,
) -> Vec<String> {
    let mut arguments = common(abilities, instructions, model);
    extend(
        &mut arguments,
        &[
            "--output-format",
            "stream-json",
            "--verbose",
            "--include-partial-messages",
        ],
    );
    if web_search {
        let tools = PERMITTED_TOOLS.join(",");
        extend(
            &mut arguments,
            &["--tools", &tools, "--allowedTools", &tools],
        );
    } else {
        extend(&mut arguments, &["--tools", ""]);
    }
    match session {
        Session::New(id) => extend(&mut arguments, &["--session-id", &id.to_string()]),
        Session::Resume(id) => extend(&mut arguments, &["--resume", &id.to_string()]),
    }
    arguments
}

/// Arguments for marking a text answer: no tools, no stored conversation, result in a fixed form.
/// The stream starts with the list of tools, which is checked before anything is accepted.
pub fn marking(
    abilities: Abilities,
    instructions: &Path,
    schema: &str,
    model: &str,
) -> Vec<String> {
    let mut arguments = common(abilities, instructions, model);
    extend(
        &mut arguments,
        &[
            "--output-format",
            "stream-json",
            "--verbose",
            "--json-schema",
            schema,
            "--tools",
            "",
            "--no-session-persistence",
        ],
    );
    arguments
}

fn common(abilities: Abilities, instructions: &Path, model: &str) -> Vec<String> {
    let mut arguments = Vec::new();
    let file = instructions.to_string_lossy();
    extend(
        &mut arguments,
        &[
            "--print",
            "--system-prompt-file",
            &file,
            "--disallowedTools",
            "mcp__*",
            "--strict-mcp-config",
            "--disable-slash-commands",
        ],
    );
    if abilities.safe_mode {
        extend(&mut arguments, &["--safe-mode"]);
    }
    if !model.is_empty() {
        extend(&mut arguments, &["--model", model]);
    }
    arguments
}

fn extend(arguments: &mut Vec<String>, more: &[&str]) {
    arguments.extend(more.iter().map(|&argument| argument.to_owned()));
}

/// Whether a model name can be passed on. It must not look like an option.
pub fn is_valid_model(model: &str) -> bool {
    model.is_empty()
        || (model.len() <= 80
            && !model.starts_with('-')
            && model.chars().all(|character| {
                character.is_ascii_alphanumeric() || "-_.:/[]".contains(character)
            }))
}

/// Names of the program file, in the order in which they are searched.
pub fn program_names(windows: bool) -> &'static [&'static str] {
    if windows {
        &["claude.exe", "claude.cmd"]
    } else {
        &["claude"]
    }
}

/// Places where Claude Code is usually installed, in addition to the search path.
pub fn usual_places(variable: impl Fn(&str) -> Option<String>) -> Vec<PathBuf> {
    [
        ("USERPROFILE", r".local\bin\claude.exe"),
        ("LOCALAPPDATA", r"Microsoft\WinGet\Links\claude.exe"),
        ("APPDATA", r"npm\claude.cmd"),
        ("USERPROFILE", r"scoop\shims\claude.exe"),
        ("HOME", ".local/bin/claude"),
    ]
    .into_iter()
    .filter_map(|(name, path)| Some(PathBuf::from(variable(name)?).join(path)))
    .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    const HELP: &str = "
  --allowedTools, --allowed-tools <tools...>  Tools that run without asking
  --disable-slash-commands                    Disable all skills
  --disallowedTools, --disallowed-tools <t>   Deny rules
  --include-partial-messages                  Include partial messages
  --json-schema <schema>                      JSON Schema
  --output-format <format>                    Output format
  --safe-mode                                 Start without customisations
  --session-id <uuid>                         Use a session id
  --strict-mcp-config                         Only use given servers
  --tools <tools...>                          Built-in tools";

    fn has_pair(arguments: &[String], name: &str, value: &str) -> bool {
        arguments
            .windows(2)
            .any(|pair| pair[0] == name && pair[1] == value)
    }

    #[test]
    fn help_text_shows_the_abilities() {
        assert_eq!(
            Abilities::from_help(HELP),
            Ok(Abilities { safe_mode: true })
        );
        assert_eq!(
            Abilities::from_help(&HELP.replace("--safe-mode", "--other")),
            Ok(Abilities { safe_mode: false })
        );
        assert_eq!(
            Abilities::from_help(&HELP.replace("--tools <", "--toolset <")),
            Err("--tools")
        );
    }

    #[test]
    fn the_real_help_text_is_understood() {
        let help = include_str!("../../../../tests/window/claude-help.txt");
        assert_eq!(
            Abilities::from_help(help),
            Ok(Abilities { safe_mode: true })
        );
    }

    #[test]
    fn tutor_gets_only_web_tools() {
        let abilities = Abilities { safe_mode: true };
        let id = Uuid::nil();
        let with_web = chat(abilities, Path::new("rules.md"), Session::New(id), "", true);
        assert!(has_pair(&with_web, "--tools", "WebSearch,WebFetch"));
        assert!(has_pair(&with_web, "--disallowedTools", "mcp__*"));
        assert!(has_pair(&with_web, "--session-id", &id.to_string()));
        assert!(with_web.contains(&"--safe-mode".to_owned()));
        assert!(!with_web.contains(&"--model".to_owned()));

        let without_web = chat(
            abilities,
            Path::new("rules.md"),
            Session::Resume(id),
            "sonnet",
            false,
        );
        assert!(has_pair(&without_web, "--tools", ""));
        assert!(!without_web.iter().any(|argument| argument.contains("Web")));
        assert!(has_pair(&without_web, "--resume", &id.to_string()));
        assert!(has_pair(&without_web, "--model", "sonnet"));
    }

    #[test]
    fn marking_has_no_tools_and_leaves_no_session() {
        let arguments = marking(Abilities { safe_mode: false }, Path::new("m.md"), "{}", "");
        assert!(has_pair(&arguments, "--tools", ""));
        assert!(arguments.contains(&"--no-session-persistence".to_owned()));
        assert!(!arguments.contains(&"--safe-mode".to_owned()));
    }

    #[test]
    fn model_names_cannot_smuggle_options() {
        for model in ["", "sonnet", "claude-opus-5-6", "claude-opus-5-6[1m]"] {
            assert!(is_valid_model(model), "{model}");
        }
        for model in ["--dangerously-skip-permissions", "a b", "x;y", "\"x\""] {
            assert!(!is_valid_model(model), "{model}");
        }
    }
}
