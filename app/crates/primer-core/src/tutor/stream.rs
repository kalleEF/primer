//! Interpretation of the reply stream of Claude Code (`--output-format stream-json`).

use super::command::{MARKING_TOOLS, PERMITTED_TOOLS};
use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Search or page that a reply used.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "kind", content = "value", rename_all = "snake_case")]
pub enum WebUse {
    /// Text of a web search.
    Search(String),
    /// Address of a page that was read.
    Page(String),
}

/// Why a reply failed.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Failure {
    /// Claude Code is not signed in.
    NotSignedIn,
    /// The earlier session no longer exists.
    SessionLost,
    /// A usage limit was reached.
    Limit,
    /// Anything else, such as a network problem.
    Other,
}

impl Failure {
    /// Recognises the reason from the message of Claude Code.
    pub fn from_message(message: &str) -> Self {
        let text = message.to_lowercase();
        let contains = |words: &[&str]| words.iter().any(|word| text.contains(word));
        if contains(&["no conversation found"]) {
            Self::SessionLost
        } else if contains(&[
            "not logged in",
            "not signed in",
            "isn't signed in",
            "/login",
            "auth login",
            "login expired",
            "login reached",
            "authentication error",
            "invalid api key",
        ]) {
            Self::NotSignedIn
        } else if contains(&["limit"]) && contains(&["reached", "hit your", "resets", "exceeded"]) {
            Self::Limit
        } else {
            Self::Other
        }
    }
}

/// Something that happened in the reply stream.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum StreamEvent {
    /// The reply begins.
    Started {
        /// Model that answers.
        model: String,
    },
    /// The process has a tool that the tutor must not have. The process has to be stopped.
    Forbidden {
        /// Names of the tools.
        tools: Vec<String>,
    },
    /// More text has arrived. [`StreamReader::text`] contains the whole reply so far.
    Text,
    /// The tutor uses the web.
    Web(WebUse),
    /// The reply is complete.
    Finished,
    /// The reply failed.
    Failed {
        /// Recognised reason.
        reason: Failure,
        /// Message of Claude Code.
        message: String,
    },
}

/// Collects a reply from the lines of the stream. Unknown lines are ignored, so new versions of
/// Claude Code can add events.
#[derive(Debug, Clone)]
pub struct StreamReader {
    permitted: &'static [&'static str],
    text: String,
    web: Vec<WebUse>,
    structured: Option<Value>,
    /// Whether the list of tools was seen and contains nothing forbidden.
    checked: bool,
}

impl StreamReader {
    /// Reads a reply in a conversation.
    pub fn chat() -> Self {
        Self::new(&PERMITTED_TOOLS)
    }

    /// Reads the marking of an answer.
    pub fn marking() -> Self {
        Self::new(&MARKING_TOOLS)
    }

