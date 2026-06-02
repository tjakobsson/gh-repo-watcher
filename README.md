# gh-repo-watcher

Local-first GitHub App integration for discovering repositories in a GitHub organization and keeping a local asset inventory.

The application runs from a developer machine, registers/configures a GitHub App from a manifest, installs it at the organization level, and discovers all repositories accessible to the installation. It does not create pull requests, dashboard issues, or repository modifications by default.

## What Works Today

The current CLI can:

- Register a GitHub App from `config/github-app.manifest.json`.
- Print the install URL for the registered app.
- List accounts where the app is installed.
- Resolve the installation id for an organization.
- Generate an installation token.
- List repositories accessible to the installation.
- Print each discovered repository with its visibility and default branch.

Example installation listing:

```shell
uv run gh-repo-watcher installations
```

```text
installation_id  account      repository_selection
---------------  -----------  --------------------
12345678         huginum      all
23456789         another-org  all
```

Use JSON or YAML for automation:

```shell
uv run gh-repo-watcher installations --output json
uv run gh-repo-watcher installations --output yaml
```

Example installation id lookup:

```shell
uv run gh-repo-watcher installations --org huginum
```

```text
12345678
```

Example repository discovery:

```shell
uv run gh-repo-watcher discover --org huginum
```

```text
full_name                 visibility  default_branch
------------------------  ----------  --------------
huginum/api-service       private     main
huginum/docs-site         public      main
huginum/internal-tooling  internal    trunk
```

Repository discovery also supports JSON and YAML:

```shell
uv run gh-repo-watcher discover --org huginum --output json
uv run gh-repo-watcher discover --org huginum --output yaml
```

The visibility value is whatever GitHub returns for the repository, commonly `public`, `private`, or `internal` on GitHub Enterprise/organizations that support internal repositories.

## Getting Started

### Prerequisites

- Python 3.12+
- `uv`
- `opencode`
- OpenSpec CLI

### 1. Install Dependencies

```shell
uv sync
```

### 2. Create The GitHub App

Start the local registration helper:

```shell
# GitHub.com
uv run gh-repo-watcher register-app --org YOUR_ORG
```

Open the printed local URL, then click **Create GitHub App**. The local page submits the manifest JSON to GitHub correctly.

For GitHub Enterprise Server, set `GH_HOST` like the GitHub CLI supports:

```shell
# GitHub Enterprise Server
export GH_HOST=company.ghe.com
uv run gh-repo-watcher register-app --org YOUR_ORG
```

With `GH_HOST=company.ghe.com`, the tool uses `https://company.ghe.com` as the web URL and `https://company.ghe.com/api/v3` as the API URL. You can still override those explicitly with `--github-url` and `--api-url`.

After GitHub redirects back to the local callback, the command exchanges the temporary code and writes ignored credentials under `var/`.

If you only want to inspect the manifest payload, use:

```shell
uv run gh-repo-watcher manifest-url --org YOUR_ORG
```

### 3. Install The App In The Organization

Load the generated environment values:

```shell
# Import the generated app credentials into your shell.
set -a
. var/.env
set +a
```

Print the app installation URL:

```shell
# GitHub.com, or GitHub Enterprise Server if GH_HOST/GH_REPO_WATCHER_WEB_URL is set.
uv run gh-repo-watcher install-url
```

For GitHub Enterprise Server without environment variables:

```shell
uv run gh-repo-watcher install-url --github-url https://company.ghe.com
```

Open the printed URL, choose the organization to install into, and choose access to all repositories.

This step requires organization owner or administrator approval. The app requests `metadata: read`, `contents: write`, and `pull_requests: write`, but repository discovery does not modify repositories.

The manifest creates a public GitHub App so the same app registration can be installed into other organizations, subject to each organization's admin approval.

No local server is needed during installation. If an older app registration redirects to `localhost` after installation, remove the setup URL from the GitHub App settings.

### 4. Resolve The Installation Id

Resolve the organization installation id:

```shell
uv run gh-repo-watcher installations --org YOUR_ORG
```

### 5. Discover Repositories

```shell
# GitHub.com, or GitHub Enterprise Server if GH_HOST/GH_REPO_WATCHER_API_URL is set.
uv run gh-repo-watcher discover --org YOUR_ORG
```

For GitHub Enterprise Server, prefer `GH_HOST`:

```shell
# GitHub Enterprise Server
export GH_HOST=company.ghe.com
uv run gh-repo-watcher discover --org YOUR_ORG
```

You can also set explicit URLs:

```shell
export GH_REPO_WATCHER_WEB_URL=https://company.ghe.com
export GH_REPO_WATCHER_API_URL=https://company.ghe.com/api/v3
uv run gh-repo-watcher discover --org YOUR_ORG
```

For more detail, read `docs/github-app-setup.adoc`.

## Development

### Run Tests

```shell
uv run pytest
```

### Run The CLI Help

```shell
uv run gh-repo-watcher --help
```

## OpenSpec And opencode Workflow

List active changes:

```shell
openspec list
```

Work with opencode:

```shell
opencode
```

Substantial changes should start with an OpenSpec proposal. Implementation should follow the active OpenSpec tasks, and architecturally significant decisions should be captured as ADRs.

## Documentation

- Developer guide: `docs/developer-guide.adoc`
- GitHub App setup: `docs/github-app-setup.adoc`
- ADRs: `docs/adr/`
- Contributor and agent rules: `AGENTS.md`

## Current Scope

The current implementation includes:

- GitHub App Manifest based registration support
- Organization-level app installation guidance
- Installation-token based repository discovery
- All accessible repositories discovered by default
- In-memory inventory for the current process

The current implementation excludes:

- Persistent inventory
- Pull request creation
- Dashboard issue creation
- Repository modification during discovery
- Webhook processing beyond setup callbacks

## Dependency Policy

No copyleft dependencies are allowed. Dependencies must be permissively licensed and have substantial community backing. See `docs/developer-guide.adoc` and the ADRs in `docs/adr/`.
