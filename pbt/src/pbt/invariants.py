"""Warm-up, part 1 of your submission: properties of a topological sort.

TODO(students): implement is_valid_toposort().

Grading calls it directly, with outputs of incorrect implementations and of
several correct ones. It must return True for every correct order and False
for every incorrect one, for any DAG as described in pbt/toposort.py.
Do not change the imports.
"""

from __future__ import annotations

from collections.abc import Sequence


def is_valid_toposort(
    nodes: Sequence[int], edges: Sequence[tuple[int, int]], order: Sequence[int]
) -> bool:
    """True if `order` is a topological order of the DAG (nodes, edges)."""

    # check every node appears exactly once in the order
    if len(order) != len(nodes) or set(order) != set(nodes):
        return False

    # save the position of each node in the order for quick lookup
    positions = {node: index for index, node in enumerate(order)}

    # check that every source appears before its target
    for source, target in edges:
        if positions[source] >= positions[target]:
            return False
        
    return True
