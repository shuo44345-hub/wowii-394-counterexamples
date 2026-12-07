# Lean 4 certificates: finite graph only

## Toolchain and files

Use **Lean 4.19.0** from the official [Lean release](https://github.com/leanprover/lean4/releases/tag/v4.19.0). The `lean-toolchain` file pins this version for [elan](https://github.com/leanprover/elan). No Mathlib or external dependency is needed.

The vertex order in both supplied certificates is
`a1 b1 c1 d1 x1 w1 z1 a2 b2 c2 d2 x2 w2 z2 y`.

- `Counterexample394Pure.lean` (preferred): standalone finite certificate supplied in the kernel-validation archive, unchanged. It uses a Boolean membership predicate `D : Nat → Bool` on the 15 vertices, with `isTwoDom D` stating that each vertex outside the set has at least two neighbors in it. `universal_lower` proves the lower bound 9 for every such predicate using two instances of the seven-vertex lemma `block_bound` and the leaf condition. `upper_witness` exhibits a set of size 9. The other exact counts are closed computations discharged with ordinary `decide`. `no_dominating_set_under_bound` formally excludes a 2-dominating set of size at most the computed right-hand side (8).
- `Counterexample394.lean` (legacy/computational): unchanged source from the review archive. It enumerates subsets for the 2-domination minimum, evaluates the other finite graph invariants, and proves the numerical refutation `explicit_refutation` using `native_decide` for closed computations. This mechanism trusts the native evaluator/compiler; its output is not kernel-only.
- `SanityChecks.lean`: additional checks, importing the two local certificates. It compares their adjacency tables on `Fin 15`, verifies all neighbor rows have distinct entries within the vertex set, verifies triangle-freeness, and checks the number of edges, all vertex degrees, local independence values and minimum local independence.
- `supplied-logs/`: log files from the original attachments, kept unchanged.
- [`reproduction/lean-4.19.0-windows.log`](reproduction/lean-4.19.0-windows.log): an independent rerun on 2026-12-07 (Asia/Shanghai), recording the version, command lines, outputs and exit codes. All three files checked successfully; both original axiom reports reproduce exactly (ignoring line-ending differences), and all seven new sanity-check theorems have no axioms.

## Reproduce

Install elan, then run from this directory:

```sh
elan toolchain install leanprover/lean4:v4.19.0
lean --version
lean Counterexample394Pure.lean
lean Counterexample394.lean
```

For the additional checks, first compile the two certificates to local importable artifacts and include the current directory on the Lean module search path. On macOS/Linux, for example:

```sh
lean -o Counterexample394Pure.olean Counterexample394Pure.lean
lean -o Counterexample394.olean Counterexample394.lean
LEAN_PATH=. lean SanityChecks.lean
```

PowerShell equivalent (for the additional checks):

```powershell
lean -o Counterexample394Pure.olean Counterexample394Pure.lean
lean -o Counterexample394.olean Counterexample394.lean
$env:LEAN_PATH = (Get-Location).Path
lean SanityChecks.lean
```

All runs should exit with code zero. The axiom reports from the supplied files are:

| Theorem | Axioms reported in supplied log |
|---|---|
| `WOW394Pure.no_dominating_set_under_bound` | `propext`, `Quot.sound` |
| `WOW394Pure.upper_witness` | None |
| `WOW394Pure.premises` | None |
| `WOW394.explicit_refutation` | `Lean.ofReduceBool` |
| `WOW394.premises` | `Lean.ofReduceBool` |

Here `propext` and `Quot.sound` are standard Lean axioms. Neither of the two supplied sources introduces any new axioms or uses `sorry`. The preferred certificate does not use `native_decide`; the legacy version does.

## Scope

The preferred certificate proves lower and upper bounds on the size of a 2-dominating set in its own explicit finite model. Its matching, degree-two-edge, and local-independence values use the stated computational definitions on a concrete adjacency table. The matching recursion branches on taking or skipping each edge; the local independence computation enumerates all subsets of a vertex's neighbor list. The original `premises` theorem checks loop-freeness, symmetry, reachability from 0 after 15 expansions, and vertex count. These are explicit list-model checks, not theorems about Mathlib's `SimpleGraph` API. The paper supplies their graph-theoretic interpretation and arguments.

No file here formalizes the family `G_r` for arbitrary `r`. No file imports, proves a correspondence with, or refutes the upstream Formal Conjectures/Mathlib declaration. The full infinite-family result is the separate combinatorial proof in the manuscript. A standalone counterexample in Lean is not itself a formally verified refutation of every separately encoded statement of the conjecture.
