import Std

/-!
Finite computational certificate for WOWII 394. Lean 4; no mathlib dependencies.
Vertex order: a1 b1 c1 d1 x_ab1 x_bc1 x_cd1 a2 b2 c2 d2 x_ab2 x_bc2 x_cd2 y.
No use of the conjecture itself. The theorem concerns explicit finite-list
definitions, not the separate FormalConjectures repository's SimpleGraph API.
The closed computations use native_decide, a compiler-trusting proof mechanism.
Run: lean Counterexample394.lean
-/
namespace WOW394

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

def twoDominates (s : List Nat) : Bool := vertices.all fun v =>
  s.contains v || decide (2 ≤ ((neighbors v).filter fun w => s.contains w).length)

def gammaTwo : Nat := (subsets vertices).foldl
  (fun best s => if twoDominates s then min best s.length else best) 16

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

theorem premises : simpleGraphCheck = true ∧ reach 15 = vertices ∧ vertices.length = 15 := by
  native_decide
theorem gamma_eq : gammaTwo = 9 := by native_decide
theorem match_eq : matchingNumber = 7 := by native_decide
theorem degreeTwo_eq : degreeTwo = [4,5,6,11,12,13] := by native_decide
theorem edges_eq : internalEdges = 0 := by native_decide
theorem minimizers_eq : minimizers = [14] := by native_decide
theorem explicit_refutation : ¬ gammaTwo ≤ matchingNumber + internalEdges + minimizers.length := by
  rw [gamma_eq, match_eq, edges_eq, minimizers_eq]
  decide

#print axioms explicit_refutation
#print axioms premises
end WOW394
