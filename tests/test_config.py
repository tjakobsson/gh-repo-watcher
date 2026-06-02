from gh_repo_watcher.config import LocalConfig


def test_config_uses_gh_host_for_enterprise_defaults(monkeypatch) -> None:
    monkeypatch.setenv("GH_HOST", "company.ghe.com")

    config = LocalConfig.from_env()

    assert config.web_url == "https://company.ghe.com"
    assert config.api_url == "https://company.ghe.com/api/v3"


def test_explicit_urls_override_gh_host(monkeypatch) -> None:
    monkeypatch.setenv("GH_HOST", "company.ghe.com")
    monkeypatch.setenv("GH_REPO_WATCHER_WEB_URL", "https://github.example.test")
    monkeypatch.setenv("GH_REPO_WATCHER_API_URL", "https://github.example.test/api/v3")

    config = LocalConfig.from_env()

    assert config.web_url == "https://github.example.test"
    assert config.api_url == "https://github.example.test/api/v3"
