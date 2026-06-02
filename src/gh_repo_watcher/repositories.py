from __future__ import annotations

from collections.abc import Callable
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from gh_repo_watcher.github_app import GitHubApiError, github_request
from gh_repo_watcher.inventory import RepositoryRecord

JsonObject = dict[str, Any]
HttpOpen = Callable[[Request], Any]


def normalize_repository(repository: JsonObject) -> RepositoryRecord:
    owner = repository.get("owner")
    if not isinstance(owner, dict):
        raise GitHubApiError("Repository response is missing owner information.")
    github_id = repository.get("id")
    if not isinstance(github_id, int):
        raise GitHubApiError("Repository response is missing numeric id.")

    visibility = repository.get("visibility")
    default_branch = repository.get("default_branch")
    clone_url = repository.get("clone_url")
    pushed_at = repository.get("pushed_at")
    created_at = repository.get("created_at")
    updated_at = repository.get("updated_at")

    return RepositoryRecord(
        github_id=github_id,
        node_id=str(repository.get("node_id") or ""),
        owner=str(owner.get("login") or ""),
        name=str(repository.get("name") or ""),
        full_name=str(repository.get("full_name") or ""),
        private=bool(repository.get("private")),
        archived=bool(repository.get("archived")),
        disabled=bool(repository.get("disabled")),
        visibility=visibility if isinstance(visibility, str) else None,
        default_branch=default_branch if isinstance(default_branch, str) else None,
        html_url=str(repository.get("html_url") or ""),
        clone_url=clone_url if isinstance(clone_url, str) else None,
        pushed_at=pushed_at if isinstance(pushed_at, str) else None,
        created_at=created_at if isinstance(created_at, str) else None,
        updated_at=updated_at if isinstance(updated_at, str) else None,
    )


def list_installation_repositories(
    api_url: str,
    installation_token: str,
    per_page: int = 100,
    opener: HttpOpen = urlopen,
) -> list[RepositoryRecord]:
    page = 1
    repositories: list[RepositoryRecord] = []
    while True:
        query = urlencode({"per_page": per_page, "page": page})
        result = github_request(
            "GET",
            f"{api_url}/installation/repositories?{query}",
            token=installation_token,
            opener=opener,
        )
        if not isinstance(result, dict):
            raise GitHubApiError("Repository listing returned an unexpected response.")
        raw_repositories = result.get("repositories", [])
        if not isinstance(raw_repositories, list):
            raise GitHubApiError("Repository listing response has invalid repositories field.")
        repositories.extend(normalize_repository(repo) for repo in raw_repositories)
        if len(raw_repositories) < per_page:
            break
        page += 1
    return repositories
