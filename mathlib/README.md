# Experimental Formal Conjectures bridge

Status: draft source, not yet compiled or accepted upstream.

The proposed declaration is in
[PR #9281](https://github.com/google-deepmind/formal-conjectures/pull/9281),
at fork commit d688c5f4847c89d25c2415fbc05ba7e3eab68222.
The inspected PR is open and uses Lean 4.33.1, not the standalone
certificate's 4.19.0.

`WOW394Bridge.lean` expresses the same adjacency table as a Mathlib
`SimpleGraph (Fin 15)`, and attempts to verify the actual upstream
`IsKDominating` and `kDominationNumber` definitions plus the internal-edge
term. Its exhaustive lower-bound check uses native_decide and is an
experimental computational check, not a kernel-only bridge. The original
pure certificate remains the preferred standalone result.

## Try the draft

From the root of this repository, with git and elan installed:

```sh
root="$(pwd)"
git clone https://github.com/boraberk/formal-conjectures.git /tmp/wow394-upstream
cd /tmp/wow394-upstream
git checkout d688c5f4847c89d25c2415fbc05ba7e3eab68222
lake exe cache get
lake build FormalConjecturesForMathlib.Combinatorics.SimpleGraph.Domination FormalConjecturesForMathlib.Combinatorics.SimpleGraph.Independence
lake env lean "$root/mathlib/WOW394Bridge.lean"
```

The separate experimental Actions workflow can also run this check. Do not
treat this as successful until a run exits zero and its axiom reports have
been inspected.

## Remaining proof obligations

1. Check the graph construction and finite cardinalities under the pinned toolchain.
2. Replace native enumeration with a proof for arbitrary Finsets using the
   original seven-vertex block lemma and degree-one leaf.
3. Prove connectivity using explicit walks or a finite reachability lemma.
4. Prove matchingNumber <= 7 using upstream matching_card_bound, taking care
   of the real-valued supremum over subgraphs.
5. Prove indepNeighborsCard equals degree for this triangle-free graph,
   then prove that the minimum-local-independence set is {14}.
6. Combine these inequalities into an existential negation of the proposed
   universal theorem, using its exact real-valued RHS. Audit axioms and do
   not import or invoke the conjecture's sorry-backed theorem.
7. Only after a successful compile and independent review, contact upstream.
