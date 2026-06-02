from __future__ import annotations

import base64
import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

JsonObject = dict[str, Any]
HttpOpen = Callable[[Request], Any]


class GitHubApiError(RuntimeError):
    pass


@dataclass(frozen=True)
class InstallationToken:
    token: str
    expires_at: str | None = None


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def generate_app_jwt(app_id: str, private_key_pem: str, now: int | None = None) -> str:
    issued_at = int(now if now is not None else time.time()) - 60
    expires_at = issued_at + 600
    header = {"alg": "RS256", "typ": "JWT"}
    payload = {"iat": issued_at, "exp": expires_at, "iss": app_id}
    signing_input = ".".join(
        [
            _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8")),
            _b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8")),
        ]
    ).encode("ascii")

    private_key = serialization.load_pem_private_key(private_key_pem.encode("utf-8"), password=None)
    signature = private_key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    return f"{signing_input.decode('ascii')}.{_b64url(signature)}"


def github_request(
    method: str,
    url: str,
    token: str | None = None,
    body: JsonObject | None = None,
    opener: HttpOpen = urlopen,
) -> JsonObject | list[JsonObject]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with opener(request) as response:
            content = response.read()
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise GitHubApiError(f"GitHub API {method} {url} failed: {error.code} {detail}") from error

    if not content:
        return {}
    decoded = json.loads(content.decode("utf-8"))
    if not isinstance(decoded, dict | list):
        raise GitHubApiError("GitHub API returned an unexpected JSON response.")
    return decoded


def convert_manifest_code(code: str, api_url: str, opener: HttpOpen = urlopen) -> JsonObject:
    result = github_request("POST", f"{api_url}/app-manifests/{code}/conversions", opener=opener)
    if not isinstance(result, dict):
        raise GitHubApiError("Manifest conversion returned an unexpected response.")
    return result


def list_installations(api_url: str, app_jwt: str, opener: HttpOpen = urlopen) -> list[JsonObject]:
    result = github_request("GET", f"{api_url}/app/installations", token=app_jwt, opener=opener)
    if not isinstance(result, list):
        raise GitHubApiError("Installation listing returned an unexpected response.")
    return result


def find_org_installation_id(installations: list[JsonObject], org: str) -> int:
    for installation in installations:
        account = installation.get("account")
        if isinstance(account, dict) and account.get("login") == org:
            installation_id = installation.get("id")
            if isinstance(installation_id, int):
                return installation_id
    raise GitHubApiError(f"No GitHub App installation found for organization: {org}")


def create_installation_token(
    api_url: str,
    app_jwt: str,
    installation_id: int,
    opener: HttpOpen = urlopen,
) -> InstallationToken:
    result = github_request(
        "POST",
        f"{api_url}/app/installations/{installation_id}/access_tokens",
        token=app_jwt,
        opener=opener,
    )
    if not isinstance(result, dict) or not isinstance(result.get("token"), str):
        raise GitHubApiError("Installation token response did not include a token.")
    return InstallationToken(token=result["token"], expires_at=result.get("expires_at"))
