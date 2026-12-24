//! Comparison of the learner's results with the expected ones.

use crate::package::{Check, Task};
use serde::{Deserialize, Serialize};

/// Result of an expression that R has calculated for a check.
#[derive(Debug, Clone, PartialEq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Calculated {
    /// A number.
    Value(f64),
    /// Reason why there is no number.
    Problem(String),
}

/// Result of a task.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Judgement {
    /// Whether all results are right.
    pub passed: bool,
    /// Every check in order.
    pub checks: Vec<CheckResult>,
}

/// Result of a check.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct CheckResult {
    /// Whether the result is right.
    pub passed: bool,
    /// Explanation for the learner.
    pub message: String,
}

/// Compares the calculated numbers with the expected ones.
pub fn judge(task: &Task, calculated: &[Calculated]) -> Judgement {
    let checks: Vec<CheckResult> = task
        .checks
        .iter()
        .enumerate()
        .map(|(index, check)| compare(check, calculated.get(index)))
        .collect();
    Judgement {
        passed: checks.iter().all(|check| check.passed),
        checks,
    }
}

fn compare(check: &Check, calculated: Option<&Calculated>) -> CheckResult {
    let label = &check.label;
    let value = match calculated {
        Some(Calculated::Value(value)) if value.is_finite() => *value,
        Some(Calculated::Problem(problem)) => {
            return CheckResult {
                passed: false,
                message: format!(
                    "{label}: the check needs {}. R says: {problem}",
                    check.needs
                ),
            };
        }
        _ => {
            return CheckResult {
                passed: false,
                message: format!("{label}: the check needs {}.", check.needs),
            };
        }
    };
    let close = |target: f64| (value - target).abs() <= check.tolerance;
    let shown = number(value, check.tolerance);
    if close(check.expected) {
        return CheckResult {
            passed: true,
            message: format!("{label} is {shown}."),
        };
    }
    let slip = check.slips.iter().flatten().find(|slip| close(slip.value));
    CheckResult {
        passed: false,
        message: match slip {
            Some(slip) => format!("{label} is {shown}. {}", slip.feedback),
            None => format!("{label} is {shown}. This is not the expected value."),
        },
    }
}

/// Number with as many decimals as the tolerance makes meaningful, and with a real minus sign.
fn number(value: f64, tolerance: f64) -> String {
    let mut decimals = 0;
    let mut step = 1.0;
    while step > tolerance && decimals < 8 {
        step /= 10.0;
        decimals += 1;
    }
    format!("{value:.decimals$}").replace('-', "\u{2212}")
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn task() -> Task {
        serde_json::from_value(json!({
            "chunk": "a", "title": "A", "goal": "G1", "hints": ["h"], "explanation": "e", "claims": [],
            "checks": [
                { "label": "C for women", "value": "x", "needs": "a table `x`", "expected": -0.2289,
                  "tolerance": 0.0005, "slips": [{ "value": -0.2153, "feedback": "The weights are missing." }] },
                { "label": "Mean", "value": "m", "needs": "a number `m`", "expected": 12.0, "tolerance": 0.5 }
            ]
        }))
        .expect("valid task")
    }

    #[test]
    fn results_within_the_tolerance_pass() {
        let judgement = judge(
            &task(),
            &[Calculated::Value(-0.22893), Calculated::Value(12.4)],
        );
        assert!(judgement.passed);
        assert_eq!(judgement.checks[0].message, "C for women is −0.2289.");
        assert_eq!(judgement.checks[1].message, "Mean is 12.4.");
    }

    #[test]
    fn typical_errors_get_their_own_feedback() {
        let judgement = judge(
            &task(),
            &[Calculated::Value(-0.2152), Calculated::Value(20.0)],
        );
        assert!(!judgement.passed);
        assert_eq!(
            judgement.checks[0].message,
            "C for women is −0.2152. The weights are missing."
        );
        assert_eq!(
            judgement.checks[1].message,
            "Mean is 20.0. This is not the expected value."
        );
    }

    #[test]
    fn missing_results_are_explained() {
        let problem = Calculated::Problem("object 'x' not found".into());
        let judgement = judge(&task(), &[problem]);
        assert_eq!(
            judgement.checks[0].message,
            "C for women: the check needs a table `x`. R says: object 'x' not found"
        );
        assert_eq!(
            judgement.checks[1].message,
            "Mean: the check needs a number `m`."
        );
    }

    #[test]
    fn values_are_read_from_the_report_of_r() {
        let values: Vec<Calculated> =
            serde_json::from_str(r#"[{"value":0.5},{"problem":"no"}]"#).expect("readable");
        assert_eq!(
            values,
            [Calculated::Value(0.5), Calculated::Problem("no".into())]
        );
    }
}
