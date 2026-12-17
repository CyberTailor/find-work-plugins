# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2026 Anna <cyber@sysrq.in>
# No warranty

"""
Internal functions that don't depend on any CLI functionality.
"""

import itertools
from collections.abc import Sequence

import aiohttp
from pydantic import TypeAdapter
from yarl import URL

from find_work.plugins.forges.types import PullRequest


async def fetch_pulls(
    repo_url: URL, *, session: aiohttp.ClientSession,
    chronological_sort: bool = False
) -> Sequence[PullRequest]:
    """
    Fetch pull requests for a repo hosted on Forgejo or GitHub.
    """

    from find_work.plugins.forges.types.forgejo import ForgejoPullRequest
    forgejo_pulls_adapter = TypeAdapter(list[ForgejoPullRequest])

    headers: dict[str, str]
    endpoint: URL
    if repo_url.host is None:
        raise ValueError(f"Invalid repository URL: {repo_url}")
    if repo_url.host == "github.com":
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
        }
        endpoint = (
            repo_url
            .with_host("api.github.com")
            .with_path("/repos" + repo_url.path + "/pulls")
            .with_query(
                state="open",
                sort="updated" if chronological_sort else "created",
            )
        )
    else:
        # Assume Forgejo
        headers = {"Accept": "application/json"}
        endpoint = (
            repo_url
            .with_path("/api/v1/repos" + repo_url.path + "/pulls")
            .with_query(state="open")
        )
        if chronological_sort:
            endpoint = endpoint.update_query(sort="recentupdate")

    result: list[PullRequest] = []
    for page_num in itertools.count(1):
        endpoint = endpoint.update_query(page=page_num)
        response = await session.get(endpoint, headers=headers)
        for pr in forgejo_pulls_adapter.validate_json(await response.read()):
            result.append(
                PullRequest(domain=repo_url.host, **pr)
            )

        if "next" not in response.links:
            break
    return result
