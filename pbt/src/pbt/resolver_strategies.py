"""Main task, part 3 of your submission: generators of resolution problems.

TODO(students): implement problems() and planted_problems().

Grading runs your generators against incorrect resolvers. Some are wrong on
almost any input; others are wrong only on inputs a naive generator rarely
produces. Your generators are measured by how many of those they expose,
with a fixed number of examples per test.

  * problems(): any well-formed problems, satisfiable or not. Every
    Problem you build is checked when it is constructed (see the dataclasses
    in pbt/resolver.py).

  * planted_problems(): pairs (problem, witness) where `witness` is a valid
    solution for `problem` by construction. A resolver that returns None for
    such a problem is wrong. Every witness you produce is checked against a
    reference implementation of the properties; a single invalid witness
    makes this generator score zero.

Think about what makes resolution hard, and make sure your generators
produce it often. Filtering with assume() or .filter() to reach the
interesting cases tends to fail Hypothesis's health checks; construct them
instead. Do not change the imports, except to add more from hypothesis.
"""

from __future__ import annotations

from hypothesis import strategies as st

from pbt.resolver import Problem, Release, Requirement


# helper function to generate requirements for packages
def generate_requirements(
    draw: st.DrawFn, package_names: list[str]) -> tuple[Requirement, ...]:

    requirements = []

    count = draw(st.integers(min_value=0, max_value=3))

    for _ in range(count):
        package = draw(st.sampled_from(package_names))
        version1 = draw(st.integers(min_value=1, max_value=99))
        version2 = draw(st.integers(min_value=1, max_value=99))

        low = min(version1, version2)
        high = max(version1, version2)

        requirements.append(Requirement(package, low, high))

    return tuple(requirements)


def problems() -> st.SearchStrategy[Problem]:
    """Well-formed problems, satisfiable or not."""

    @st.composite
    def generate_problems(draw: st.DrawFn) -> Problem:
        
        # generate package names
        packages = draw(
            st.lists(
                st.sampled_from(["a", "b", "c", "d", "e", "f"]),
                unique=True,
                max_size=6,
            )
        )
        
        # these extra names represent missing packages that have no releases
        all_names = packages + ["missing", "unknown"]
        
        releases = []
        
        # give each package one or more available versions
        for package in packages:
          versions = draw(
              st.lists(
                  st.integers(min_value=1, max_value=99),
                  min_size=1,
                  max_size=3,
                  unique=True,
              )
          )
        
          for version in versions:
            requires = generate_requirements(draw, all_names)
            releases.append(Release(package, version, requires))
        
        # generate root requirements (packages and version ranges requested by the user)
        root = generate_requirements(draw, all_names)
        
        return Problem(tuple(releases), root)
    
    return generate_problems()



def planted_problems() -> st.SearchStrategy[tuple[Problem, dict[str, int]]]:
    """Problems paired with a valid solution built in."""

    @st.composite
    def generate_planted_problems(draw: st.DrawFn) -> tuple[Problem, dict[str, int]]:
        
        packages = draw(
            st.lists(
                st.sampled_from(["a", "b", "c", "d", "e", "f"]),
                min_size=1,
                max_size=6,
                unique=True,
            )
        )

        # choose 1 version for every package 
        witness = {
            package: draw(st.integers(min_value=1, max_value=99))
            for package in packages
        }

        releases = []

        for index, package in enumerate(packages):
            requires = []

            # connect each package to the next one so every package is reachable (through dependencies)
            if index + 1 < len(packages):
                next_package = packages[index + 1]
                requires.append(Requirement(next_package, 1, 99))

            # add extra dependencies, including possible cycles
            extra_count = draw(st.integers(min_value=0, max_value=2))

            for _ in range(extra_count):
                target = draw(st.sampled_from(packages))
                target_version = witness[target]

                low = draw(st.integers(min_value=1, max_value=target_version))
                high = draw(st.integers(min_value=target_version, max_value=99))

                requires.append(Requirement(target, low, high))

            releases.append(
                Release(package, witness[package], tuple(requires))
            )

            # add alternative version that cannot be used successfully
            other_version = 99 if witness[package] != 99 else 98

            releases.append(
                Release(
                    package,
                    other_version,
                    (Requirement("missing", 1, 99),),
                )
            )

        # the first package is the starting point of the dependency chain
        root = (Requirement(packages[0], 1, 99),)

        problem = Problem(tuple(releases), root)

        return problem, witness

    return generate_planted_problems()