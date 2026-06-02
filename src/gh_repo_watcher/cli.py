from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from gh_repo_watcher.config import LocalConfig, write_local_credentials
from gh_repo_watcher.github_app import (
    GitHubApiError,
    convert_manifest_code,
    create_installation_token,
    find_org_installation_id,
    generate_app_jwt,
    list_installations,
)
from gh_repo_watcher.inventory import InMemoryInventory
from gh_repo_watcher.manifest import GitHubAppManifest
from gh_repo_watcher.output import format_output
from gh_repo_watcher.repositories import list_installation_repositories
from gh_repo_watcher.setup_server import (
    serve_registration_form_until_callback,
    wait_for_manifest_callback,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gh-repo-watcher")
    subcommands = parser.add_subparsers(dest="command", required=True)

    manifest_url = subcommands.add_parser(
        "manifest-url", help="Print app manifest registration info"
    )
    manifest_url.add_argument("--org", required=True, help="GitHub organization login")
    manifest_url.add_argument(
        "--github-url", help="GitHub web URL, for example https://ghe.example.com"
    )
    manifest_url.add_argument(
        "--manifest", default="config/github-app.manifest.json", help="Path to manifest JSON"
    )
    manifest_url.add_argument("--state", help="Optional manifest flow state value")

    register_app = subcommands.add_parser(
        "register-app", help="Serve a local GitHub App Manifest registration form"
    )
    register_app.add_argument("--org", required=True, help="GitHub organization login")
    register_app.add_argument(
        "--github-url", help="GitHub web URL, for example https://ghe.example.com"
    )
    register_app.add_argument(
        "--api-url", help="GitHub API URL, for example https://ghe.example.com/api/v3"
    )
    register_app.add_argument(
        "--manifest", default="config/github-app.manifest.json", help="Path to manifest JSON"
    )
    register_app.add_argument("--output-dir", default="var", help="Directory for local credentials")
    register_app.add_argument("--host", default="127.0.0.1", help="Local callback host")
    register_app.add_argument("--port", type=int, default=3000, help="Local callback port")
    register_app.add_argument("--state", help="Optional manifest flow state value")
    register_app.add_argument("--timeout", type=int, default=300, help="Wait timeout in seconds")

    wait_manifest = subcommands.add_parser(
        "wait-manifest-callback", help="Wait for a GitHub App Manifest redirect"
    )
    wait_manifest.add_argument("--host", default="127.0.0.1", help="Local callback host")
    wait_manifest.add_argument("--port", type=int, default=3000, help="Local callback port")
    wait_manifest.add_argument(
        "--path", default="/github/app-manifest/callback", help="Callback path"
    )
    wait_manifest.add_argument("--timeout", type=int, default=300, help="Wait timeout in seconds")

    convert = subcommands.add_parser(
        "convert-manifest", help="Convert manifest code to app credentials"
    )
    convert.add_argument("code", help="Temporary GitHub App Manifest code")
    convert.add_argument(
        "--output-dir", default="var", help="Directory for ignored local credentials"
    )

    install_url = subcommands.add_parser("install-url", help="Print the GitHub App install URL")
    install_url.add_argument("--slug", help="GitHub App slug, for example gh-repo-watcher-local")
    install_url.add_argument(
        "--github-url", help="GitHub web URL, for example https://ghe.example.com"
    )

    installations = subcommands.add_parser("installations", help="List app installations")
    installations.add_argument("--org", help="Optional organization login to resolve")
    installations.add_argument(
        "--output",
        choices=("table", "json", "yaml"),
        default="table",
        help="Output format",
    )

    discover = subcommands.add_parser("discover", help="Discover repositories for an installation")
    discover.add_argument("--org", help="Organization login; resolves installation id if needed")
    discover.add_argument("--installation-id", type=int, help="GitHub App installation id")
    discover.add_argument(
        "--output",
        choices=("table", "json", "yaml"),
        default="table",
        help="Output format",
    )

    return parser


def _app_jwt(config: LocalConfig) -> str:
    app_id, private_key = config.require_app_credentials()
    return generate_app_jwt(app_id, private_key)


def _cmd_manifest_url(args: argparse.Namespace) -> int:
    config = LocalConfig.from_env()
    manifest = GitHubAppManifest.load(Path(args.manifest))
    web_url = args.github_url or config.web_url
    print(f"Registration URL: {manifest.registration_url(args.org, args.state, web_url=web_url)}")
    print("Manifest form value:")
    print(manifest.form_value())
    return 0


def _cmd_register_app(args: argparse.Namespace) -> int:
    config = LocalConfig.from_env()
    manifest = GitHubAppManifest.load(Path(args.manifest))
    local_url = f"http://{args.host}:{args.port}/register"
    print(f"Open this local registration page: {local_url}")
    print("After GitHub redirects back, credentials will be written locally.")
    callback = serve_registration_form_until_callback(
        manifest=manifest,
        org=args.org,
        state=args.state,
        host=args.host,
        port=args.port,
        timeout_seconds=args.timeout,
        github_web_url=args.github_url or config.web_url,
    )
    web_url = args.github_url or config.web_url
    api_url = args.api_url or config.api_url
    conversion = convert_manifest_code(callback.code, api_url)
    env_path = write_local_credentials(Path(args.output_dir), conversion, web_url, api_url)
    print(f"Wrote local credentials to {env_path}")
    return 0


def _cmd_convert_manifest(args: argparse.Namespace) -> int:
    config = LocalConfig.from_env()
    conversion = convert_manifest_code(args.code, config.api_url)
    env_path = write_local_credentials(Path(args.output_dir), conversion)
    print(f"Wrote local credentials to {env_path}")
    return 0


def _cmd_wait_manifest_callback(args: argparse.Namespace) -> int:
    callback = wait_for_manifest_callback(
        host=args.host,
        port=args.port,
        path=args.path,
        timeout_seconds=args.timeout,
    )
    print(callback.code)
    return 0


def _cmd_install_url(args: argparse.Namespace) -> int:
    slug = args.slug
    if not slug:
        slug = os.getenv("GH_REPO_WATCHER_APP_SLUG") or os.getenv("GITHUB_APP_SLUG")
    if not slug:
        raise ValueError("Provide --slug or set GH_REPO_WATCHER_APP_SLUG.")
    web_url = args.github_url or LocalConfig.from_env().web_url
    print(f"{web_url}/apps/{slug}/installations/new")
    return 0


def _cmd_installations(args: argparse.Namespace) -> int:
    config = LocalConfig.from_env()
    installations = list_installations(config.api_url, _app_jwt(config))
    if args.org:
        installation_id = find_org_installation_id(installations, args.org)
        print(
            format_output(
                [{"installation_id": installation_id, "account": args.org}],
                args.output,
            )
        )
        return 0
    records = []
    for installation in installations:
        account = installation.get("account", {})
        login = account.get("login") if isinstance(account, dict) else ""
        records.append(
            {
                "installation_id": installation.get("id"),
                "account": login,
                "repository_selection": installation.get("repository_selection"),
            }
        )
    print(format_output(records, args.output))
    return 0


def _resolve_installation_id(args: argparse.Namespace, config: LocalConfig, app_jwt: str) -> int:
    if args.installation_id:
        return args.installation_id
    if config.installation_id:
        return config.installation_id
    org = args.org or config.org
    if not org:
        raise ValueError("Provide --org, --installation-id, or GH_REPO_WATCHER_INSTALLATION_ID.")
    return find_org_installation_id(list_installations(config.api_url, app_jwt), org)


def _cmd_discover(args: argparse.Namespace) -> int:
    config = LocalConfig.from_env()
    app_jwt = _app_jwt(config)
    installation_id = _resolve_installation_id(args, config, app_jwt)
    installation_token = create_installation_token(config.api_url, app_jwt, installation_id)
    repositories = list_installation_repositories(config.api_url, installation_token.token)
    inventory = InMemoryInventory()
    inventory.upsert_many(repositories)
    records = [
        {
            "full_name": repository.full_name,
            "visibility": repository.visibility or "unknown",
            "default_branch": repository.default_branch,
        }
        for repository in inventory.list_repositories()
    ]
    print(format_output(records, args.output))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "manifest-url":
            return _cmd_manifest_url(args)
        if args.command == "register-app":
            return _cmd_register_app(args)
        if args.command == "convert-manifest":
            return _cmd_convert_manifest(args)
        if args.command == "wait-manifest-callback":
            return _cmd_wait_manifest_callback(args)
        if args.command == "install-url":
            return _cmd_install_url(args)
        if args.command == "installations":
            return _cmd_installations(args)
        if args.command == "discover":
            return _cmd_discover(args)
    except (GitHubApiError, OSError, TimeoutError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
