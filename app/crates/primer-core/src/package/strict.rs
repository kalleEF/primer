//! Strict reading of JSON. A field that stands twice or an explicit `null` is an error, because both
//! usually are mistakes of the author and other programs read them in different ways.

use serde::de::{Deserialize, Deserializer, Error, MapAccess, SeqAccess, Visitor};
use std::collections::BTreeSet;
use std::fmt;

/// Checks a text without keeping its content.
pub fn check(text: &str) -> serde_json::Result<()> {
    serde_json::from_str::<Strict>(text).map(|_| ())
}

struct Strict;

impl<'de> Deserialize<'de> for Strict {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        deserializer.deserialize_any(StrictVisitor)
    }
}

struct StrictVisitor;

impl<'de> Visitor<'de> for StrictVisitor {
    type Value = Strict;

    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("a value")
    }

    fn visit_bool<E>(self, _: bool) -> Result<Strict, E> {
        Ok(Strict)
    }

    fn visit_i64<E>(self, _: i64) -> Result<Strict, E> {
        Ok(Strict)
    }

    fn visit_u64<E>(self, _: u64) -> Result<Strict, E> {
        Ok(Strict)
    }

    fn visit_f64<E>(self, _: f64) -> Result<Strict, E> {
        Ok(Strict)
    }

    fn visit_str<E>(self, _: &str) -> Result<Strict, E> {
        Ok(Strict)
    }

    fn visit_unit<E: Error>(self) -> Result<Strict, E> {
        Err(E::custom("null is not allowed; leave the field out"))
    }

    fn visit_seq<A: SeqAccess<'de>>(self, mut items: A) -> Result<Strict, A::Error> {
        while items.next_element::<Strict>()?.is_some() {}
        Ok(Strict)
    }

    fn visit_map<A: MapAccess<'de>>(self, mut fields: A) -> Result<Strict, A::Error> {
        let mut seen = BTreeSet::new();
        while let Some(name) = fields.next_key::<String>()? {
            if seen.contains(&name) {
                return Err(A::Error::custom(format!(
                    "the field \"{name}\" stands twice in the same object"
                )));
            }
            fields.next_value::<Strict>()?;
            seen.insert(name);
        }
        Ok(Strict)
    }
}

#[cfg(test)]
mod tests {
    use super::check;

    #[test]
    fn repeated_fields_and_null_are_refused() {
        assert!(check(r#"{"a": [1, -2.5, "x", true, {"b": {}}], "b": 1}"#).is_ok());
        assert!(check(r#"{"a": 1, "a": 1}"#).is_err());
        assert!(check(r#"[{"b": {"c": 1, "d": 2, "c": 3}}]"#).is_err());
        assert!(check(r#"{"a": null}"#).is_err());
    }
}
