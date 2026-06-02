## 1. Project Governance and Documentation

- [x] 1.1 Add `AGENTS.md` with canonical contributor/agent constraints for OpenSpec, ADRs, AsciiDoc docs, diagrams, dependency policy, and product behavior constraints.
- [x] 1.2 Add `README.md` with project overview, current scope, `uv` quickstart, OpenSpec/opencode workflow, and links to deeper documentation.
- [x] 1.3 Add `docs/developer-guide.adoc` with contributor workflow, architecture, tech stack, ADR index, and GitHub App setup references.
- [x] 1.4 Add developer-guide architecture content with the local app architecture, GitHub App approval boundary, discovery flow, and ADR references.
- [x] 1.5 Add developer-guide tech stack content with Python, `uv`, dependency policy, runtime/development dependency distinction, and ADR references.
- [x] 1.6 Add initial ADRs under `docs/adr/` for governance, AsciiDoc documentation, dependency policy, Python local application, GitHub App Manifest registration, upfront PR permissions, all-repository discovery, and in-memory inventory.

## 2. Python Project Setup

- [x] 2.1 Add Python packaging configuration for `uv` with a package named `gh-repo-watcher`.
- [x] 2.2 Add source package structure under `src/gh_repo_watcher/` with CLI, configuration, GitHub App, repository discovery, and inventory modules.
- [x] 2.3 Add test structure and initial test configuration.
- [x] 2.4 Add `.gitignore` entries for local environment files, generated app credentials, and local runtime artifacts.
- [x] 2.5 Document and justify any runtime or development dependencies introduced by the project setup.

## 3. GitHub App Manifest Registration

- [x] 3.1 Add a versioned GitHub App manifest configuration with `metadata: read`, `contents: write`, `pull_requests: write`, and no default webhook events.
- [x] 3.2 Implement manifest loading and validation for required app metadata, manifest redirect URL, permissions, and events.
- [x] 3.3 Implement a local setup callback server for receiving GitHub App Manifest redirects.
- [x] 3.4 Implement manifest code conversion against `POST /app-manifests/{code}/conversions`.
- [x] 3.5 Store generated app credentials only in ignored local files or environment configuration.
- [x] 3.6 Add setup documentation explaining what is automated and what still requires GitHub UI/admin approval.

## 4. GitHub App Authentication and Installation Discovery

- [x] 4.1 Implement GitHub App JWT generation from local app credentials.
- [x] 4.2 Implement authenticated app installation listing with GitHub's REST API.
- [x] 4.3 Implement target organization installation id resolution.
- [x] 4.4 Implement installation access token generation for the selected installation.
- [x] 4.5 Handle token/API errors with clear messages for missing credentials, missing installation, expired token, and insufficient permissions.

## 5. Repository Discovery and In-Memory Inventory

- [x] 5.1 Implement paginated `GET /installation/repositories` discovery using the installation token.
- [x] 5.2 Normalize repository records into an in-memory inventory model.
- [x] 5.3 Expose a discovery CLI command that lists or prints discovered repositories without modifying repositories.
- [x] 5.4 Ensure discovery does not create branches, commits, pull requests, issues, files, labels, or other repository side effects.
- [x] 5.5 Add tests for pagination, normalization, in-memory inventory behavior, and no-side-effect command behavior using mocked HTTP responses.

## 6. Verification

- [x] 6.1 Run formatting/linting checks configured for the Python project.
- [x] 6.2 Run the automated test suite.
- [x] 6.3 Run OpenSpec validation/status checks for `bootstrap-local-github-app-mvp`.
- [x] 6.4 Manually review documentation links from `README.md`, developer guide, GitHub App setup guide, and ADR files.
