//! Settings of the learner.

use serde::{Deserialize, Serialize};

/// Address of the library that is suggested on first start.
pub const DEFAULT_REPOSITORY: &str = "https://github.com/kalleEF/primer";

/// Smallest and largest text size in per cent.
pub const TEXT_SIZE: std::ops::RangeInclusive<u16> = 80..=160;

/// All settings. Missing fields take their default value, so older files stay readable.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Settings {
    /// Address of the library on GitHub.
    pub repository: String,
    /// Path of Claude Code. Empty means that the application searches for it.
    pub claude_path: String,
    /// Path of R, either `Rscript` or the folder of the installation. Empty means that the
    /// application searches for it.
    pub r_path: String,
    /// Model name or alias for the tutor. Empty means the default of Claude Code.
    pub model: String,
    /// Whether the tutor may search the web.
    pub web_search: bool,
    /// Appearance.
    pub theme: Theme,
    /// Text size in per cent.
    pub text_size: u16,
    /// Whether every released primer opens, also before its foundations are completed.
    pub open_all: bool,
}

/// Appearance of the window.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Theme {
    /// Same as Windows.
    System,
    /// Paper.
    Light,
    /// Chalkboard.
    Dark,
}

impl Default for Settings {
    fn default() -> Self {
        Self {
            repository: DEFAULT_REPOSITORY.to_owned(),
            claude_path: String::new(),
            r_path: String::new(),
            model: String::new(),
            web_search: true,
            theme: Theme::System,
            text_size: 100,
            open_all: false,
        }
    }
}

impl Settings {
    /// Removes surrounding spaces and moves values into their allowed range.
    #[must_use]
    pub fn cleaned(mut self) -> Self {
        self.repository = self.repository.trim().trim_end_matches('/').to_owned();
        self.claude_path = clean_path(&self.claude_path);
        self.r_path = clean_path(&self.r_path);
        self.model = self.model.trim().to_owned();
        self.text_size = self.text_size.clamp(*TEXT_SIZE.start(), *TEXT_SIZE.end());
        self
    }
}

/// Windows puts quotation marks around a copied path.
fn clean_path(path: &str) -> String {
    path.trim().trim_matches('"').to_owned()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn missing_fields_take_defaults() {
        let settings: Settings =
            serde_json::from_str(r#"{"web_search": false}"#).expect("readable");
        assert!(!settings.web_search);
        assert_eq!(settings.repository, DEFAULT_REPOSITORY);
    }

    #[test]
    fn values_are_cleaned() {
        let settings = Settings {
            repository: " https://github.com/a/b/ ".into(),
            claude_path: "\"C:\\Tools\\claude.exe\"".into(),
            r_path: " \"C:\\Program Files\\R\\R-4.5.2\" ".into(),
            text_size: 500,
            ..Settings::default()
        }
        .cleaned();
        assert_eq!(settings.repository, "https://github.com/a/b");
        assert_eq!(settings.claude_path, "C:\\Tools\\claude.exe");
        assert_eq!(settings.r_path, "C:\\Program Files\\R\\R-4.5.2");
        assert_eq!(settings.text_size, 160);
    }
}
