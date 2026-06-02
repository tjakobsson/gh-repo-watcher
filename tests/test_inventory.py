from gh_repo_watcher.inventory import InMemoryInventory
from gh_repo_watcher.repositories import normalize_repository


def test_inventory_upserts_by_github_id() -> None:
    inventory = InMemoryInventory()
    first = normalize_repository(_repo(1, "acme/one"))
    second = normalize_repository(_repo(1, "acme/renamed"))

    inventory.upsert(first)
    inventory.upsert(second)

    assert len(inventory) == 1
    assert inventory.list_repositories()[0].full_name == "acme/renamed"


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
        "visibility": "public",
        "default_branch": "main",
        "html_url": f"https://github.com/{full_name}",
        "clone_url": f"https://github.com/{full_name}.git",
        "pushed_at": None,
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-02T00:00:00Z",
    }
