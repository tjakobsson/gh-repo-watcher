# Repository Discovery Specification

## Purpose
TBD - describe the repository discovery capability.

## Requirements

### Requirement: GitHub App JWT authentication
The local application SHALL authenticate as the registered GitHub App by generating a signed GitHub App JWT from local app credentials.

#### Scenario: Installation operations require app authentication
- **WHEN** the tool needs to list installations or create an installation token
- **THEN** it authenticates to GitHub with a valid app JWT

### Requirement: Installation id discovery
The local application SHALL discover the organization installation id from GitHub App installations.

#### Scenario: Target organization has installed the app
- **WHEN** the developer requests discovery for an organization where the app is installed
- **THEN** the tool identifies the matching installation id for that organization

### Requirement: Installation access token generation
The local application SHALL generate an installation access token for the selected GitHub App installation.

#### Scenario: Repository listing begins
- **WHEN** the tool has a target installation id
- **THEN** it calls GitHub's installation access token endpoint and uses the returned token for installation-scoped API requests

### Requirement: All accessible repository discovery
The local application SHALL discover all repositories accessible to the GitHub App installation by default.

#### Scenario: App is installed on all organization repositories
- **WHEN** repository discovery runs
- **THEN** the tool lists every repository returned by `GET /installation/repositories` across all pages

### Requirement: In-memory repository inventory
The local application SHALL store discovered repository records in an in-memory inventory for the current process.

#### Scenario: Repositories are discovered
- **WHEN** GitHub returns repository data
- **THEN** the tool normalizes and stores repository identity, ownership, visibility, archival state, default branch, URLs, and timestamps in memory

### Requirement: Discovery has no repository side effects
The local application SHALL NOT create pull requests, create dashboard issues, write files, create branches, or otherwise modify repositories during discovery.

#### Scenario: Discovery command completes
- **WHEN** the repository discovery command runs successfully
- **THEN** the only GitHub repository operation performed is reading installation-accessible repository metadata

### Requirement: Per-repository noisy features are future opt-in
The project SHALL reserve pull request creation, dashboard issues, and other noisy per-repository behavior for future opt-in configuration.

#### Scenario: Repository lacks watcher configuration
- **WHEN** future noisy features are introduced and a repository has no opt-in configuration
- **THEN** the tool does not create dashboard issues, pull requests, or repository modifications for that repository
