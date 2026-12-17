# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2024-2026 Anna <cyber@sysrq.in>
# No warranty

"""
Software forges subcommand options.
"""

from collections.abc import Sequence

from find_work.core.cli.options import OptionsBase


class ForgesOptions(OptionsBase):
    """
    Options for software forges subcommands.
    """

    #: Repository URL.
    repo: str = ""

    # Sort by date last modified or by ID.
    chronological_sort: bool = False

    @property
    def attr_order(self) -> Sequence[str]:
        return ["repo", "chronological_sort"]
