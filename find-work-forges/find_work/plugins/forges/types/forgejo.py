# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2026 Anna <cyber@sysrq.in>
# No warranty

"""
Forgejo type definitions.
"""

from datetime import datetime
from typing import TypedDict


class ForgejoPullRequest(TypedDict):
    number: int
    title: str
    created_at: datetime
    updated_at: datetime
