import FormalConjecturesForMathlib.Combinatorics.SimpleGraph.Domination
import FormalConjecturesForMathlib.Combinatorics.SimpleGraph.Independence

/-! Experimental bridge to the exact definitions in PR #9281.
This draft has not yet been compiled. No use of the conjecture theorem.
The exhaustive check below trusts native computation; a pure bridge is pending. -/
namespace WOW394Bridge

open SimpleGraph
set_option maxRecDepth 32000
set_option maxHeartbeats 0

def neighbors : Nat → List Nat
  | 0 => [2,3,4]
  | 1 => [3,4,5,8,14]
  | 2 => [0,5,6]
  | 3 => [0,1,6]
  | 4 => [0,1]
  | 5 => [1,2]
  | 6 => [2,3]
  | 7 => [9,10,11]
  | 8 => [1,10,11,12]
  | 9 => [7,12,13]
  | 10 => [7,8,13]
  | 11 => [7,8]
  | 12 => [8,9]
  | 13 => [9,10]
  | 14 => [1]
  | _ => []

def adj (u v : Fin 15) : Prop := (neighbors u.val).contains v.val = true

instance : DecidableRel adj := fun u v =>
  inferInstanceAs (Decidable ((neighbors u.val).contains v.val = true))

theorem adjSymm : ∀ u v : Fin 15, adj u v → adj v u := by decide
theorem adjLoopless : ∀ u : Fin 15, ¬ adj u u := by decide

def graph : SimpleGraph (Fin 15) where
  Adj := adj
  symm := ⟨fun u v h => adjSymm u v h⟩
  loopless := ⟨adjLoopless⟩

instance : DecidableRel graph.Adj := fun u v =>
  inferInstanceAs (Decidable (adj u v))

def witness : Finset (Fin 15) := {0,1,2,3,7,8,9,10,14}

theorem witnessCard : witness.card = 9 := by decide
theorem witnessDom : graph.IsKDominating 2 witness := by decide

-- Experimental computational bound on the exact upstream predicate.
theorem domLower : ∀ D : Finset (Fin 15),
    graph.IsKDominating 2 D → 9 ≤ D.card := by
  native_decide

theorem domNumber : graph.kDominationNumber 2 = 9 := by
  apply le_antisymm
  · exact witnessCard ▸
      SimpleGraph.kDominationNumber_le_of_isKDominating graph witnessDom
  · unfold SimpleGraph.kDominationNumber
    have hne : {n : ℕ | ∃ D : Finset (Fin 15),
        graph.IsKDominating 2 D ∧ D.card = n}.Nonempty :=
      ⟨9, witness, witnessDom, witnessCard⟩
    obtain ⟨D, hD, hcard⟩ := Nat.sInf_mem hne
    rw [← hcard]
    exact domLower D hD

def degreeTwo : Finset (Fin 15) := Finset.univ.filter fun v => graph.degree v = 2

theorem degreeTwoSet : degreeTwo = {4,5,6,11,12,13} := by decide
theorem internalEdgesZero : (internalEdges graph degreeTwo).card = 0 := by decide

#print axioms domNumber
#print axioms internalEdgesZero

end WOW394Bridge
