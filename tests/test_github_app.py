from gh_repo_watcher.github_app import find_org_installation_id


def test_find_org_installation_id() -> None:
    installation_id = find_org_installation_id(
        [
            {"id": 1, "account": {"login": "other"}},
            {"id": 2, "account": {"login": "acme"}},
        ],
        "acme",
    )

    assert installation_id == 2
