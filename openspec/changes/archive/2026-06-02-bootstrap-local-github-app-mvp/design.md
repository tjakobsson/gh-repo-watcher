## Context

`gh-repo-watcher` is starting from a mostly empty repository with OpenSpec configuration. The application must run locally from a developer machine and discover repositories from a GitHub organization through a GitHub App installed at the organization level.

The project has explicit governance constraints: use OpenSpec for changes, document architecturally significant decisions with ADRs, write project documentation in AsciiDoc, prefer Mermaid diagrams with ASCII fallbacks, avoid copyleft dependencies, and only accept dependencies with permissive licensing and substantial community backing. The implementation language is Python, development should use `uv`, and the initial inventory is in-memory.

GitHub App installation and permission approval cannot be fully automated. The design should automate the manifest registration, credential capture, installation lookup, installation-token generation, and repository discovery path around the unavoidable GitHub admin approval boundary.

## Goals / Non-Goals

**Goals:**

- Establish `AGENTS.md` as the canonical contributor/agent operating constraint file.
- Add a README with a concise project overview and developer quickstart using `uv`, OpenSpec, and opencode.
- Add an AsciiDoc developer guide for architecture, tech stack, contributor workflow, and ADR links.
- Add ADRs for the initial architectural and governance decisions.
- Create a Python local application structure for GitHub App manifest registration and repository discovery.
- Represent the GitHub App definition in code with upfront permissions for future pull request creation.
- Discover all repositories accessible to the app installation by default.
- Store discovered repositories in an in-memory inventory for the initial implementation.
- Ensure the application performs no repository modifications by default.

**Non-Goals:**

- No dashboard issue creation in the initial implementation.
- No pull request creation in the initial implementation.
- No persistent inventory in the initial implementation.
- No webhook processing beyond any setup callback needed for manifest registration.
- No attempt to bypass GitHub organization admin approval for app installation or permission grants.
- No repository config file parsing in the initial implementation, though YAML support is expected later.

## Decisions

### Use Python with `uv`

The project will use Python for the local application and `uv` for dependency and environment management. Python keeps the local tool approachable and provides standard-library support for CLI parsing, local HTTP callback handling, JSON, and HTTP requests.

Alternatives considered:

- Go with zero dependencies: stronger dependency posture, but the user selected Python.
- Node.js/Probot: strong GitHub App precedent, but adds framework and package ecosystem surface area earlier than needed.

### Keep the Runtime Dependency Surface Minimal

The application should prefer Python standard-library modules. JWT signing for GitHub App authentication requires a carefully reviewed non-copyleft dependency such as `cryptography`. Any dependency addition must be documented and justified.

Alternatives considered:

- GitHub SDK: convenient, but unnecessary for the small REST surface and adds dependency weight.
- Web framework: unnecessary because the local callback server can use standard-library HTTP support.

### Use GitHub App Manifest Registration

The app definition will be represented as a versioned manifest. A local setup command will start a callback server, direct the user through GitHub's manifest registration flow, exchange the temporary manifest code for app credentials, and store local secrets outside version control.

Alternatives considered:

- Manual GitHub App setup: more clickops and less reproducible across organizations.
- Terraform/provider automation: not suitable for the GitHub App creation and installation approval boundary in the initial implementation.

### Request Future Pull Request Permissions Upfront

The manifest will request `metadata: read`, `contents: write`, and `pull_requests: write` upfront. This avoids a later organization approval cycle when pull request creation is added. The application must clearly document that it does not create pull requests or modify repositories by default.

Alternatives considered:

- Least-privilege discovery-only manifest with `metadata: read`: safer initial approval, but requires later admin re-approval for planned PR functionality.

### Use All-Repositories Installation as Discovery Scope

Repository discovery will use the repositories accessible to the GitHub App installation. The expected organization installation choice is all repositories. Per-repository noisy behavior will be opt-in later through repo configuration.

Alternatives considered:

- Selected-repository installation: supported by GitHub but does not match the default asset inventory goal.
- Organization repository listing via user token: conflicts with the GitHub App integration goal and changes the security model.

### Use In-Memory Inventory for the Initial Implementation

The first inventory implementation will hold normalized repository records in memory for the current process. This keeps the initial implementation focused on GitHub App setup and discovery flow. Persistence can be added later behind an ADR.

Alternatives considered:

- SQLite: useful soon, but unnecessary for proving the local discovery flow and adds immediate schema/migration concerns.
- JSON file: more durable than memory, but persistence is intentionally out of current scope.

### Use AsciiDoc for Human-Facing Documentation

Project documentation will use `.adoc`. OpenSpec artifacts remain in the schema-required Markdown format. Mermaid is preferred for diagrams where practical, with ASCII diagrams used when Mermaid is awkward or less readable.

Alternatives considered:

- Markdown docs: simpler default, but the project constraint is AsciiDoc.

## Risks / Trade-offs

- Broader upfront GitHub permissions may make initial org approval harder → Mitigate with clear README/docs/ADR language that the application performs discovery only and has no default repository side effects.
- Python JWT signing may require a runtime dependency → Mitigate with dependency ADR/review and preference for recognized, permissively licensed libraries.
- In-memory inventory loses data after process exit → Mitigate by documenting this as current scope and deferring persistence to a later change.
- Manifest registration still requires browser/UI interaction → Mitigate by automating callback handling and documenting the GitHub admin approval boundary.
- YAML repo config is expected later and will likely require a dependency → Mitigate by deferring YAML dependency selection to a future ADR.

## Migration Plan

This is an initial bootstrap change with no existing application behavior to migrate.

Implementation can proceed in layers:

1. Add governance, README, docs, and ADR files.
2. Add Python project skeleton and development tooling.
3. Add GitHub App manifest configuration.
4. Add local setup/authentication/discovery modules.
5. Add tests for manifest loading, inventory normalization, and GitHub API pagination behavior using mocked HTTP responses.

Rollback is removal of the newly added files before release; no persisted data migration is required.

## Open Questions

- Which exact JWT signing approach/dependency will be accepted after dependency review?
- Should development-only dependencies follow the same ADR threshold as runtime dependencies, or a lighter documented review?
- Should `issues: write` be requested upfront later, or only when dashboard issues are actively proposed?
