# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2025-2026 Anna <cyber@sysrq.in>
# No warranty

"""
Results reporter for pull requests and other forges-related results.
"""

from pydantic import validate_call

from find_work.reporters.console import TabulateConsoleReporter

from find_work.plugins.forges.types import PullRequest

try:
    from tabulate import tabulate
except ModuleNotFoundError:
    pass


class ConsolePullRequestReporter(TabulateConsoleReporter[PullRequest]):
    result_type = PullRequest

    def __exit__(self, *args: object) -> None:
        print(tabulate(self._items, tablefmt="plain"))  # type: ignore

    @validate_call
    def add_result(self, item: PullRequest) -> None:
        self._items.append(item)
