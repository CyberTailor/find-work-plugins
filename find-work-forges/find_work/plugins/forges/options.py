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

    #: Repository URLs.
    repos: tuple[str, ...] = ()

    @property
    def attr_order(self) -> Sequence[str]:
        return ["repos"]
