"""Main task, part 2 of your submission: properties of a resolution.

TODO(students): implement is_valid_solution().

It must return True exactly when `solution` is valid for `problem` according
to the specification in pbt/resolver.py. Grading calls it with outputs of
incorrect resolvers and of several correct ones, including correct resolvers
that choose different solutions than the provided one.

Hint: the specification has four conditions. A function that checks three
of them will accept some incorrect resolvers.
"""

from __future__ import annotations

from pbt.resolver import Problem, Solution


def is_valid_solution(problem: Problem, solution: Solution) -> bool:
    """True if `solution` is a valid solution for `problem`."""

    # condition 1: every chosen package version exists in the index
    for package, version in solution.items():
        if problem.release(package, version) is None:
            return False

    # condition 2: every root requirement is satisfied
    for req in problem.root:
        if req.package not in solution:
            return False
        if not req.allows(solution[req.package]):
            return False

    # condition 3: all dependencies of the chosen releases are satisfied
    for package, version in solution.items():
        release = problem.release(package, version)

        if release is None:
            return False

        for requirement in release.requires:
            if requirement.package not in solution:
                return False
            if not requirement.allows(solution[requirement.package]):
                return False

    # condition 4: every chosen package is needed 
    left = [requirement.package for requirement in problem.root]
    reachable = set()

    while left:
        package = left.pop()

        if package in reachable:
            continue

        reachable.add(package)
        release = problem.release(package, solution[package])

        if release is None:
            return False

        for requirement in release.requires:
            left.append(requirement.package)

    return set(solution) == reachable