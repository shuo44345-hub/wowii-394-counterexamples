# Source and mathematical audit

Audit date: 7 December 2026 (China Standard Time). This note records the mathematical and documentary checks performed for the English revision. It does not claim peer review or programmatic equivalence to a separately defined graph theory library.

## 1. Sources and statement alignment

The primary source is Ermelinda DeLaViña's [Written on the Wall II register](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/). Its live JavaScript data URLs were fetched successfully:

- [conjectures.json](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/conjectures.json), entry ID 394.
- [definitions.json](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/definitions.json), entries 90, 11, 2, 4, 100 (as linked by entry 394).
- [comments.json](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/comments.json), entry ID 394.

The entry's literal hypothesis is “If G is a connected graph on n > 2 vertices”. The formula, with HTML entities and subscript markup decoded but no mathematical change, is

$$\gamma_2\le\mu(G)+|E(G[A_2])|+|M|.$$

The raw entry is labeled `open`, with `substatus: null`, announcement `Jan. 2010`, and no listed counterexample URL. The separate comments data record the January 2010 date. This is the register's state on the audit date, not evidence of an exhaustive novelty search.

SHA-256 of the downloaded JSON bytes on the audit date (the live files can change): `conjectures.json` `014eca35a9a339807e6585144b4cd1e8a4db5ef41b94bc297da69bcab7399d1a`; `definitions.json` `3939e996f49620ca3a59244f503f921a70fcfd297008afbf682c440b85ce2418`; `comments.json` `ef66848ac0747cd99afc4a855ecbe4e3c6e536f859318486ef4758e41aa43ae0`.

