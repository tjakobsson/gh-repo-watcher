from __future__ import annotations

import json
from urllib.request import Request

from gh_repo_watcher.repositories import list_installation_repositories


class FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


def test_repository_listing_paginates_until_short_page() -> None:
    requests: list[Request] = []
    pages = [
        {"total_count": 2, "repositories": [_repo(1, "acme/one")]},
        {"total_count": 2, "repositories": [_repo(2, "acme/two")]},
        {"total_count": 2, "repositories": []},
    ]

    def opener(request: Request) -> FakeResponse:
        requests.append(request)
        return FakeResponse(pages[len(requests) - 1])

    repositories = list_installation_repositories(
        "https://api.github.test", "token", per_page=1, opener=opener
    )

    assert [repo.full_name for repo in repositories] == ["acme/one", "acme/two"]
    assert len(requests) == 3
    assert all(request.get_method() == "GET" for request in requests)


def _repo(repo_id: int, full_name: str) -> dict[str, object]:
    owner, name = full_name.split("/", 1)
    return {
        "id": repo_id,
        "node_id": f"R_{repo_id}",
        "owner": {"login": owner},
        "name": name,
        "full_name": full_name,
        "private": False,
        "archived": False,
        "disabled": False,
        "visibility": "private",
        "default_branch": "main",
        "html_url": f"https://github.com/{full_name}",
        "clone_url": f"https://github.com/{full_name}.git",
        "pushed_at": None,
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-02T00:00:00Z",
    }
