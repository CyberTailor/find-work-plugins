# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2026 Anna <cyber@sysrq.in>
# No warranty

"""
Internal type definitions.
"""

from datetime import datetime

from pydantic.dataclasses import dataclass


@dataclass(frozen=True)
class PullRequest:
    """
    Pull request representation.
    """

    #: Domain name of the software forge.
    domain: str

    #: Index of the pull request.
    number: int

    #: Title of the pull request.
    title: str

    #: The time of the pull request's creation.
    created_at: datetime

    #: The time of the pull request's update.
    updated_at: datetime
