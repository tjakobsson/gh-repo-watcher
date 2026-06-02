from pathlib import Path

import pytest

from gh_repo_watcher.manifest import GitHubAppManifest


def test_manifest_loads_required_permissions() -> None:
    manifest = GitHubAppManifest.load(Path("config/github-app.manifest.json"))

    assert manifest.raw["default_permissions"] == {
        "metadata": "read",
        "contents": "write",
        "pull_requests": "write",
    }
    assert manifest.raw["public"] is True
    assert manifest.raw["default_events"] == []
    assert "setup_url" not in manifest.raw
    assert "callback_urls" not in manifest.raw


def test_manifest_registration_url_supports_enterprise_url() -> None:
    manifest = GitHubAppManifest.load(Path("config/github-app.manifest.json"))

    assert manifest.registration_url("acme", web_url="https://company.ghe.com") == (
        "https://company.ghe.com/organizations/acme/settings/apps/new"
    )


def test_manifest_rejects_default_events(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        """
        {
          "name": "x",
          "url": "http://localhost:3000",
          "redirect_url": "http://localhost:3000/callback",
          "setup_url": "http://localhost:3000/setup",
          "default_permissions": {
            "metadata": "read",
            "contents": "write",
            "pull_requests": "write"
          },
          "default_events": ["pull_request"]
        }
        """,
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="must not subscribe"):
        GitHubAppManifest.load(manifest_path)
