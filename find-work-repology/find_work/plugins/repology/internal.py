# SPDX-License-Identifier: WTFPL
# SPDX-FileCopyrightText: 2024-2026 Anna <cyber@sysrq.in>
# No warranty

"""
Internal functions.
"""

from collections.abc import Collection, Mapping, Sequence, Set

import gentoopm
import repology_client
import repology_client.exceptions
from gentoopm.basepm.atom import PMAtom
from pydantic import validate_call
from repology_client.constants import MAX_PROBLEMS
from repology_client.types import Package, Problem, ProjectsRange
from sortedcontainers import SortedDict, SortedList, SortedSet

from find_work.core.cli.options import MainOptions
from find_work.core.types.results import VersionBump
from find_work.core.utils import aiohttp_session

from find_work.plugins.repology.options import RepologyOptions

PackageSet = Set[Package]
ProjectsMapping = Mapping[str, PackageSet]


@validate_call
async def fetch_problems(options: MainOptions) -> Sequence[Problem]:
    plugin_options = RepologyOptions.model_validate(
        options.children["repology"]
    )

    filters: dict[str, str] = {}
    if options.maintainer:
        filters["maintainer"] = options.maintainer

    # Remember pages that have been already fetched
    visited: set[str] = set()

    result: list[Problem] = []
    start: str = ""
    async with aiohttp_session() as session:
        while True:
            batch, start = await repology_client.get_problems_batch(
                repo=plugin_options.repo, start=start,
                session=session, **filters
            )

            # Remove duplicates to work around buggy pagination.
            previous_page = result[-MAX_PROBLEMS:]
            for problem in batch:
                if problem not in previous_page:
                    result.append(problem)

            options.vecho(f" {len(result)}", nl=False, err=True)
            if not start:
                # An empty string means there are no more results
                break
            if start in visited:
                # Beware of infinite loops!
                start = (start[:-1] + chr(ord(start[-1]) + 1))
            visited.add(start)

    options.vecho(" ok", nl=False, err=True)
    return result


@validate_call
async def fetch_outdated(options: MainOptions) -> ProjectsMapping:
    plugin_options = RepologyOptions.model_validate(
        options.children["repology"]
    )

    filters: dict[str, str] = {}
    if options.maintainer:
        filters["maintainer"] = options.maintainer
    if options.category:
        filters["category"] = options.category

    result: dict[str, PackageSet] = {}
    proj_range = ProjectsRange()
    async with aiohttp_session() as session:
        while True:
            batch, proj_range = await repology_client.get_projects_batch(
                proj_range=proj_range, inrepo=plugin_options.repo,
                outdated="on", session=session, **filters
            )
            result.update(batch)
            options.vecho(f" {len(result)}", nl=False, err=True)
            if not proj_range:
                # An empty ProjectsRange means there are no more results
                break

    options.vecho(" ok", nl=False, err=True)
    return result


def collect_version_bumps(data: Collection[PackageSet],
                          options: MainOptions) -> SortedSet[VersionBump]:
    plugin_options = RepologyOptions.model_validate(
        options.children["repology"]
    )
    pm = gentoopm.get_package_manager()

    result: SortedSet[VersionBump] = SortedSet()
    for packages in data:
        latest_pkgs: dict[str, PMAtom] = {}  # latest in repo, not across repos!
        new_version: str | None = None

        for pkg in packages:
            if pkg.status == "outdated" and pkg.repo == plugin_options.repo:
                # "pkg.version" can contain spaces, better avoid it!
                origversion = pkg.origversion or pkg.version
                atom = pm.Atom(f"={pkg.visiblename}-{origversion}")

                latest = latest_pkgs.get(pkg.visiblename)
                if latest is None or atom.version > latest.version:
                    latest_pkgs[pkg.visiblename] = atom
            elif pkg.status == "newest":
                new_version = pkg.version

        for latest in latest_pkgs.values():
            if not (options.only_installed and latest.key not in pm.installed):
                result.add(VersionBump(str(latest.key), str(latest.version),
                                       new_version or "(unknown)"))
    return result


def collect_problems(data: Sequence[Problem],
                     options: MainOptions) -> SortedDict[PMAtom, SortedList[Problem]]:

    pm = gentoopm.get_package_manager()

    result: SortedDict[PMAtom, SortedList[Problem]] = SortedDict(
        lambda a: (a.key, a.version)
    )
    for problem in data:
        if problem.srcname is not None:
            atom = pm.Atom(f"={problem.srcname}-{problem.rawversion}")
            if not (
                options.category and atom.key.category != options.category
                or options.only_installed and atom.key not in pm.installed
            ):
                result.setdefault(
                    atom, SortedList(key=lambda p: p.type)
                ).add(problem)

    return result
