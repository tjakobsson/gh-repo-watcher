## Why

The current CLI output is ad hoc text, which makes it harder to read interactively and harder to consume from scripts.

The CLI should provide predictable table, JSON, and YAML output formats for structured commands.

## What Changes

- Add `--output table|json|yaml` to structured CLI commands.
- Keep `table` as the default for human use.
- Emit stable JSON/YAML arrays or objects for automation.
- Add a YAML serialization dependency with dependency-policy documentation.
- Update README examples to demonstrate output formats.

## Capabilities

### New Capabilities

- `cli-output-formats`: Defines supported CLI output formats and expected structured output behavior.

### Modified Capabilities

- None.

## Impact

- Updates CLI command behavior for `installations`, `discover`, and future structured commands.
- Adds `PyYAML` as a runtime dependency for YAML output.
- Updates documentation and tests for output format behavior.