    fn new(permitted: &'static [&'static str]) -> Self {
        Self {
            permitted,
            text: String::new(),
            web: Vec::new(),
            structured: None,
            checked: false,
        }
    }

    /// The reply so far.
    pub fn text(&self) -> &str {
        &self.text
    }

    /// Searches and pages so far.
    pub fn web(&self) -> &[WebUse] {
        &self.web
    }

    /// The part of the result that follows a schema.
    pub fn structured(&self) -> Option<&Value> {
        self.structured.as_ref()
    }

    /// Interprets one line.
    pub fn read(&mut self, line: &str) -> Vec<StreamEvent> {
        let Ok(value) = serde_json::from_str::<Value>(line.trim()) else {
            return Vec::new();
        };
        // Messages of helpers that the main conversation started would carry a parent.
        if value
            .get("parent_tool_use_id")
            .is_some_and(|parent| !parent.is_null())
        {
            return Vec::new();
        }
        match value["type"].as_str() {
            Some("system") if value["subtype"] == "init" => self.start(&value),
            // Text is only accepted after the list of tools has been checked.
            Some("stream_event") if self.checked => self.partial(&value["event"]),
            Some("assistant") if self.checked => self.tools(&value["message"]["content"]),
            Some("result") => self.finish(&value),
            _ => Vec::new(),
        }
    }

    fn start(&mut self, value: &Value) -> Vec<StreamEvent> {
        let Some(tools) = value["tools"].as_array() else {
            return vec![StreamEvent::Forbidden {
                tools: vec!["unknown".to_owned()],
            }];
        };
        let forbidden: Vec<String> = tools
            .iter()
            .map(|tool| tool.as_str().unwrap_or("unknown").to_owned())
            .filter(|tool| !self.permitted.contains(&tool.as_str()))
            .collect();
        if forbidden.is_empty() {
            self.checked = true;
            vec![StreamEvent::Started {
                model: value["model"].as_str().unwrap_or_default().to_owned(),
            }]
        } else {
            vec![StreamEvent::Forbidden { tools: forbidden }]
        }
    }

    fn partial(&mut self, event: &Value) -> Vec<StreamEvent> {
        match event["type"].as_str() {
            Some("content_block_start") if event["content_block"]["type"] == "text" => {
                // Text before and after a web search belongs to separate paragraphs.
                if !self.text.is_empty() && !self.text.ends_with('\n') {
                    self.text.push_str("\n\n");
                }
                Vec::new()
            }
            Some("content_block_delta") if event["delta"]["type"] == "text_delta" => {
                self.text
                    .push_str(event["delta"]["text"].as_str().unwrap_or_default());
                vec![StreamEvent::Text]
            }
            _ => Vec::new(),
        }
    }

    fn tools(&mut self, content: &Value) -> Vec<StreamEvent> {
        let mut events = Vec::new();
        for block in content
            .as_array()
            .into_iter()
            .flatten()
            .filter(|block| block["type"] == "tool_use")
        {
            let input = &block["input"];
            let used = match block["name"].as_str() {
                Some("WebSearch") => input["query"]
                    .as_str()
                    .map(|query| WebUse::Search(query.to_owned())),
                Some("WebFetch") => input["url"]
                    .as_str()
                    .map(|url| WebUse::Page(url.to_owned())),
                _ => None,
            };
            if let Some(used) = used
                && !self.web.contains(&used)
            {
                self.web.push(used.clone());
                events.push(StreamEvent::Web(used));
            }
        }
        events
    }

    fn finish(&mut self, value: &Value) -> Vec<StreamEvent> {
        let message = value["result"].as_str().unwrap_or_default();
        let failed = value["is_error"].as_bool().unwrap_or(false) || value["subtype"] != "success";
        if failed {
            let message = if message.is_empty() {
                value["errors"]
                    .as_array()
                    .map(|errors| {
                        errors
                            .iter()
                            .filter_map(Value::as_str)
                            .collect::<Vec<_>>()
                            .join(" ")
                    })
                    .unwrap_or_default()
            } else {
                message.to_owned()
            };
            return vec![StreamEvent::Failed {
                reason: Failure::from_message(&message),
                message,
            }];
        }
        if !self.checked {
            // Without the list, nobody knows what the reply was able to do
            return vec![StreamEvent::Failed {
                reason: Failure::Other,
                message: "Claude Code did not say which tools it has, so its reply was refused."
                    .to_owned(),
            }];
        }
        if self.text.trim().is_empty() {
            message.clone_into(&mut self.text);
        }
        self.structured = value
            .get("structured_output")
            .filter(|output| output.is_object())
            .cloned();
        vec![StreamEvent::Finished]
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn read(lines: &[&str]) -> (StreamReader, Vec<StreamEvent>) {
        read_with(StreamReader::chat(), lines)
    }

    fn read_with(mut reader: StreamReader, lines: &[&str]) -> (StreamReader, Vec<StreamEvent>) {
        let events = lines.iter().flat_map(|line| reader.read(line)).collect();
        (reader, events)
    }

    const INIT: &str = r#"{"type":"system","subtype":"init","tools":["WebFetch","WebSearch"],"mcp_servers":[],"model":"claude-test"}"#;

    #[test]
    fn a_reply_with_a_web_search_is_collected() {
        let (reader, events) = read(&[
            r#"{"type":"active_goal","value":null}"#,
            INIT,
            r#"{"type":"stream_event","event":{"type":"message_start"},"parent_tool_use_id":null}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}},"parent_tool_use_id":null}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Let me "}},"parent_tool_use_id":null}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"look."}},"parent_tool_use_id":null}"#,
            r#"{"type":"assistant","message":{"content":[{"type":"text","text":"Let me look."}]},"parent_tool_use_id":null}"#,
            r#"{"type":"assistant","message":{"content":[{"type":"tool_use","name":"WebSearch","input":{"query":"concentration index"}}]},"parent_tool_use_id":null}"#,
            r#"{"type":"assistant","message":{"content":[{"type":"tool_use","name":"WebFetch","input":{"url":"https://example.org/a","prompt":"x"}}]},"parent_tool_use_id":null}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}},"parent_tool_use_id":null}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Found it."}},"parent_tool_use_id":null}"#,
            r#"{"type":"result","subtype":"success","is_error":false,"result":"Found it.","session_id":"x"}"#,
        ]);
        assert_eq!(reader.text(), "Let me look.\n\nFound it.");
        assert_eq!(
            reader.web(),
            [
                WebUse::Search("concentration index".into()),
                WebUse::Page("https://example.org/a".into())
            ]
        );
        assert_eq!(
            events.first(),
            Some(&StreamEvent::Started {
                model: "claude-test".into()
            })
        );
        assert_eq!(events.last(), Some(&StreamEvent::Finished));
    }

    #[test]
    fn any_other_tool_is_reported_and_its_text_is_ignored() {
        let (reader, events) = read(&[
            r#"{"type":"system","subtype":"init","tools":["WebSearch","Write","Bash"],"model":"m"}"#,
            r#"{"type":"stream_event","event":{"type":"content_block_delta","delta":{"type":"text_delta","text":"x"}}}"#,
        ]);
        assert_eq!(
            events,
            [StreamEvent::Forbidden {
                tools: vec!["Write".into(), "Bash".into()]
            }]
        );
        assert_eq!(reader.text(), "");
    }

    #[test]
    fn a_missing_list_of_tools_counts_as_forbidden() {
        let (_, events) = read(&[r#"{"type":"system","subtype":"init","model":"m"}"#]);
        assert!(matches!(events.as_slice(), [StreamEvent::Forbidden { .. }]));
    }

    #[test]
    fn a_reply_without_a_list_of_tools_is_refused() {
        let (reader, events) = read(&[
            r#"{"type":"stream_event","event":{"type":"content_block_delta","delta":{"type":"text_delta","text":"x"}}}"#,
            r#"{"type":"result","subtype":"success","is_error":false,"result":"x"}"#,
        ]);
        assert!(matches!(events.as_slice(), [StreamEvent::Failed { .. }]));
        assert_eq!(reader.text(), "");
    }

    #[test]
    fn a_marking_has_no_tool_except_its_own_form() {
        // List of tools of Claude Code 2.1.358 with a schema and `--tools ""`, recorded on
        // 25 December 2026.
        let init = r#"{"type":"system","subtype":"init","tools":["StructuredOutput"],"model":"m"}"#;
        let result = r#"{"type":"result","subtype":"success","is_error":false,"result":"","structured_output":{"advice":""}}"#;
        let (reader, events) = read_with(StreamReader::marking(), &[init, result]);
        assert_eq!(events.last(), Some(&StreamEvent::Finished));
        assert!(reader.structured().is_some());

        let (_, events) = read_with(StreamReader::marking(), &[INIT, result]);
        assert!(matches!(
            events.first(),
            Some(StreamEvent::Forbidden { .. })
        ));
    }

    #[test]
    fn a_missing_sign_in_is_recognised() {
        // Message of Claude Code 2.1.358 without a login, recorded on 24 December 2026.
        let (_, events) = read(&[
            INIT,
            r#"{"type":"result","subtype":"success","is_error":true,"result":"Not logged in · Please run /login"}"#,
        ]);
        assert!(matches!(
            events.last(),
            Some(StreamEvent::Failed {
                reason: Failure::NotSignedIn,
                ..
            })
        ));
    }

    #[test]
    fn a_lost_session_and_a_limit_are_recognised() {
        assert_eq!(
            Failure::from_message("No conversation found with session ID: 1"),
            Failure::SessionLost
        );
        assert_eq!(
            Failure::from_message("You've hit your session limit · resets 3pm"),
            Failure::Limit
        );
        assert_eq!(Failure::from_message("Connection error"), Failure::Other);
    }

    #[test]
    fn the_result_is_used_when_no_partial_text_arrived() {
        let (reader, _) = read(&[
            INIT,
            r#"{"type":"result","subtype":"success","is_error":false,"result":"Short."}"#,
        ]);
        assert_eq!(reader.text(), "Short.");
    }

    #[test]
    fn unknown_and_broken_lines_are_ignored() {
        let (_, events) = read(&["", "no json", r#"{"type":"future_event"}"#, "[]", "null"]);
        assert_eq!(events, []);
    }
}
