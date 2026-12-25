//! Protection of the learner's own data.
//!
//! Code and output of the step for own data can contain records of people and stay on this computer.
//! The interface does not offer them to the tutor. This module checks once more what the program is
//! about to attach to a message.

/// Shorter pieces, such as `[1] 12`, say nothing about their origin.
const SHORTEST: usize = 8;

/// Number of bytes that are kept from other steps. Without them, the check only gets stricter.
const KEPT: usize = 4_000_000;

/// Output of the step for own data, and output that is known to come from elsewhere.
#[derive(Debug, Clone, Default)]
pub struct Private {
    own: String,
    elsewhere: String,
}

impl Private {
    /// Adds output of the step.
    pub fn add(&mut self, output: &str) {
        self.own.push_str(output);
    }

    /// Adds output of another step. It may contain the same lines, such as the heading of a table.
    pub fn add_elsewhere(&mut self, output: &str) {
        if self.elsewhere.len() > KEPT {
            self.elsewhere.clear();
        }
        self.elsewhere.push_str(output);
    }

    /// Whether a text contains a line of the step. `code` is its code as the learner has written it,
    /// and `delivered` the document of the package, which contains the original code as well.
    pub fn is_in(&self, text: &str, code: &str, delivered: &str) -> bool {
        text.lines()
            .map(str::trim)
            .filter(|line| line.chars().count() >= SHORTEST)
            .any(|line| {
                (self.own.contains(line) || code.contains(line))
                    && !self.elsewhere.contains(line)
                    && !delivered.contains(line)
            })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn records_of_people_are_recognised() {
        let mut private = Private::default();
        let delivered = "own <- fread(my_file)\nown[, .(mean = mean(value))]";
        let code = "my_file <- \"C:/patients.csv\"\nown <- fread(my_file)";
        private.add("        name   age\n1: Erika Muster 47\n");
        private.add_elsewhere("        name   age\n1: Invented   12\n");
        let found = |text: &str| private.is_in(text, code, delivered);

        assert!(found("1: Erika Muster 47"));
        assert!(found("The text above.\n\n  Erika Muster 47\nand below"));
        assert!(found("my_file <- \"C:/patients.csv\""));
        assert!(!found("own <- fread(my_file)"), "code of the package");
        assert!(!found("        name   age"), "also printed by another step");
        assert!(!found("a passage of the explainer"));
        assert!(!found("47"), "too short to say anything");
    }
}
