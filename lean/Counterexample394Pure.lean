import Std

/-!
A kernel-reduced, semantics-first certificate for WOWII 394 at G_2.
D is an arbitrary membership predicate. Every vertex 0,...,14 occurs once.
The graph constraints are read from the adjacency rows below; no native_decide,
external SAT oracle, new axioms, or unproved placeholders are used.
This is a standalone finite model, not a port into FormalConjectures/Mathlib.
-/
namespace WOW394Pure
set_option maxRecDepth 32000
set_option maxHeartbeats 0

def vertices : List Nat := List.range 15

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

def simpleGraphCheck : Bool := vertices.all fun i =>
  !(neighbors i).contains i &&
  vertices.all fun j => ((neighbors i).contains j == (neighbors j).contains i)

def grow (s : List Nat) := vertices.filter fun i =>
  s.contains i || (neighbors i).any fun j => s.contains j

def reach : Nat → List Nat
  | 0 => [0]
  | n+1 => grow (reach n)

def subsets : List Nat → List (List Nat)
  | [] => [[]]
  | v :: rest =>
    let L := subsets rest
    L ++ L.map (v :: ·)

def edges : List (Nat × Nat) :=
  vertices.flatMap fun v => ((neighbors v).filter fun w => decide (v < w)).map fun w => (v,w)

-- For each edge: skip it, or take it when both endpoints are unused.
def maxMatching : List (Nat × Nat) → List Nat → Nat
  | [], _ => 0
  | (u,v)::rest, used =>
    let skip := maxMatching rest used
    if used.contains u || used.contains v then skip
    else max skip (1 + maxMatching rest (u::v::used))

def matchingNumber := maxMatching edges []
def degreeTwo := vertices.filter fun i => (neighbors i).length == 2
def internalEdges := (edges.filter fun e => degreeTwo.contains e.1 && degreeTwo.contains e.2).length
def independent (s : List Nat) := s.all fun i =>
  s.all fun j => !(neighbors i).contains j
def localIndep (i : Nat) := (subsets (neighbors i)).foldl
  (fun best s => if independent s then max best s.length else best) 0
def minimumLocal := (vertices.map localIndep).foldl min 16
def minimizers := vertices.filter fun i => localIndep i == minimumLocal


def bit (b : Bool) := if b then 1 else 0
def wt : List Bool → Nat
  | [] => 0
  | b::bs => bit b + wt bs

def sizeOfSet (D : Nat → Bool) := wt (vertices.map D)
def isTwoDom (D : Nat → Bool) : Prop := ∀ v : Fin 15,
  D v.val = true ∨ 2 ≤ wt ((neighbors v.val).map D)

-- A block needs four vertices regardless of how the other block is chosen.
-- Only the conditions for a and the three subdividers x,w,z are needed.
theorem block_bound (a b c d x w z : Bool) :
    (a = true ∨ 2 ≤ wt [c,d,x]) →
    (x = true ∨ 2 ≤ wt [a,b]) →
    (w = true ∨ 2 ≤ wt [b,c]) →
    (z = true ∨ 2 ≤ wt [c,d]) → 4 ≤ wt [a,b,c,d,x,w,z] := by
  cases a <;> cases b <;> cases c <;> cases d <;> cases x <;>
    cases w <;> cases z <;> decide

theorem leaf_forced (a b : Bool) :
    (a = true ∨ 2 ≤ wt [b]) → bit a = 1 := by
  cases a <;> cases b <;> decide

theorem universal_lower (D : Nat → Bool) (h : isTwoDom D) : 9 ≤ sizeOfSet D := by
  have h₁ := block_bound (D 0) (D 1) (D 2) (D 3) (D 4) (D 5) (D 6)
    (h 0) (h 4) (h 5) (h 6)
  have h₂ := block_bound (D 7) (D 8) (D 9) (D 10) (D 11) (D 12) (D 13)
    (h 7) (h 11) (h 12) (h 13)
  have hy := leaf_forced (D 14) (D 1) (h 14)
  have splitSize : sizeOfSet D =
      wt [D 0,D 1,D 2,D 3,D 4,D 5,D 6] +
      wt [D 7,D 8,D 9,D 10,D 11,D 12,D 13] + bit (D 14) := by
    change wt [D 0,D 1,D 2,D 3,D 4,D 5,D 6,D 7,D 8,D 9,D 10,D 11,D 12,D 13,D 14] = _
    simp [wt, Nat.add_assoc]
  omega

def nineWitness (v : Nat) : Bool := [0,1,2,3,7,8,9,10,14].contains v

theorem upper_witness : isTwoDom nineWitness ∧ sizeOfSet nineWitness = 9 := by
  unfold isTwoDom
  decide

theorem premises : simpleGraphCheck = true ∧ reach 15 = vertices ∧ vertices.length = 15 := by decide
theorem match_eq : matchingNumber = 7 := by decide
theorem degreeTwo_eq : degreeTwo = [4,5,6,11,12,13] := by decide
theorem edges_eq : internalEdges = 0 := by decide
theorem minimizers_eq : minimizers = [14] := by decide

theorem no_dominating_set_under_bound :
    ¬ ∃ D : Nat → Bool, isTwoDom D ∧
      sizeOfSet D ≤ matchingNumber + internalEdges + minimizers.length := by
  rintro ⟨D,hD,h⟩
  have lower := universal_lower D hD
  rw [match_eq, edges_eq, minimizers_eq] at h
  change sizeOfSet D ≤ 8 at h
  omega

#print axioms no_dominating_set_under_bound
#print axioms upper_witness
#print axioms premises
end WOW394Pure