| Item | Definition used in the manuscript | Source comparison |
| --- | --- | --- |
| Graph and hypothesis | finite, simple, undirected, connected, order > 2 | Connected/order condition matches entry 394. The explicit graph convention is standard and stated in the related 2010 paper; the original entry itself does not literally include “simple”. |
| $\gamma_2(G)$ | minimum size of a subset with at least two distinct selected neighbors for every unselected vertex | ID 90; its shorthand “adjacent to 2 vertices” agrees with the explicit at-least-$k$ definition in the [2010 paper](https://www.uhd.edu/documents/academics/sciences/gpcon2-dominmay17.pdf). |
| $\mu(G)$ | maximal cardinality of a matching (pairwise disjoint edges) | ID 2; exact meaning. Here maximal cardinality means maximum, not merely inclusion-maximal. |
| $A_2$ | vertices of degree exactly two | Entry 394 and ID 11; no `≤2` substitution. |
| $E(G[A_2])$ | edges of the induced subgraph on $A_2$ | ID 100; one count per undirected edge, not a count of vertices or incidences. |
| $\lambda_G(v)$ | $\alpha(G[N_G(v)])$ with open neighborhood | ID 4; no closed neighborhood or global independence number. |
| $M$ | set of vertices attaining the minimum local independence | Entry 394 and ID 4; RHS uses $|M|$, not $\lambda_{\min}$. |

The original formula and substantive hypothesis agree with the paper. The prose is not reproduced word-for-word: notably, the source contains a minor grammatical omission, its $\gamma_2$ has no explicit argument, and the manuscript makes graph conventions and dependence on $G$ explicit.

### Formal Conjectures reference

Read [PR #9281](https://github.com/google-deepmind/formal-conjectures/pull/9281/files) and the proposed [`GraphConjecture394.lean`](https://github.com/boraberk/formal-conjectures/blob/d688c5f4847c89d25c2415fbc05ba7e3eab68222/FormalConjectures/WrittenOnTheWallII/GraphConjecture394.lean) at branch head `d688c5f4847c89d25c2415fbc05ba7e3eab68222` (obtained with `git ls-remote`). Its declared hypothesis is `G.Connected` and `2 < Fintype.card α`. Its RHS has the matching number, cardinality of `internalEdges G A2`, and cardinality of the minimizer set defined by comparing `indepNeighborsCard G v` with the value at every vertex. The [proposed `kDominationNumber` definition](https://github.com/boraberk/formal-conjectures/blob/d688c5f4847c89d25c2415fbc05ba7e3eab68222/FormalConjecturesForMathlib/Combinatorics/SimpleGraph/Domination.lean) uses the minimum of the cardinalities of finite sets satisfying the at-least-$k$ condition. The proposed theorem body ends in `sorry`. The textual statement is compatible with the original conjecture; no formal bridge or upstream proof was attempted or established here. PR status/category can change after the audit.

## 2. Mathematical audit

Two independent reviews of the proof and concrete graph agreed with the following computations:

- Each seven-vertex block is the result of replacing three distinct edges of $K_4$ by three two-edge paths: $6-3+6=9$ edges. The chain contributes $r-1$ edges and the leaf contributes one. Thus order $7r+1$, size $10r$.
- The inserted vertices have nonadjacent neighbors, the four original vertices induce a path, and the added edges are bridges. Connectivity and absence of triangles follow for every $r\ge1$.
- Each original vertex has degree at least three. In detail, $d(a_i)=d(c_i)=d(d_i)=3$, $d(b_i)=4+\mathbf{1}_{i<r}$, all inserted vertices have degree two, $d(y)=1$. The sum of the degrees is $20r$, agreeing with the edge count.
- The domination lower bound applies to every possible 2-dominating set and to boundary and internal blocks: an unselected inserted vertex forces both path endpoints selected. The original-vertex subset cannot be empty because $a_i$ has no external neighbors. A nonempty induced subgraph of the auxiliary path has at most $|S|-1$ edges, forcing at least four selections per block. The leaf is mandatory. An explicit witness gives equality.
- The three disjoint matching edges per block and alternating edges of the remaining path realize $\lfloor(7r+1)/2\rfloor$, the universal matching upper bound by graph order.
- Degree-two vertices form an independent set; triangle-freeness makes local independence equal to degree. The unique degree-one vertex is the unique minimizer. Thus the two correction terms are 0 and 1.
- Subtracting the right side yields $r-\lfloor(r+1)/2\rfloor=\lfloor r/2\rfloor$. At $r=1$ the difference is zero; every $r\ge2$ has positive difference. This proves an unbounded additive gap.

The 15 adjacency rows were extracted from the original PDF and agreed exactly with the archived CSV, embedded Python matrix, both Lean neighbor tables, and edge set from an independently written construction. The matrix has a zero diagonal, is symmetric, and has 40 ones. Independent exhaustive enumeration of all $2^{15}$ subsets reproduced the archived histogram. The reported 9-vertex dominating set and 7-edge matching were checked; a different 7-edge maximum matching in the original Python output is equally valid (uses the joining edge instead of the leaf edge).

## 3. Original attachments and corrections

The three supplied files, listed with SHA-256 for traceability (not redistributed here):

| Original input | SHA-256 |
| --- | --- |
| `WOWII-394-研究报告.pdf` | `ccfb9332d6627a28d915f859fdcb14f0f9ad623c9bf2f83040a221bd6b38e21d` |
| `WOWII-394-复核材料.zip` | `b065783e006eca8c28c66858bf668d33999edafe8c23abeae934c769a91a14ce` |
| `WOWII-394-Lean4-内核验证补件.zip` | `046fb93605af3e9eb21efdb3d771e0b85279e247755cb4f530384af808447000` |

The archived review-file checksums (eight entries) matched. The original Python verifier was rerun and reproduced its archived numerical output. Both Lean sources and their supplied logs were inspected; the two original Lean sources were retained unchanged and independently rerun with the official Lean 4.19.0 distribution. The supplemental sanity-check file is new. The individual component documentation distinguishes the original logs from new verification logs.

The original report's page 2 displays a broken closing-floor glyph in the main theorem. Its Markdown counterpart gives the correct quantity, which is re-typeset in the English manuscript. The revision also normalizes all cardinality bars and brackets, makes the $r=1$ equality case explicit, specifies open neighborhoods and unordered edges, and updates the verification discussion to cover both the original `native_decide` certificate and the supplemental kernel-reduction certificate. The graph construction and core all-$r$ combinatorial proof required no mathematical change.

The revised LaTeX source was compiled with Tectonic 0.17.0 into the four-page PDF included in this package. All four pages were rendered and visually checked; its 15 printed adjacency rows were extracted again and matched the CSV. The final package has its own SHA-256 manifest.

## 4. Limits

- The Python checks and Lean certificates do not establish the infinite-family theorem by exhaustive enumeration/formalization. The general theorem is proved separately by the combinatorial argument.
- The Lean files use standalone definitions. No equivalence lemma to the upstream Mathlib/ Formal Conjectures definitions or direct formal refutation of that declaration is included.
- The preferred finite Lean theorem reports dependencies `propext` and `Quot.sound`. It is not accurate to call every Lean theorem axiom-free. The legacy `native_decide` theorem depends on `Lean.ofReduceBool`.
- The related matching-number bound for graphs of minimum degree at least three is correct; see DeLaViña et al., [Corollary 4 of Bounds on the k-domination number of a graph](https://doi.org/10.1016/j.aml.2011.01.013). Its minimum-degree condition excludes this family.
- A targeted search of the official register, the linked Formal Conjectures PR, and public resources did not establish priority or the nonexistence of earlier solutions. This package does not claim an exhaustive novelty search, a minimum-order counterexample, peer review, or formal acceptance by the original maintainers.
