## 1. Output Formatting

- [x] 1.1 Add a shared output formatting module for table, JSON, and YAML.
- [x] 1.2 Add `PyYAML` as a runtime dependency and document the rationale.

## 2. CLI Integration

- [x] 2.1 Add `--output table|json|yaml` to `installations`.
- [x] 2.2 Add `--output table|json|yaml` to `discover`.
- [x] 2.3 Convert installation output to stable dictionaries before formatting.
- [x] 2.4 Convert repository output to stable dictionaries before formatting.

## 3. Documentation

- [x] 3.1 Update README examples to show table, JSON, and YAML output.
- [x] 3.2 Update developer guide dependency rationale for `PyYAML`.

## 4. Verification

- [x] 4.1 Add tests for table, JSON, YAML, and invalid output choices.
- [x] 4.2 Run lint, formatting, tests, and OpenSpec status checks.
