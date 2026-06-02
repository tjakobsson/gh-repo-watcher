from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_API_URL = "https://api.github.com"
DEFAULT_WEB_URL = "https://github.com"


def _url_from_host(host: str) -> str:
    if host.startswith(("http://", "https://")):
        return host.rstrip("/")
    return f"https://{host.rstrip('/')}"


def _default_web_url() -> str:
    host = os.getenv("GH_HOST")
    if not host:
        return DEFAULT_WEB_URL
    return _url_from_host(host)


def _default_api_url(web_url: str) -> str:
    if web_url == DEFAULT_WEB_URL:
        return DEFAULT_API_URL
    return f"{web_url}/api/v3"


@dataclass(frozen=True)
class LocalConfig:
    app_id: str | None
    private_key_path: Path | None
    installation_id: int | None
    org: str | None
    api_url: str = DEFAULT_API_URL
    web_url: str = DEFAULT_WEB_URL

    @classmethod
    def from_env(cls) -> LocalConfig:
        web_url = os.getenv("GH_REPO_WATCHER_WEB_URL") or _default_web_url()
        web_url = web_url.rstrip("/")
        api_url = os.getenv("GH_REPO_WATCHER_API_URL") or _default_api_url(web_url)
        private_key_path = os.getenv("GH_REPO_WATCHER_PRIVATE_KEY_PATH") or os.getenv(
            "GITHUB_APP_PRIVATE_KEY_PATH"
        )
        installation_id = os.getenv("GH_REPO_WATCHER_INSTALLATION_ID") or os.getenv(
            "GITHUB_INSTALLATION_ID"
        )
        return cls(
            app_id=os.getenv("GH_REPO_WATCHER_APP_ID") or os.getenv("GITHUB_APP_ID"),
            private_key_path=Path(private_key_path) if private_key_path else None,
            installation_id=int(installation_id) if installation_id else None,
            org=os.getenv("GH_REPO_WATCHER_ORG") or os.getenv("GITHUB_ORG"),
            api_url=api_url.rstrip("/"),
            web_url=web_url,
        )

    def require_app_credentials(self) -> tuple[str, str]:
        if not self.app_id:
            raise ValueError("Missing GitHub App id. Set GH_REPO_WATCHER_APP_ID.")
        if not self.private_key_path:
            raise ValueError(
                "Missing GitHub App private key path. Set GH_REPO_WATCHER_PRIVATE_KEY_PATH."
            )
        return self.app_id, self.private_key_path.read_text(encoding="utf-8")


def write_local_credentials(
    output_dir: Path,
    conversion: dict[str, object],
    web_url: str | None = None,
    api_url: str | None = None,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    private_key = str(conversion.get("pem") or "")
    if not private_key:
        raise ValueError("Manifest conversion response did not include a private key.")

    key_path = output_dir / "github-app.private-key.pem"
    key_path.write_text(private_key, encoding="utf-8")
    key_path.chmod(0o600)

    env_path = output_dir / ".env"
    lines = [
        f"GH_REPO_WATCHER_APP_ID={conversion.get('id', '')}",
        f"GH_REPO_WATCHER_APP_SLUG={conversion.get('slug', '')}",
        f"GH_REPO_WATCHER_PRIVATE_KEY_PATH={key_path}",
        f"GH_REPO_WATCHER_WEBHOOK_SECRET={conversion.get('webhook_secret', '')}",
        f"GH_REPO_WATCHER_CLIENT_ID={conversion.get('client_id', '')}",
        f"GH_REPO_WATCHER_CLIENT_SECRET={conversion.get('client_secret', '')}",
    ]
    if web_url:
        lines.append(f"GH_REPO_WATCHER_WEB_URL={web_url.rstrip('/')}")
    if api_url:
        lines.append(f"GH_REPO_WATCHER_API_URL={api_url.rstrip('/')}")
    lines.append("")
    env_path.write_text("\n".join(lines), encoding="utf-8")
    env_path.chmod(0o600)
    return env_path
