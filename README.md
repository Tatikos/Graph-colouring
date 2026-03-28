# EPL341 – Assignment 2: Maximum k-Colorable Subgraph Solver

## Description

Given a randomly generated undirected graph G = (V, E) with N nodes (Erdős–Rényi model with edge probability p), and a number of available colors k, this program finds the **largest subset V' ⊆ V** such that the induced subgraph on V' is k-colorable (i.e., no two adjacent nodes share the same color).

### Approach

The problem is encoded as a **Partial Maximum Satisfiability (MaxSAT)** instance and solved with the **RC2** solver from the [PySAT](https://github.com/pysathq/pysat) library.

**SAT variables:**
| Variable | Meaning |
|---|---|
| `in[v]` | Node v is included in V' |
| `color[v][i]` | Node v is assigned color i |

**Soft clauses (maximised):**
- `in[v]` with weight 1 for every node v — the solver maximises the number of included nodes.

**Hard clauses (must be satisfied):**
- If v ∈ V', it must receive at least one color.
- If v ∈ V', it must receive at most one color (pairwise exclusion).
- If (u, v) ∈ E and both u, v ∈ V', they cannot share the same color.

## Requirements

- Python 3.8+
- [NetworkX](https://networkx.org/) – random graph generation
- [PySAT](https://github.com/pysathq/pysat) – MaxSAT solving

Install dependencies:

```bash
pip install networkx python-sat
```

## Execution

Make the script executable (once):

```bash
chmod +x solver.py
```

Run:

```bash
./solver.py N k p
```

Or equivalently:

```bash
python3 solver.py N k p
```

| Argument | Type | Description |
|---|---|---|
| `N` | int | Number of nodes in the graph |
| `k` | int | Number of available colors |
| `p` | float | Edge probability (0.0 – 1.0) |

## Output Format

**Line 1** – all edges of the generated graph, space-separated, each written as `v-u` where v < u.  
**Line 2** – colorings of the nodes in V', space-separated, each written as `v:c`.

### Example

```bash
./solver.py 5 2 0.5
```

```
0-1 0-2 0-3 1-2 2-4
0:0 1:1 3:1 4:0
```

> **Note:** The graph is randomly generated on every run, so edges and colorings will differ each time. The example above is illustrative of the output format only (taken from the assignment spec). A different run of the same command may produce a sparser or denser graph with all 5 nodes included.
