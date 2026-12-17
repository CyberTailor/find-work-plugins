# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2024-2026 Anna <cyber@sysrq.in>
# No warranty

"""
Personal advice utility for Gentoo package maintainers: Software forges plugin
"""

import click
from click_aliases import ClickAliasedGroup

from find_work.core.cli.options import MainOptions
from find_work.core.cli.plugins import cli_hook_impl

import find_work.plugins.forges.cli as plugin_cli
from find_work.plugins.forges.options import ForgesOptions


@cli_hook_impl
def attach_base_command(group: ClickAliasedGroup) -> None:
    group.add_command(plugin_cli.forges, aliases=["forge"])


@cli_hook_impl
def setup_base_command(options: MainOptions) -> None:
    if "forges" not in options.children:
        options.children["forges"] = ForgesOptions()


@cli_hook_impl
def get_command_by_name(command: str) -> click.Command | None:
    plug_name, cmd_name = command.split(":")[:2]
    if plug_name == "forges":
        match cmd_name:
            case "pull-request":
                return plugin_cli.pull_request
    return None
