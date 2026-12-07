#!/usr/bin/env python3
"""Exhaustive WOWII 394 check; Python 3.9+; no third-party dependencies.

Run: python3 verify394.py
Order: a1 b1 c1 d1 x1 w1 z1 a2 b2 c2 d2 x2 w2 z2 y.
The x,w,z vertices subdivide edges ab,bc,cd. y is the pendant.
The explicit matrix is the computation input; the construction is also rebuilt.
"""
from itertools import combinations
from functools import lru_cache
import json

LABEL = "a1 b1 c1 d1 x1 w1 z1 a2 b2 c2 d2 x2 w2 z2 y".split()
MATRIX = """
001110000000000
000111001000001
100001100000000
110000100000000
110000000000000
011000000000000
001100000000000
000000000111000
010000000011100
000000010000110
000000011000010
000000011000000
000000001100000
000000000110000
010000000000000
""".split()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def subsets(vertices):
    vertices = tuple(vertices)
    for size in range(len(vertices) + 1):
        yield from combinations(vertices, size)

def construction():
    edges = set()
    def edge(u, v):
        edges.add(tuple(sorted((u, v))))
    for j in (1, 2):
        for u, v in combinations("abcd", 2):
            if (u, v) not in [('a','b'),('b','c'),('c','d')]:
                edge(f"{u}{j}", f"{v}{j}")
        for u, v, w in [('a','b','x'),('b','c','w'),('c','d','z')]:
            edge(f"{u}{j}", f"{w}{j}")
            edge(f"{w}{j}", f"{v}{j}")
    edge('b1', 'b2')
    edge('b1', 'y')
    return edges

def verify():
    n = len(LABEL)
    V = frozenset(range(n))
    require(len(MATRIX) == n and all(len(r)==n and set(r)<=set('01') for r in MATRIX),
            'matrix must be square and binary')
    N = {i:frozenset(j for j in V if MATRIX[i][j]=='1') for i in V}
    require(all(i not in N[i] and all(i in N[j] for j in N[i]) for i in V),
            'matrix must define an undirected simple graph')
    E = [(i,j) for i,j in combinations(range(n),2) if j in N[i]]
    require({tuple(sorted((LABEL[i],LABEL[j]))) for i,j in E} == construction(),
            'matrix differs from written K4-subdivision construction')
    component = {0}
    while True:
        enlarged = component.union(*(N[v] for v in component))
        if enlarged == component:
            break
        component = enlarged
    require(component == V,'graph is disconnected')
    H = [0]*(n+1)
    for T in subsets(range(n)):
        D = frozenset(T)
        if all(len(N[v] & D)>=2 for v in V - D):
            H[len(D)] += 1
    gamma = next(s for s, count in enumerate(H) if count)
    # Exhaustively branch on leaving the first vertex free, or on its partner.
    @lru_cache(None)
    def matching(R):
        if not R:
            return ()
        u = min(R)
        W = R - {u}
        candidates = [matching(W)]
        for v in sorted(W & N[u]):
            candidates.append(((u,v),) + matching(W - {v}))
        return max(candidates, key=len)
    mat = matching(V)
    local = [max(len(T) for T in subsets(N[i])
                 if all(v not in N[u] for u,v in combinations(T,2))) for i in range(n)]
    minimal = [i for i in range(n) if local[i] == min(local)]
    A2 = [i for i in range(n) if len(N[i]) == 2]
    e2 = sum(i in A2 and j in A2 for i,j in E)
    triangle_count = sum(j in N[i] and k in N[i] and k in N[j]
                         for i,j,k in combinations(range(n),3))
    D0 = {0,1,2,3,7,8,9,10,14}
    require(all(len(N[i]&D0)>=2 for i in V-D0) and len(D0)==gamma,
            'displayed 2-domination certificate is invalid or nonminimal')
    require(H == [0]*9 + [64,240,337,226,79,14,1], 'unexpected enumeration histogram')
    require(gamma == 9 and len(mat)==7 and e2==0 and minimal==[14] and triangle_count==0,
            'counterexample invariants do not match')
    return {'vertices': n, 'edges': len(E), 'connected': True, 'triangles': triangle_count,
            'degrees_in_matrix_order':[len(N[i]) for i in range(n)],
            'subsets_examined': 2**n, 'gamma2': gamma, 'two_dominating_sets_by_size_0_to_n': H,
            'example_minimum_two_dominating_set':[LABEL[i] for i in sorted(D0)],
            'matching_number':len(mat), 'example_maximum_matching':[[LABEL[i], LABEL[j]] for i,j in mat],
            'degree_two_vertices': [LABEL[i] for i in A2], 'edges_joining_degree_two_vertices':e2,
            'local_independence_in_matrix_order':local,
            'minimum_local_independence_vertices':[LABEL[i] for i in minimal],
            'conjectured_upper_bound':len(mat)+e2+len(minimal),
            'excess':gamma-len(mat)-e2-len(minimal)}

if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
