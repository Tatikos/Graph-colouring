#!/usr/bin/env python3
"""
EPL341 - Assignment 2
Maximum k-colorable subgraph solver using MaxSAT (PySAT RC2).

Usage: ./solver N k p
  N - number of nodes
  k - number of available colors
  p - edge probability (Erdos-Renyi model)
"""

import sys
import networkx as nx
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2


def in_var(v, N, k):
    """SAT variable index for 'node v is included in V''. (1-indexed)"""
    return v + 1


def color_var(v, i, N, k):
    """SAT variable index for 'node v has color i'. (1-indexed)"""
    return N + v * k + i + 1


def solve(N, k, p):
    # ── 1. Generate random graph ──────────────────────────────────────────
    G = nx.erdos_renyi_graph(N, p)

    # ── 2. Print edges (first line of output) ─────────────────────────────
    edges = sorted((min(u, v), max(u, v)) for u, v in G.edges())
    edge_str = " ".join(f"{u}-{v}" for u, v in edges)
    print(edge_str)

    # Edge case: no colors available → print empty coloring line and exit
    if k == 0:
        print()
        return

    # ── 3. Build WCNF for Partial MaxSAT ─────────────────────────────────
    #
    # Variables:
    #   in[v]       : node v is included in V'        (indices 1 .. N)
    #   color[v][i] : node v is assigned color i      (indices N+1 .. N+N*k)
    #
    # Soft clauses  (weight 1): include every node   → maximise |V'|
    # Hard clauses (no weight):
    #   (a) Included node must have ≥ 1 color
    #   (b) Included node must have ≤ 1 color  (pairwise exclusion)
    #   (c) Adjacent included nodes must have different colors

    wcnf = WCNF()

    # Soft: prefer every node to be included
    for v in range(N):
        wcnf.append([in_var(v, N, k)], weight=1)

    # Hard (a): in[v] → (color[v][0] ∨ … ∨ color[v][k-1])
    for v in range(N):
        clause = [-in_var(v, N, k)] + [color_var(v, i, N, k) for i in range(k)]
        wcnf.append(clause)

    # Hard (b): in[v] → ¬color[v][i] ∨ ¬color[v][j]  for every pair i≠j
    for v in range(N):
        for i in range(k):
            for j in range(i + 1, k):
                wcnf.append(
                    [-in_var(v, N, k), -color_var(v, i, N, k), -color_var(v, j, N, k)]
                )

    # Hard (c): in[u] ∧ in[v] ∧ (u,v)∈E → ¬color[u][i] ∨ ¬color[v][i]
    for u, v in G.edges():
        for i in range(k):
            wcnf.append(
                [
                    -in_var(u, N, k),
                    -in_var(v, N, k),
                    -color_var(u, i, N, k),
                    -color_var(v, i, N, k),
                ]
            )

    # ── 4. Solve with RC2 (MaxSAT) ────────────────────────────────────────
    with RC2(wcnf) as rc2:
        model = rc2.compute()

    if model is None:
        # Unsatisfiable (shouldn't happen for k≥1)
        print()
        return

    model_set = set(model)

    # ── 5. Extract & print coloring (second line of output) ───────────────
    colorings = []
    for v in range(N):
        if in_var(v, N, k) in model_set:
            for i in range(k):
                if color_var(v, i, N, k) in model_set:
                    colorings.append(f"{v}:{i}")
                    break

    print(" ".join(colorings))


def main():
    if len(sys.argv) != 4:
        print("Usage: solver N k p", file=sys.stderr)
        sys.exit(1)

    try:
        N = int(sys.argv[1])
        k = int(sys.argv[2])
        p = float(sys.argv[3])
    except ValueError:
        print("Error: N and k must be integers, p must be a float.", file=sys.stderr)
        sys.exit(1)

    if N < 1:
        print("Error: N must be at least 1.", file=sys.stderr)
        sys.exit(1)
    if k < 0:
        print("Error: k must be non-negative.", file=sys.stderr)
        sys.exit(1)
    if not (0.0 <= p <= 1.0):
        print("Error: p must be in [0, 1].", file=sys.stderr)
        sys.exit(1)

    solve(N, k, p)


if __name__ == "__main__":
    main()
