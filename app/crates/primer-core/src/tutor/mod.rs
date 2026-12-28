//! The tutor: teaching instructions, command line, reply stream and marking.
//!
//! The tutor is Claude, reached through Claude Code. This module prepares everything that is sent
//! and interprets everything that comes back. Starting the process is the task of the program.

pub mod command;
mod marking;
mod stream;
mod teaching;

pub use marking::{
    UnreadableMarking, marking_instructions, marking_message, marking_schema, read_marking,
};
pub use stream::{Failure, StreamEvent, StreamReader, WebUse};
pub use teaching::{
    AttachedStep, Neighbour, Situation, Surroundings, Work, instructions, message, resumed_message,
};

use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use uuid::Uuid;

/// Who wrote a message.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Author {
    /// The learner.
    Learner,
    /// The tutor.
    Tutor,
}

/// A message in the tutor panel.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Message {
    /// Who wrote it.
    pub author: Author,
    /// Text in Markdown.
    pub text: String,
    /// Passage that the learner had selected.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub selection: Option<String>,
    /// Searches and pages that the reply used.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub web: Vec<WebUse>,
    /// Time of the message.
    pub at: Timestamp,
}

/// Conversation about one package.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Conversation {
    /// Version of the package the tutor was instructed with.
    pub version: String,
    /// Session of Claude Code that can be continued.
    pub session: Option<Uuid>,
    /// All messages in order.
    pub messages: Vec<Message>,
    /// Number of messages at the beginning that the tutor no longer knows.
    pub forgotten: usize,
    /// How often the conversation was forgotten or cleared. An exchange that was running at that
    /// moment recognises it by this number, also if there were no messages yet.
    pub resets: u32,
}

impl Conversation {
    /// Lets the tutor forget everything so far, because a new quiz or refresher asks questions whose
    /// answers the tutor has discussed. The learner still sees the messages.
    pub fn forget(&mut self) {
        self.session = None;
        self.forgotten = self.messages.len();
        self.resets = self.resets.wrapping_add(1);
    }

    /// Deletes all messages.
    pub fn clear(&mut self) {
        *self = Self {
            resets: self.resets.wrapping_add(1),
            ..Self::default()
        };
    }

    /// Adds a question with its reply. `asked_in` is the state in which the learner has asked. If the
    /// conversation was cleared or forgotten since then, the tutor forgets this exchange as well.
    pub fn complete(
        &mut self,
        asked_in: &Self,
        session: Option<Uuid>,
        version: &str,
        exchange: [Message; 2],
    ) {
        self.messages.extend(exchange);
        if self.resets == asked_in.resets {
            self.session = session;
            version.clone_into(&mut self.version);
        } else {
            self.forget();
        }
    }

    /// Messages that a new session has to know.
    pub fn known(&self) -> &[Message] {
        &self.messages[self.forgotten.min(self.messages.len())..]
    }

    /// Session to continue, if it was started with the same version of the package.
    pub fn resumable(&self, version: &str) -> Option<Uuid> {
        self.session.filter(|_| self.version == version)
    }
}
