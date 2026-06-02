from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, urlencode

REQUIRED_PERMISSIONS = {
    "metadata": "read",
    "contents": "write",
    "pull_requests": "write",
}


@dataclass(frozen=True)
class GitHubAppManifest:
    raw: dict[str, object]

    @classmethod
    def load(cls, path: Path) -> GitHubAppManifest:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("GitHub App manifest must be a JSON object.")
        manifest = cls(data)
        manifest.validate()
        return manifest

    def validate(self) -> None:
        for field in ("name", "url", "redirect_url", "default_permissions"):
            if field not in self.raw:
                raise ValueError(f"GitHub App manifest is missing required field: {field}")

        permissions = self.raw.get("default_permissions")
        if not isinstance(permissions, dict):
            raise ValueError("GitHub App manifest default_permissions must be an object.")
        for permission, access in REQUIRED_PERMISSIONS.items():
            if permissions.get(permission) != access:
                raise ValueError(f"GitHub App manifest must request {permission}: {access}.")

        events = self.raw.get("default_events", [])
        if events != []:
            raise ValueError("GitHub App manifest must not subscribe to default events.")

    def registration_url(
        self,
        org: str,
        state: str | None = None,
        web_url: str = "https://github.com",
    ) -> str:
        query = f"?{urlencode({'state': state})}" if state else ""
        return f"{web_url.rstrip('/')}/organizations/{quote(org)}/settings/apps/new{query}"

    def form_value(self) -> str:
        return json.dumps(self.raw, separators=(",", ":"))
