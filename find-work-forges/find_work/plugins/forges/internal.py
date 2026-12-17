# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2026 Anna <cyber@sysrq.in>
# No warranty

"""
Internal functions.
"""

import itertools
from collections.abc import Sequence

from pydantic import TypeAdapter
from yarl import URL

from find_work.core.cli.options import MainOptions
from find_work.core.utils import aiohttp_session
from find_work.plugins.forges.options import ForgesOptions
from find_work.plugins.forges.types import PullRequest

pulls_adapter = TypeAdapter(Sequence[PullRequest])


async def fetch_pulls(options: MainOptions) -> Sequence[PullRequest]:
    """
    Fetch pull requests for a repo hosted on Forgejo or GitHub.
    """

    plugin_options: ForgesOptions = ForgesOptions.model_validate(
        options.children["forges"]
    )
    repo_url: URL = URL(plugin_options.repo)

    headers: dict[str, str]
    endpoint: URL
    if repo_url.host is None:
        raise ValueError(f"Invalid repository URL: {plugin_options.repo}")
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
                sort=(
                    "updated" if plugin_options.chronological_sort
                    else "created"
                ),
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
        if plugin_options.chronological_sort:
            endpoint = endpoint.update_query(sort="recentupdate")

    total: int = 0
    result: list[PullRequest] = []
    async with aiohttp_session() as session:
        for page_num in itertools.count(1):
            endpoint = endpoint.update_query(page=page_num)
            async with session.get(endpoint, headers=headers) as response:
                batch = pulls_adapter.validate_json(await response.read())
                result.extend(batch)
                total += len(batch)
                options.vecho(f" {total}", nl=False, err=True)
                if "next" not in response.links:
                    break

    options.vecho(" ok", nl=False, err=True)
    return result
