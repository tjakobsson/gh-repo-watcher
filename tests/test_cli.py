import json

import pytest

from gh_repo_watcher import cli
from gh_repo_watcher.github_app import InstallationToken
from gh_repo_watcher.inventory import RepositoryRecord


def test_discover_prints_repositories_without_side_effect_calls(monkeypatch, capsys) -> None:
    calls: list[str] = []

    monkeypatch.setattr(cli, "_app_jwt", lambda config: "jwt")
    monkeypatch.setattr(cli, "_resolve_installation_id", lambda args, config, app_jwt: 123)

    def fake_create_installation_token(api_url: str, app_jwt: str, installation_id: int):
        calls.append("create_installation_token")
        return InstallationToken(token="installation-token")

    def fake_list_repositories(api_url: str, installation_token: str):
        calls.append("list_installation_repositories")
        return [
            RepositoryRecord(
                github_id=1,
                node_id="R_1",
                owner="acme",
                name="one",
                full_name="acme/one",
                private=False,
                archived=False,
                disabled=False,
                visibility="private",
                default_branch="main",
                html_url="https://github.com/acme/one",
                clone_url="https://github.com/acme/one.git",
                pushed_at=None,
                created_at=None,
                updated_at=None,
            )
        ]

    monkeypatch.setattr(cli, "create_installation_token", fake_create_installation_token)
    monkeypatch.setattr(cli, "list_installation_repositories", fake_list_repositories)

    assert cli.main(["discover", "--installation-id", "123"]) == 0

    assert calls == ["create_installation_token", "list_installation_repositories"]
    output = capsys.readouterr().out
    assert calls == ["create_installation_token", "list_installation_repositories"]
    assert "full_name" in output
    assert "acme/one" in output
    assert "private" in output


def test_discover_supports_json_output(monkeypatch, capsys) -> None:
    _stub_discover(monkeypatch)

    assert cli.main(["discover", "--installation-id", "123", "--output", "json"]) == 0

    assert json.loads(capsys.readouterr().out) == [
        {"default_branch": "main", "full_name": "acme/one", "visibility": "private"}
    ]


def test_discover_supports_yaml_output(monkeypatch, capsys) -> None:
    _stub_discover(monkeypatch)

    assert cli.main(["discover", "--installation-id", "123", "--output", "yaml"]) == 0

    output = capsys.readouterr().out
    assert "full_name: acme/one" in output
    assert "visibility: private" in output


def test_invalid_output_format_is_rejected() -> None:
    with pytest.raises(SystemExit):
        cli.main(["discover", "--installation-id", "123", "--output", "xml"])


def test_installations_supports_json_output(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "_app_jwt", lambda config: "jwt")
    monkeypatch.setattr(
        cli,
        "list_installations",
        lambda api_url, app_jwt: [
            {"id": 123, "account": {"login": "acme"}, "repository_selection": "all"}
        ],
    )

    assert cli.main(["installations", "--output", "json"]) == 0

    assert json.loads(capsys.readouterr().out) == [
        {"account": "acme", "installation_id": 123, "repository_selection": "all"}
    ]


def _stub_discover(monkeypatch) -> None:
    monkeypatch.setattr(cli, "_app_jwt", lambda config: "jwt")
    monkeypatch.setattr(cli, "_resolve_installation_id", lambda args, config, app_jwt: 123)
    monkeypatch.setattr(
        cli,
        "create_installation_token",
        lambda api_url, app_jwt, installation_id: InstallationToken(token="installation-token"),
    )
    monkeypatch.setattr(
        cli,
        "list_installation_repositories",
        lambda api_url, installation_token: [
            RepositoryRecord(
                github_id=1,
                node_id="R_1",
                owner="acme",
                name="one",
                full_name="acme/one",
                private=False,
                archived=False,
                disabled=False,
                visibility="private",
                default_branch="main",
                html_url="https://github.com/acme/one",
                clone_url="https://github.com/acme/one.git",
                pushed_at=None,
                created_at=None,
                updated_at=None,
            )
        ],
    )


def test_register_app_command_serves_form_and_writes_credentials(monkeypatch, tmp_path) -> None:
    calls: list[str] = []

    monkeypatch.setattr(
        cli,
        "serve_registration_form_until_callback",
        lambda **kwargs: type("Callback", (), {"code": "abc123"})(),
    )

    def fake_convert_manifest_code(code: str, api_url: str):
        calls.append(f"convert:{code}")
        return {
            "id": 1,
            "slug": "gh-repo-watcher-local",
            "pem": "private-key",
            "webhook_secret": "secret",
            "client_id": "client-id",
            "client_secret": "client-secret",
        }

    monkeypatch.setattr(cli, "convert_manifest_code", fake_convert_manifest_code)

    assert (
        cli.main(
            [
                "register-app",
                "--org",
                "acme",
                "--output-dir",
                str(tmp_path),
                "--timeout",
                "1",
            ]
        )
        == 0
    )

    assert calls == ["convert:abc123"]
    env_file = tmp_path / ".env"
    assert env_file.exists()
    assert "GH_REPO_WATCHER_WEB_URL=https://github.com" in env_file.read_text(encoding="utf-8")


def test_install_url_uses_slug_argument(capsys) -> None:
    assert cli.main(["install-url", "--slug", "gh-repo-watcher-local"]) == 0

    assert (
        "https://github.com/apps/gh-repo-watcher-local/installations/new" in capsys.readouterr().out
    )


def test_install_url_supports_enterprise_url(capsys) -> None:
    assert (
        cli.main(
            [
                "install-url",
                "--slug",
                "gh-repo-watcher-local",
                "--github-url",
                "https://company.ghe.com",
            ]
        )
        == 0
    )

    assert (
        "https://company.ghe.com/apps/gh-repo-watcher-local/installations/new"
        in capsys.readouterr().out
    )
