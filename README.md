# Counterexamples to Graffiti.pc Conjecture 394

An AI-assisted graph theory research manuscript, 7 December 2026. Research project coordinated by **Shuo Chen (Zhejiang University)**. This is a public-facing research package prepared for independent checking, not a peer-reviewed publication or an upstream Formal Conjectures contribution.

## Result

Conjecture 394 of [Written on the Wall II](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/) (January 2010) proposes, for connected graphs on more than two vertices,

$$\gamma_2(G)\le \mu(G)+|E(G[A_2])|+|M|.$$

Here $\gamma_2$ is the 2-domination number, $\mu$ the matching number, $A_2$ the degree-two vertices, and $M$ the vertices attaining minimum local independence (the independence number of each open neighborhood). The exact formula was checked against the [official entry](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/conjectures.json) and its [linked definitions](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/definitions.json).

For each integer $r\ge1$, the manuscript constructs a connected triangle-free graph $G_r$ with

| Invariant | Exact value |
| --- | --- |
| Vertices | $7r+1$ |
| Edges | $10r$ |
| 2-domination number | $4r+1$ |
| Matching number | $3r+\lfloor(r+1)/2\rfloor$ |
| Edges inside the degree-two set | $0$ |
| Number of minimum-local-independence vertices | $1$ |
| Excess over the conjectured bound | $\lfloor r/2\rfloor$ |

Thus the conjecture fails for every $r\ge2$ (and holds with equality on $G_1$); no fixed additive constant can repair it. At $r=2$, the graph has 15 vertices and 20 edges, with $9>7+0+1=8$. No claim of minimum counterexample order or priority is made.

## Materials and reproducibility

- [English manuscript (PDF)](paper/main.pdf) and [LaTeX source](paper/main.tex): construction, exact combinatorial proof for every $r$, adjacency matrix, independent verification and references.
- [Python verification](python/README.md): standard-library code (Python 3.10+), adjacency matrix, tests, and numerical results. All 32,768 vertex subsets of the 15-vertex instance are checked. The formulas are also checked at $r=1,\ldots,30$, with exhaustive subset cross-checks for $r=1,2,3$; all six automated tests passed.
- [Lean 4 certificates](lean/README.md): standalone finite-graph certificates and reproduction instructions, pinned to Lean **4.19.0**. The preferred certificate uses kernel reduction and proof composition, while the legacy one uses native computation. Both independently ran successfully; the supplementary sanity checks also passed.
- [Source and mathematical audit](docs/audit.md): exact source alignment, original-file checksums, changes, and limits of the claims.
- `SHA256SUMS.txt`: checksums for the delivered files (excluding the manifest itself).

From the repository root, read the component README files before reproducing them. The manuscript can be rebuilt with a standard LaTeX distribution (`cd paper; pdflatex main.tex` twice), or `tectonic paper/main.tex` from the root. No external images or bibliography files are required.

**Formalization boundary.** The infinite family is proved in the manuscript by an ordinary combinatorial argument. The Lean files certify only the explicitly encoded 15-vertex graph, using standalone definitions. They neither formalize the infinite family nor prove an equivalence to or refutation of the Mathlib-based declaration in [Formal Conjectures PR #9281](https://github.com/google-deepmind/formal-conjectures/pull/9281). See the Lean README for the trust assumptions and exact axiom reports.

**AI assistance and status.** ChatGPT-based agents contributed substantially to the construction, proofs, implementation, verification and manuscript. The results are offered for independent review; the original maintainers and the upstream project have not been established to have accepted them. No claim of journal publication or institutional endorsement is made.
