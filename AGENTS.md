# AGENTS.md

## Project Process

- Use OpenSpec for proposed changes before substantial implementation work.
- Do not implement substantial behavior, architecture, dependency, or documentation-structure changes without an OpenSpec change.
- Record architecturally significant decisions as ADRs.
- ADRs live in `docs/adr/` and follow the style described by https://adr.github.io.
- Keep OpenSpec artifacts in the format required by the active OpenSpec schema.

## Documentation

- Use AsciiDoc (`.adoc`) for human-facing project documentation.
- Keep `README.md` concise and use it as the repository entrypoint and quickstart.
- When writing project documentation, ensure the developer guide explains architecture and tech stack decisions and references relevant ADRs.
- Prefer Mermaid diagrams when practical.
- Use ASCII diagrams as a fallback when Mermaid is awkward or less readable.

## Validation

- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Format check: `uv run ruff format --check .`
- Typecheck: not configured.

## Dependency Policy

- Do not add copyleft dependencies.
- Prefer zero or minimal runtime dependencies.
- Dependencies must use one of: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC.
- New runtime dependencies require an ADR or an update to an existing dependency ADR.
- Development dependencies must be documented and justified in `docs/developer-guide.adoc`.

## Product Constraints

- The initial implementation must support local development from a developer machine.
- The long-term product is a GitHub App integration that may run outside a developer machine.
- The integration uses a GitHub App installed at the organization level.
- Repository discovery includes all repositories accessible to the GitHub App installation by default.
- Per-repository noisy features must be opt-in through future repository configuration.
- Do not create dashboard issues by default.
- Do not create pull requests by default.
- Do not modify repositories during discovery.

## Implementation Preferences

- Prefer standard-library implementations where practical.
- Avoid GitHub SDKs or web frameworks unless a future ADR justifies them.
