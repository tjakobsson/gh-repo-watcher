## Why

`gh-repo-watcher` needs a practical foundation for a local GitHub App integration that can discover repositories in a GitHub organization while keeping the project easy to understand and govern as it grows.

The first change should establish both the runnable local discovery path and the project conventions for OpenSpec, ADRs, AsciiDoc documentation, dependency constraints, and developer guidance.

## What Changes

- Add project operating constraints in `AGENTS.md`, including OpenSpec usage, ADR requirements, AsciiDoc documentation, diagram preferences, and dependency policy.
- Add README quickstart content focused on development setup with `uv`, OpenSpec, and opencode, linking to deeper documentation.
- Add an AsciiDoc developer guide that explains architecture and tech stack decisions and references ADRs.
- Add initial ADRs for project governance, documentation format, dependency policy, Python local application, GitHub App Manifest registration, upfront PR permissions, all-repository discovery, and in-memory inventory.
- Add a Python application structure for GitHub App registration/discovery that runs locally from a developer machine.
- Use a GitHub App Manifest to represent the app definition in code and request organization-level installation for all repositories.
- Request pull request related permissions upfront while ensuring the application does not create pull requests, dashboard issues, or repository modifications by default.
- Store discovered repositories in an in-memory inventory for the initial implementation.

## Capabilities

### New Capabilities

- `project-governance`: Defines required project workflow, contributor/agent constraints, ADR usage, AsciiDoc documentation, diagram conventions, and dependency policy.
- `github-app-registration`: Defines how the project represents and registers the GitHub App from code using a manifest and local callback flow.
- `repository-discovery`: Defines how the local application authenticates as a GitHub App installation, discovers all accessible organization repositories, and stores them in an in-memory inventory without repository side effects.

### Modified Capabilities

- None.

## Impact

- Adds project-level documentation and governance files: `AGENTS.md`, `README.md`, `docs/**/*.adoc`, and `docs/adr/*.adoc`.
- Adds OpenSpec-backed implementation scope for a Python local application.
- Adds Python packaging and development setup using `uv`.
- Introduces a dependency review expectation for any runtime or development dependency, with no copyleft dependencies allowed.
- Uses GitHub App REST APIs for manifest conversion, installation token generation, installation listing, and repository listing.
- Requires organization admin approval for GitHub App installation and upfront permission approval.
