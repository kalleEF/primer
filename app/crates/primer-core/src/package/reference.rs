//! Written forms of a source.

use super::model::Source;
use std::fmt::Write as _;

/// Number of authors that a reference names before "et al".
const NAMED_AUTHORS: usize = 6;

impl Source {
    /// Reference in Vancouver style.
    pub fn reference(&self) -> String {
        let mut out = self
            .authors
            .iter()
            .take(NAMED_AUTHORS)
            .cloned()
            .collect::<Vec<_>>()
            .join(", ");
        if self.authors.len() > NAMED_AUTHORS {
            out.push_str(", et al");
        }
        let title = self.title.trim_end_matches('.');
        let end = if title.ends_with(['?', '!']) { "" } else { "." };
        let _ = write!(out, ". {title}{end}");
        if let Some(container) = &self.container {
            let _ = write!(out, " {}.", container.trim_end_matches('.'));
        }
        let _ = write!(out, " {}", self.year);
        if let Some(volume) = &self.volume {
            let _ = write!(out, ";{volume}");
            if let Some(issue) = &self.issue {
                let _ = write!(out, "({issue})");
            }
        }
        if let Some(pages) = &self.pages {
            let _ = write!(out, ":{}", pages.replace('-', "–"));
        }
        out.push('.');
        match (&self.doi, &self.url) {
            (Some(doi), _) => {
                let _ = write!(out, " doi:{doi}");
            }
            (None, Some(url)) => {
                let _ = write!(out, " {url}");
            }
            (None, None) => {}
        }
        out
    }

    /// Short form for margins and lists, for example `O'Donnell 2007` or `Wagstaff et al. 1991`.
    pub fn short(&self) -> String {
        let family = |author: &str| match author.rsplit_once(' ') {
            // "Van Ourti T" consists of a family name and initials; "World Bank" does not.
            Some((name, initials))
                if initials
                    .chars()
                    .all(|character| character.is_uppercase() || character == '-') =>
            {
                name.to_owned()
            }
            _ => author.to_owned(),
        };
        let names = match self.authors.as_slice() {
            [] => self.title.clone(),
            [one] => family(one),
            [first, second] => format!("{} and {}", family(first), family(second)),
            [first, ..] => format!("{} et al.", family(first)),
        };
        format!("{names} {}", self.year)
    }

    /// Address for the browser. The own address comes first, because it leads to the version that
    /// was read. A DOI often leads to a page with restricted access.
    pub fn address(&self) -> Option<String> {
        self.url.clone().or_else(|| self.publisher_address())
    }

    /// Address of the published version, or the own address if there is no DOI.
    pub fn publisher_address(&self) -> Option<String> {
        self.doi
            .as_ref()
            .map(|doi| format!("https://doi.org/{doi}"))
            .or_else(|| self.url.clone())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn source(authors: &[&str], title: &str) -> Source {
        serde_json::from_value(json!({
            "id": "S1", "type": "methods", "key": true, "authors": authors, "year": 2009, "title": title,
            "container": "J Health Econ", "volume": "28", "issue": "2", "pages": "504-515",
            "doi": "10.1016/j.jhealeco.2008.02.003", "open": false, "read": "full_text",
            "used_for": "Test", "identity": { "status": "confirmed", "registry": "Crossref", "checked": "2026-12-24" }
        }))
        .expect("valid source")
    }

    #[test]
    fn references_follow_the_vancouver_style() {
        assert_eq!(
            source(&["Erreygers G"], "Correcting the Concentration Index").reference(),
            "Erreygers G. Correcting the Concentration Index. J Health Econ. 2009;28(2):504–515. doi:10.1016/j.jhealeco.2008.02.003"
        );
        assert!(
            source(&["OECD"], "Health for Everyone?")
                .reference()
                .starts_with("OECD. Health for Everyone? J Health Econ.")
        );
        let many = ["A A", "B B", "C C", "D D", "E E", "F F", "G G"];
        assert!(
            source(&many, "T")
                .reference()
                .starts_with("A A, B B, C C, D D, E E, F F, et al. T.")
        );
    }

    #[test]
    fn a_missing_text_is_the_published_version() {
        let mut source = source(&["Erreygers G"], "T");
        let doi = "https://doi.org/10.1016/j.jhealeco.2008.02.003";
        assert_eq!(source.address().as_deref(), Some(doi));
        source.url = Some("https://example.org/draft.pdf".into());
        assert_eq!(
            source.address().as_deref(),
            Some("https://example.org/draft.pdf")
        );
        assert_eq!(source.publisher_address().as_deref(), Some(doi));
    }

    #[test]
    fn short_forms_use_family_names() {
        assert_eq!(source(&["Erreygers G"], "T").short(), "Erreygers 2009");
        assert_eq!(
            source(&["Erreygers G", "Van Ourti T"], "T").short(),
            "Erreygers and Van Ourti 2009"
        );
        assert_eq!(
            source(&["O'Donnell O", "Wagstaff A", "Lindelow M"], "T").short(),
            "O'Donnell et al. 2009"
        );
        assert_eq!(source(&["OECD"], "T").short(), "OECD 2009");
        assert_eq!(source(&["World Bank"], "T").short(), "World Bank 2009");
    }
}
