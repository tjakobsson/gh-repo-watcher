## Context

`gh-repo-watcher` currently prints tab-separated text for installation and repository discovery output. That is simple, but it is not a good human-facing table and it is not a stable machine interface.

The project already expects YAML support later and has a restricted dependency policy. YAML output should use a real serializer instead of a hand-written YAML emitter.

## Goals / Non-Goals

**Goals:**

- Add `--output table|json|yaml` to structured output commands.
- Keep table output as the default.
- Use stable field names for JSON/YAML.
- Document the YAML dependency rationale.

**Non-Goals:**

- No filtering/query language.
- No persistent inventory.
- No custom properties implementation in this change.

## Decisions

### Use a Shared Output Formatter

Structured commands will convert domain objects or API responses into dictionaries, then pass those dictionaries to a small shared formatter.

This keeps command logic separate from presentation logic and avoids each command growing its own JSON/YAML/table handling.

### Add PyYAML for YAML Output

The project will use `PyYAML` for YAML serialization. It is MIT licensed, widely adopted in the Python ecosystem, and avoids maintaining a partial YAML implementation.

Alternatives considered:

- Hand-written YAML: not robust and easy to get subtly wrong.
- No YAML support: conflicts with the requested CLI behavior.

### Table Output Is Human-Focused

Table output will be aligned columns with headers. JSON/YAML output is the stable automation interface.

## Risks / Trade-offs

- Adds a runtime dependency → Mitigate by documenting license/community rationale.
- Table formatting may not be ideal for all terminal widths → Keep it simple and provide JSON/YAML for exact consumption.
