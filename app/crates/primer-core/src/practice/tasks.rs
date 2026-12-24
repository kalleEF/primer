//! Comparison of the learner's results with the expected ones.

use crate::markdown::render_fragment;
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
    /// What the check has found.
    pub result: String,
    /// What helps the learner, as HTML.
    pub advice: Option<String>,
    /// Expression whose value was compared.
    pub expression: String,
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
    let Check {
        label, tolerance, ..
    } = check;
    let answer = |passed, result, advice: Option<&str>| CheckResult {
        passed,
        result,
        advice: advice.map(|text| render_fragment(text).html),
        expression: check.value.clone(),
    };
    let value = match calculated {
        Some(Calculated::Value(value)) if value.is_finite() => *value,
        other => {
            let reason = match other {
                Some(Calculated::Problem(problem)) => format!(" R says: {problem}"),
                _ => String::new(),
            };
            return answer(
                false,
                format!("{label} could not be calculated.{reason}"),
                Some(&format!("The check needs {}.", check.needs)),
            );
        }
    };
    let close = |target: f64| (value - target).abs() <= *tolerance;
    let shown = number(value, *tolerance);
    if close(check.expected) {
        return answer(true, format!("{label} is {shown}."), None);
    }
    match check.slips.iter().flatten().find(|slip| close(slip.value)) {
        Some(slip) => answer(false, format!("{label} is {shown}."), Some(&slip.feedback)),
        None => answer(
            false,
            format!("{label} is {shown}. This is not the expected value."),
            None,
        ),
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
        assert_eq!(judgement.checks[0].result, "C for women is −0.2289.");
        assert_eq!(judgement.checks[1].result, "Mean is 12.4.");
        assert_eq!(judgement.checks[1].expression, "m");
    }

    #[test]
    fn typical_errors_get_their_own_feedback() {
        let judgement = judge(
            &task(),
            &[Calculated::Value(-0.2152), Calculated::Value(20.0)],
        );
        assert!(!judgement.passed);
        assert_eq!(judgement.checks[0].result, "C for women is −0.2152.");
        assert_eq!(
            judgement.checks[0].advice.as_deref(),
            Some("<p>The weights are missing.</p>\n")
        );
        assert_eq!(
            judgement.checks[1].result,
            "Mean is 20.0. This is not the expected value."
        );
    }

    #[test]
    fn missing_results_are_explained() {
        let problem = Calculated::Problem("object 'x' not found".into());
        let judgement = judge(&task(), &[problem]);
        assert_eq!(
            judgement.checks[0].result,
            "C for women could not be calculated. R says: object 'x' not found"
        );
        assert_eq!(
            judgement.checks[0].advice.as_deref(),
            Some("<p>The check needs a table <code>x</code>.</p>\n")
        );
        assert_eq!(judgement.checks[1].result, "Mean could not be calculated.");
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
