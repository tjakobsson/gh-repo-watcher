# CLI Output Formats Specification

## Purpose

Define supported output formats for structured CLI commands.

## Requirements

### Requirement: Structured output option
Structured CLI commands SHALL support an `--output` option with `table`, `json`, and `yaml` values.

#### Scenario: User selects JSON output
- **WHEN** a user runs a structured command with `--output json`
- **THEN** the command prints valid JSON using stable field names

#### Scenario: User selects YAML output
- **WHEN** a user runs a structured command with `--output yaml`
- **THEN** the command prints valid YAML using stable field names

#### Scenario: User omits output format
- **WHEN** a user runs a structured command without `--output`
- **THEN** the command prints a human-readable table

### Requirement: Installation output formats
The `installations` command SHALL support table, JSON, and YAML output for installation records.

#### Scenario: User lists installations
- **WHEN** a user runs `gh-repo-watcher installations --output json`
- **THEN** the output contains installation id, account login, and repository selection fields

### Requirement: Repository discovery output formats
The `discover` command SHALL support table, JSON, and YAML output for discovered repositories.

#### Scenario: User discovers repositories
- **WHEN** a user runs `gh-repo-watcher discover --org ORG --output yaml`
- **THEN** the output contains repository full name, visibility, and default branch fields

### Requirement: Unsupported output format rejection
The CLI SHALL reject unsupported output format values before command execution.

#### Scenario: User selects unsupported format
- **WHEN** a user runs a structured command with `--output xml`
- **THEN** argument parsing fails with a clear invalid choice message
