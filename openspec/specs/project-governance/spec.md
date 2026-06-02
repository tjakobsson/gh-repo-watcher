# Project Governance Specification

## Purpose
TBD - describe the project governance capability.

## Requirements

### Requirement: Canonical contributor and agent constraints
The project SHALL maintain `AGENTS.md` as the canonical operating constraint file for contributors and agents working in the repository.

#### Scenario: Contributor looks for repository working rules
- **WHEN** a contributor or agent starts work in the repository
- **THEN** `AGENTS.md` describes the required OpenSpec workflow, ADR expectations, documentation format, diagram preference, dependency policy, and product constraints

### Requirement: OpenSpec change management
The project SHALL use OpenSpec for proposed changes before substantial implementation work begins.

#### Scenario: Substantial change is proposed
- **WHEN** a contributor proposes a substantial behavior, architecture, dependency, or documentation-structure change
- **THEN** the change is captured in OpenSpec artifacts before implementation proceeds

### Requirement: ADR decision log
The project SHALL record architecturally significant decisions as ADRs under `docs/adr/` using an ADR style aligned with `https://adr.github.io`.

#### Scenario: Architectural decision is made
- **WHEN** a decision affects architecture, dependencies, permissions, persistence, documentation conventions, or project process
- **THEN** an ADR records the context, decision, status, and consequences

### Requirement: AsciiDoc project documentation
The project SHALL use AsciiDoc for human-facing project documentation.

#### Scenario: Project documentation is added
- **WHEN** contributor-facing or architecture-facing documentation is added outside OpenSpec artifacts
- **THEN** the documentation file uses the `.adoc` format

### Requirement: Documentation references ADRs
The developer guide SHALL explain architecture and tech stack decisions and reference relevant ADRs so contributors can trace decisions to rationale.

#### Scenario: Contributor reads developer documentation
- **WHEN** a contributor reads the developer guide
- **THEN** the documentation links to relevant ADRs for major architectural and technology decisions

### Requirement: Diagram conventions
The project SHALL prefer Mermaid diagrams in AsciiDoc documentation and SHALL allow ASCII diagrams as a fallback when Mermaid is awkward or less readable.

#### Scenario: Architecture flow is documented
- **WHEN** an architecture or flow diagram is added to documentation
- **THEN** it is represented in Mermaid where practical or ASCII when that is clearer

### Requirement: Dependency constraints
The project SHALL reject copyleft dependencies and SHALL require dependencies to use permissive licenses with substantial community backing or recognized ecosystem/foundation support.

#### Scenario: Dependency is proposed
- **WHEN** a runtime or development dependency is proposed
- **THEN** the dependency license and community backing are reviewed and documented before adoption

### Requirement: README as project entrypoint
The project SHALL maintain `README.md` as a concise entrypoint with a development quickstart and links to deeper AsciiDoc documentation.

#### Scenario: New developer opens the repository
- **WHEN** a developer reads `README.md`
- **THEN** they can identify the project purpose, current scope, quickstart commands using `uv`, OpenSpec/opencode workflow, and links to the developer guide, ADRs, and `AGENTS.md`
