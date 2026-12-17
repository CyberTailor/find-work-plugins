# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2024-2026 Anna <cyber@sysrq.in>
# No warranty

"""
Implementation of CLI commands for the software forges plugin.
"""

import asyncio
from collections.abc import Sequence

import click
from click_aliases import ClickAliasedGroup
from pydantic import TypeAdapter

from find_work.core.cache import (
    read_raw_json_cache,
    write_raw_json_cache,
)
from find_work.core.cli.messages import Status, Result
from find_work.core.cli.options import MainOptions
from find_work.core.cli.widgets import ProgressDots

from find_work.plugins.forges.options import ForgesOptions
from find_work.plugins.forges.types import PullRequest


async def _pull_request(options: MainOptions) -> None:
    from find_work.plugins.forges.internal import fetch_pulls

    dots = ProgressDots(options.verbose)
    with dots(Status.CACHE_READ):
        raw_data = read_raw_json_cache(options.breadcrumbs)
    if raw_data:
        with dots(Status.CACHE_LOAD):
            data = TypeAdapter(Sequence[PullRequest]).validate_json(raw_data)
            options.vecho(f" {len(data)} ok", nl=False, err=True)
    else:
        with dots("Fetching pull requests"):
            data = await fetch_pulls(options)
        if len(data) == 0:
            return options.exit(Result.EMPTY_RESPONSE)
        with dots(Status.CACHE_WRITE):
            adapter: TypeAdapter[Sequence[PullRequest]] = (
                TypeAdapter(Sequence[PullRequest])
            )
            raw_json = adapter.dump_json(data, exclude_none=True)
            write_raw_json_cache(raw_json, options.breadcrumbs)

    no_work = True
    with options.get_reporter_for(PullRequest) as reporter:
        for result in data:
            reporter.add_result(result)
            no_work = False

    if no_work:
        return options.exit(Result.NO_WORK)
    return None


@click.group(cls=ClickAliasedGroup,
             epilog="See `man find-work-forges` for the full help.")
@click.option("-r", "--repo", metavar="URL", required=True,
              help="Repository URL.")
@click.option("-t", "--time", is_flag=True,
              help="Sort PRs by time last modified.")
@click.pass_obj
def forges(options: MainOptions, repo: str = "", time: bool = False, *,
           indirect_call: bool = False) -> None:
    """
    Use software forges, such as Forgejo and GitHub, to find work.
    """

    options.breadcrumbs.feed("forges")

    plugin_options = ForgesOptions.model_validate(
        options.children["forges"]
    )

    if not indirect_call:
        plugin_options.chronological_sort = time
        plugin_options.repo = repo

    for key in plugin_options.attr_order:
        options.breadcrumbs.feed_option(key, getattr(plugin_options, key))


@forges.command("pull-request", aliases=["pulls", "pr"])
@click.pass_context
def pull_request(ctx: click.Context, *, init_parent: bool = False) -> None:
    """
    List open pull requests.
    """

    options: MainOptions = ctx.obj
    if init_parent:
        ctx.invoke(pull_request, indirect_call=True)

    options.breadcrumbs.feed("pull-request")

    asyncio.run(_pull_request(options))
