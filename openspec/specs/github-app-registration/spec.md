# GitHub App Registration Specification

## Purpose
TBD - describe the GitHub App registration capability.

## Requirements

### Requirement: GitHub App definition as code
The project SHALL represent the GitHub App registration configuration as a versioned manifest in the repository.

#### Scenario: Contributor reviews app configuration
- **WHEN** a contributor reviews the GitHub App setup
- **THEN** the manifest shows the app metadata, manifest redirect URL, requested permissions, and subscribed events intended for the application

### Requirement: Public app registration
The GitHub App manifest SHALL create a public GitHub App so one app registration can be installed into multiple organizations.

#### Scenario: Contributor reviews app visibility
- **WHEN** a contributor reviews the GitHub App manifest
- **THEN** the manifest sets `public` to `true`

### Requirement: Manifest registration flow
The local setup flow SHALL support registering a GitHub App through GitHub's App Manifest flow.

#### Scenario: Developer registers the app locally
- **WHEN** a developer starts app registration for an organization
- **THEN** the tool provides the manifest registration flow and handles the redirect containing the temporary manifest code

### Requirement: Configurable GitHub host
The local setup flow SHALL support GitHub.com and GitHub Enterprise Server web and API base URLs.

#### Scenario: Developer registers app on GitHub Enterprise Server
- **WHEN** a developer provides a GitHub Enterprise Server web URL and API URL
- **THEN** the tool uses those URLs for manifest registration, manifest conversion, and installation links

### Requirement: Manifest code conversion
The local setup flow SHALL exchange the temporary manifest code for GitHub App credentials using GitHub's manifest conversion endpoint.

#### Scenario: GitHub redirects with manifest code
- **WHEN** GitHub redirects to the local callback with a valid `code`
- **THEN** the tool calls `POST /app-manifests/{code}/conversions` and captures the returned app id, slug, private key, client secret, and webhook secret

### Requirement: Local secret storage boundary
The project SHALL keep generated GitHub App credentials out of version control.

#### Scenario: App credentials are received
- **WHEN** the manifest conversion returns private credentials
- **THEN** the credentials are stored only in local ignored files or environment configuration and are not committed to the repository

### Requirement: Explicit admin approval boundary
The setup documentation SHALL explain which GitHub App steps require organization owner or administrator approval.

#### Scenario: Organization installation is required
- **WHEN** a developer follows the setup guide
- **THEN** the guide identifies app installation, all-repositories selection, and permission approval as GitHub UI/admin approval steps

### Requirement: Upfront pull request permissions
The GitHub App manifest SHALL request `metadata: read`, `contents: write`, and `pull_requests: write` upfront.

#### Scenario: Manifest permissions are inspected
- **WHEN** a contributor reviews the app manifest
- **THEN** the requested permissions include repository metadata read access and the future pull request creation permissions

### Requirement: No webhook event subscriptions by default
The GitHub App manifest SHALL not subscribe to repository webhook events by default.

#### Scenario: Manifest events are inspected
- **WHEN** a contributor reviews the app manifest
- **THEN** the default events list is empty

### Requirement: No post-install setup callback
The GitHub App manifest SHALL NOT configure a post-install setup URL.

#### Scenario: App is installed in an organization
- **WHEN** an organization administrator installs the app
- **THEN** GitHub does not redirect to a local setup callback after installation
