# Test packages

`valid/arithmetic-mean` is a complete package with test data. It follows every rule of `docs/package-format.md`.

`faults.json` lists changes to this package. Each entry names the changes and the problem codes that a validator has to report. The Rust tests (`app/crates/primer-core/tests/package_format.rs`) and the Python tests (`skill/tests/test_primer_format.py`) apply the same list, so both validators have to reach the same result.

Every problem code appears at least once.

| Field of a change | Meaning |
| :-- | :-- |
| `write`, `append` | Write the text to the file, or add it at the end |
| `find`, `replace` | Replace every occurrence of a text |
| `set`, `value` | Set a value in a JSON file; `set` is the path to it |
| `unset` | Remove a value from a JSON file |
| `delete` | Delete the file |
| `hex` | Write bytes given in hexadecimal notation |
| `repeat`, `times` | Write a text many times |

`stage` says how far the package is: `draft` (the default) needs neither review nor seal, `reviewed` needs the review, and `sealed` needs both.
