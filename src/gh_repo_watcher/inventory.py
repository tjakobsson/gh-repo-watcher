from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RepositoryRecord:
    github_id: int
    node_id: str
    owner: str
    name: str
    full_name: str
    private: bool
    archived: bool
    disabled: bool
    visibility: str | None
    default_branch: str | None
    html_url: str
    clone_url: str | None
    pushed_at: str | None
    created_at: str | None
    updated_at: str | None


class InMemoryInventory:
    def __init__(self) -> None:
        self._repositories: dict[int, RepositoryRecord] = {}

    def upsert(self, repository: RepositoryRecord) -> None:
        self._repositories[repository.github_id] = repository

    def upsert_many(self, repositories: list[RepositoryRecord]) -> None:
        for repository in repositories:
            self.upsert(repository)

    def list_repositories(self) -> list[RepositoryRecord]:
        return sorted(self._repositories.values(), key=lambda repo: repo.full_name)

    def __len__(self) -> int:
        return len(self._repositories)
