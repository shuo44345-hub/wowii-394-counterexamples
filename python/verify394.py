#!/usr/bin/env python3
"""Deterministic, standard-library checks of Conjecture 394 counterexamples.

Run with Python 3.10 or later. No graph packages or network are required.
The CSV is the primary input for the finite witness; the chain of blocks is
constructed independently. Finite computations are not a proof for all r.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
from typing import Iterable, Iterator


HERE = Path(__file__).resolve().parent
MATRIX_FILE = HERE / "adjacency-matrix.csv"
BLOCK_LABELS = tuple("abcdxwz")
B = 1  # local index of the only block vertex incident with external edges
# a-x-b-w-c-z-d (the subdivided path), plus a-c, a-d, b-d.
BLOCK_EDGES = ((0, 4), (4, 1), (1, 5), (5, 2), (2, 6), (6, 3),
               (0, 2), (0, 3), (1, 3))
EXPECTED_HISTOGRAM = [0] * 9 + [64, 240, 337, 226, 79, 14, 1]


def require(condition: bool, message: str) -> None:
    """Unlike assert, checks remain active under python -O."""
    if not condition:
        raise ValueError(message)


def vertices(mask: int) -> Iterator[int]:
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def submasks(mask: int) -> Iterator[int]:
    submask = mask
    while True:
        yield submask
        if not submask:
            break
        submask = (submask - 1) & mask


@dataclass(frozen=True)
class Graph:
    labels: tuple[str, ...]
    neighbors: tuple[int, ...]

    def __post_init__(self) -> None:
        n = len(self.labels)
        require(n > 0 and len(self.neighbors) == n and len(set(self.labels)) == n,
                "invalid vertex or row count, or duplicate labels")
        for u, row in enumerate(self.neighbors):
            require(0 <= row <= self.full and not (row & (1 << u)),
                    "invalid row or loop in adjacency matrix")
        for u, row in enumerate(self.neighbors):
            require(all((self.neighbors[v] >> u) & 1 for v in vertices(row)),
                    "adjacency matrix not symmetric")

    @property
    def n(self) -> int:
        return len(self.labels)

    @property
    def full(self) -> int:
        return (1 << self.n) - 1

    @property
    def edges(self) -> tuple[tuple[int, int], ...]:
        return tuple((u, v) for u, row in enumerate(self.neighbors)
                     for v in vertices(row) if u < v)

    @classmethod
    def from_edges(cls, labels: Iterable[str], edges: Iterable[tuple[int, int]]) -> Graph:
        labels = tuple(labels)
        rows = [0] * len(labels)
        for u, v in edges:
            require(0 <= u < len(labels) and 0 <= v < len(labels) and u != v,
                    "invalid edge")
            require(not (rows[u] & (1 << v)), "duplicate edge")
            rows[u] |= 1 << v
            rows[v] |= 1 << u
        return cls(labels, tuple(rows))


def read_matrix(path: Path) -> Graph:
    with path.open(encoding="utf-8-sig", newline="") as source:
        table = list(csv.reader(source))
    require(bool(table) and bool(table[0]) and table[0][0] == "vertex", "invalid CSV header")
    labels = tuple(table[0][1:])
    require(len(table) == len(labels) + 1, "wrong CSV row count")
    rows = []
    for u, row in enumerate(table[1:]):
        require(len(row) == len(labels) + 1 and row[0] == labels[u], "wrong CSV row length/order")
        require(all(x in {"0", "1"} for x in row[1:]), "nonbinary CSV matrix")
        rows.append(sum(int(x) << v for v, x in enumerate(row[1:])))
    return Graph(labels, tuple(rows))


def construct_family(r: int) -> Graph:
    """Build G_r with block order a_i,b_i,c_i,d_i,x_i,w_i,z_i, then y."""
    require(r >= 1, "r must be a positive integer")
    labels = [f"{letter}{i + 1}" for i in range(r) for letter in BLOCK_LABELS] + ["y"]
    edges = [(7 * i + u, 7 * i + v) for i in range(r) for u, v in BLOCK_EDGES]
    edges += [(7 * i + B, 7 * (i + 1) + B) for i in range(r - 1)]
    edges += [(B, 7 * r)]
    return Graph.from_edges(labels, edges)


def is_connected(graph: Graph) -> bool:
    reached, frontier = 1, 1
    while frontier:
        expansion = 0
        for u in vertices(frontier):
            expansion |= graph.neighbors[u]
        frontier = expansion & ~reached
        reached |= frontier
    return reached == graph.full


def is_two_dominating(graph: Graph, selected: int) -> bool:
    require(0 <= selected <= graph.full, "invalid vertex subset")
    return all((graph.neighbors[u] & selected).bit_count() >= 2
               for u in vertices(graph.full ^ selected))


def domination_histogram(graph: Graph) -> list[int]:
    """Test every vertex set (generic exact enumeration)."""
    counts = [0] * (graph.n + 1)
    for selected in range(graph.full + 1):
        if is_two_dominating(graph, selected):
            counts[selected.bit_count()] += 1
    return counts


def alpha_on_neighbors(graph: Graph, u: int) -> int:
    """Directly enumerate independent subsets of the open neighborhood."""
    return max(selected.bit_count() for selected in submasks(graph.neighbors[u])
               if all(not (graph.neighbors[v] & selected) for v in vertices(selected)))


def maximum_matching(graph: Graph) -> tuple[tuple[int, int], ...]:
    """Exact memoized search: least remaining vertex is free or paired."""
    @lru_cache(maxsize=None)
    def search(remaining: int) -> tuple[tuple[int, int], ...]:
        if not remaining:
            return ()
        bit = remaining & -remaining
        u = bit.bit_length() - 1
        others = remaining ^ bit
        best = search(others)
        for v in vertices(graph.neighbors[u] & others):
            candidate = ((u, v),) + search(others ^ (1 << v))
            if len(candidate) > len(best):
                best = candidate
        return best

    result = search(graph.full)
    require(valid_matching(graph, result), "search generated an invalid matching")
    return result


def valid_matching(graph: Graph, matching: Iterable[tuple[int, int]]) -> bool:
    used: set[int] = set()
    for u, v in matching:
        if not (0 <= u < graph.n and 0 <= v < graph.n and graph.neighbors[u] & (1 << v)):
            return False
        if u in used or v in used or u == v:
            return False
        used.update((u, v))
    return True


def graph_parameters(graph: Graph) -> dict:
    degrees = [row.bit_count() for row in graph.neighbors]
    local = [alpha_on_neighbors(graph, v) for v in range(graph.n)]
    triangles_times_three = sum((graph.neighbors[u] & graph.neighbors[v]).bit_count()
                                for u, v in graph.edges)
    require(triangles_times_three % 3 == 0, "triangle edge count should be divisible by three")
    degree_two = [v for v in range(graph.n) if degrees[v] == 2]
    degree_two_set = set(degree_two)
    minimum_local = min(local)
    minimizers = [v for v, a in enumerate(local) if a == minimum_local]
    matching = maximum_matching(graph)
    return {
        "vertices": graph.n,
        "edges": len(graph.edges),
        "connected": is_connected(graph),
        "triangles": triangles_times_three // 3,
        "degrees_in_matrix_order": degrees,
        "matching_number": len(matching),
        "example_maximum_matching": [[graph.labels[u], graph.labels[v]] for u, v in matching],
        "degree_two_vertices": [graph.labels[u] for u in degree_two],
        "edges_joining_degree_two_vertices": sum(u in degree_two_set and v in degree_two_set
                                                   for u, v in graph.edges),
        "local_independence_in_matrix_order": local,
        "minimum_local_independence": minimum_local,
        "minimum_local_independence_vertices": [graph.labels[v] for v in minimizers],
    }


def check_witnesses(graph: Graph, r: int, gamma: int, mu: int) -> int:
    """Check the explicit dominating set and matching in the paper."""
    selected = (1 << (7 * r)) | sum(1 << (7 * i + j) for i in range(r) for j in range(4))
    require(is_two_dominating(graph, selected) and selected.bit_count() == gamma,
            "the paper's displayed 2-dominating set is invalid or nonminimal")
    matching = [(7 * i + u, 7 * i + v) for i in range(r) for u, v in ((0, 4), (2, 5), (3, 6))]
    path = [7 * r] + [7 * i + B for i in range(r)]
    matching.extend(zip(path[::2], path[1::2]))
    require(valid_matching(graph, matching) and len(matching) == mu,
            "the paper's displayed matching is invalid or nonmaximum")
    require(mu == graph.n // 2, "the matching does not attain the elementary order bound")
    return selected


def check_family_formulas(graph: Graph, p: dict, gamma: int, r: int) -> int:
    require(p["vertices"] == 7 * r + 1 and p["edges"] == 10 * r, "wrong order or size")
    require(p["connected"] and p["triangles"] == 0, "wrong connectivity/triangle count")
    expected_degrees = []
    for i in range(r):
        b_degree = 3 + (i > 0) + (i < r - 1) + (i == 0)
        expected_degrees.extend((3, b_degree, 3, 3, 2, 2, 2))
    expected_degrees.append(1)
    degrees = p["degrees_in_matrix_order"]
    require(degrees == expected_degrees and sum(degrees) == 2 * p["edges"], "wrong degrees")
    require(p["degree_two_vertices"] == [f"{u}{i + 1}" for i in range(r) for u in "xwz"],
            "wrong degree-two vertices")
    require(p["edges_joining_degree_two_vertices"] == 0, "degree-two vertices are not independent")
    require(p["local_independence_in_matrix_order"] == degrees, "wrong local independence numbers")
    require(p["minimum_local_independence"] == 1 and p["minimum_local_independence_vertices"] == ["y"],
            "wrong local-independence minimum or minimizers")
    require(gamma == 4 * r + 1, "wrong 2-domination number")
    mu = p["matching_number"]
    require(mu == 3 * r + (r + 1) // 2, "wrong matching number")
    rhs = mu + p["edges_joining_degree_two_vertices"] + len(p["minimum_local_independence_vertices"])
    require(rhs == 3 * r + (r + 1) // 2 + 1 and gamma - rhs == r // 2, "wrong bound/excess")
    p["gamma2"] = gamma
    p["conjectured_upper_bound"] = rhs
    p["excess"] = gamma - rhs
    return check_witnesses(graph, r, gamma, mu)


def chain_domination_histogram(r: int) -> list[int]:
    """Exact finite DP over all 128 subsets of each seven-vertex block.

    The only external adjacency of a block is through b_i. For every
    possible chosen subset, check 2-domination of all other local vertices;
    the unchosen attachment vertex may still need its right-hand neighbor.
    The boundary state stores whether b_i is chosen and whether it requires
    b_{i+1} to be chosen. Count every complete vertex set by its cardinality.
    This enumerates choices implicitly for any fixed r, not a proof that the
    output matches the closed-form theorem for every r.
    """
    require(r >= 1, "r must be positive")
    block = Graph.from_edges(BLOCK_LABELS, BLOCK_EDGES)
    possibilities = []
    for local in range(1 << 7):
        if not all(u == B or local & (1 << u) or (block.neighbors[u] & local).bit_count() >= 2
                   for u in range(7)):
            continue
        chosen_b = bool(local & (1 << B))
        local_at_b = (block.neighbors[B] & local).bit_count()
        possibilities.append((chosen_b, local_at_b, local.bit_count()))

    # The leaf y is forced into every 2-dominating set; it is the leftmost
    # vertex neighboring b_1. No constraint on the chosen leaf remains.
    n = 7 * r + 1
    dp: dict[tuple[bool, bool], list[int]] = {(True, False): [0, 1] + [0] * (n - 1)}
    for _ in range(r):
        new: dict[tuple[bool, bool], list[int]] = {}
        for (previous_chosen, previous_needs_right), histogram in dp.items():
            for chosen_b, local_at_b, count in possibilities:
                if previous_needs_right and not chosen_b:
                    continue
                needed = 0 if chosen_b else max(0, 2 - local_at_b - int(previous_chosen))
                if needed > 1:
                    continue
                target = new.setdefault((chosen_b, bool(needed)), [0] * (n + 1))
                for k, number in enumerate(histogram):
                    if number:
                        require(k + count <= n, "DP count out of bounds")
                        target[k + count] += number
        dp = new
    # There is no right-hand neighbor at the last block.
    return [sum(histogram[k] for (_, needs_right), histogram in dp.items() if not needs_right)
            for k in range(n + 1)]


def first_nonzero(histogram: list[int]) -> int:
    return next(k for k, number in enumerate(histogram) if number)


def verify_finite(matrix_path: Path = MATRIX_FILE) -> dict:
    graph = read_matrix(matrix_path)
    require(graph == construct_family(2), "matrix and textual construction differ")
    histogram = domination_histogram(graph)
    require(histogram == EXPECTED_HISTOGRAM, "unexpected histogram for the supplied matrix")
    require(histogram == chain_domination_histogram(2), "direct and chain enumerations disagree")
    parameters = graph_parameters(graph)
    selected = check_family_formulas(graph, parameters, first_nonzero(histogram), 2)
    return {**parameters,
            "matrix_matches_construction": True,
            "subsets_examined": 2 ** graph.n,
            "two_dominating_sets_by_size_0_to_n": histogram,
            "minimum_two_dominating_set_count": histogram[parameters["gamma2"]],
            "example_minimum_two_dominating_set": [graph.labels[v] for v in vertices(selected)]}


def verify_chain(r: int) -> dict:
    graph = construct_family(r)
    histogram = chain_domination_histogram(r)
    # Calibrate the block DP against a generic exhaustive search at small r.
    if r <= 3:
        require(histogram == domination_histogram(graph), "DP and brute-force enumeration disagree")
    parameters = graph_parameters(graph)
    gamma = first_nonzero(histogram)
    check_family_formulas(graph, parameters, gamma, r)
    summary_keys = ("vertices", "edges", "connected", "triangles", "gamma2", "matching_number",
                    "edges_joining_degree_two_vertices", "minimum_local_independence",
                    "minimum_local_independence_vertices", "conjectured_upper_bound", "excess")
    return {"r": r, **{key: parameters[key] for key in summary_keys},
            "degree_two_vertex_count": len(parameters["degree_two_vertices"]),
            "minimum_two_dominating_set_count": histogram[gamma]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, default=MATRIX_FILE,
                        help="CSV adjacency matrix (must match the 15-vertex construction)")
    parser.add_argument("--max-r", type=int, default=30,
                        help="check every generated chain from 1 through this value, 0 to skip (default: 30)")
    args = parser.parse_args()
    if not 0 <= args.max_r <= 30:
        parser.error("--max-r must be in [0, 30] (resource limit for recursive exact matching)")
    result = {"finite_instance": verify_finite(args.matrix),
              "family_samples": [verify_chain(r) for r in range(1, args.max_r + 1)],
              "scope": "Exact finite checks only; the theorem for all r uses the combinatorial proof."}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
