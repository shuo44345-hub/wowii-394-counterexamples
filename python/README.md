# Python reproduction

This directory contains a deterministic, standard-library verification of the finite counterexample in the paper, together with exact checks on finitely many generated members of the family. No third-party packages or downloads are required.

## Run

With Python 3.10 or newer (tested on Python 3.14.6):

```sh
cd python
python verify394.py
python -m unittest -v
```

The verifier reads `adjacency-matrix.csv` next to the script, checks the actual matrix against an independently generated edge set for $G_2$, and exits with an exception if a check fails. Its default JSON output (`verification-results.json` is the recorded output) includes the finite counterexample and checks every $G_r$ for $1 \le r \le 30$. To check only the supplied matrix, run `python verify394.py --max-r 0`. One can specify a different CSV with `--matrix`, but its labeled adjacency matrix must agree with the paper. The `--max-r` resource limit of 30 is only an implementation/testing limit.

## What is calculated

- The labeled adjacency matrix is checked for shape, binary entries, zero diagonal, symmetry, and equality with the subdivided-$K_4$ block construction. Connectivity is checked by a graph search, and triangles by counting common neighbors of adjacent vertices.
- All $2^{15}=32,768$ subsets of the CSV graph are tested for 2-domination using open-neighborhood bit masks. The reported size distribution includes exactly 64 sets of minimum cardinality 9.
- Maximum matching is computed by an exact memoized search (a remaining vertex may be unmatched or paired with any remaining neighbor). The displayed matching construction is checked separately. The independence number of each open neighborhood is calculated by exhaustively testing its subsets, not by assuming triangle-freeness.
- The degree-two vertices, the edges whose endpoints both have degree two, the minimum local independence value, all vertices attaining that minimum, and the inequality's two sides are derived from the graph.
- Sampled bigger chains use an exact finite-state counting algorithm for the 2-dominating sets, enumerating the 128 subsets of each seven-vertex block. Only the attachment vertex $b_i$ can have external neighbors. A boundary state records whether the last attachment is selected and whether it still needs its next attachment to be selected. Adding a block checks the previous boundary constraint and all internal domination constraints; the final boundary cannot need another neighbor. The leaf is forced into every 2-dominating set. This computes the full size histogram for each tested finite chain without assuming the paper's formula. At $r=1,2,3$, its histogram is also checked against brute-force enumeration (256, 32,768 and 4,194,304 vertex subsets, respectively). The matching, local independence and structural parameters are computed on the full generated graph.

The result for $r=2$ is

$$
n=15,\quad |E|=20,\quad \gamma_2=9,\quad \mu=7,\quad |E(G[A_2])|=0,\quad |M|=1.
$$

Hence the conjectured right-hand side is 8. The sole local-independence minimizer is the leaf `y`; the six degree-two vertices induce no edges. The degree vector and local independence vector in CSV order are both `(3,5,3,3,2,2,2,3,4,3,3,2,2,2,1)`.

The exact histogram, indexed by subset cardinality 0 through 15, is:

```text
[0, 0, 0, 0, 0, 0, 0, 0, 0, 64, 240, 337, 226, 79, 14, 1]
```

For every sampled $r=1,\ldots,30$, the independently calculated counts agree with the paper's formulas, including $\gamma_2(G_r)=4r+1$, $\mu(G_r)=3r+\lfloor(r+1)/2\rfloor$, and the excess $\lfloor r/2\rfloor$. At $r=30$, for example, the graph has 211 vertices and 300 edges; the left and right sides are 121 and 106, respectively. These are finite computational checks, not a proof that the formulas hold for arbitrarily large $r$. The paper supplies the separate combinatorial proof for all positive integers $r$.

The subsets of the 15-vertex graph are exhaustively checked; **this is not an exhaustive search of all graphs on up to 15 vertices** and does not establish the minimal possible counterexample order.

## Original materials and replay

`original/verify394.py` and `original/python-verification.json` are the unmodified script and its recorded output from the supplied review archive. The archived `adjacency-matrix.csv` is also unchanged. The supplied SHA-256 manifest was checked against all eight listed source files; all hashes matched.

Replay the original, Python 3.9+ script separately:

```sh
python original/verify394.py
```

During the review, this original script ran successfully and its output matched the original JSON at every field. `test_verify394.py` reproduces that comparison and checks the new independent verifier against the original result; it also checks the family samples and malformed-input handling.

Input SHA-256 hashes (the unchanged bytes):

| File | SHA-256 |
|---|---|
| `adjacency-matrix.csv` | `4ea35afacc3161a2161698ac2d4ae0e85aba295fab01c23068e1a76135219704` |
| `original/verify394.py` | `7db426a44999e512a412f1f548dd5869caa48aabf6fd4ada0c105696d0e5e966` |
| `original/python-verification.json` | `1211fb335240e40012be2a80c8b0a57139db518cd0cc83c1474d6dde329ca8d9` |
