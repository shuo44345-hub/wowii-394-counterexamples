import Counterexample394
import Counterexample394Pure

/-!
Additional graph-model checks for the two supplied standalone certificates.
These are not a port to Mathlib. The equality of the two concrete adjacency
tables and their well-formedness are verified directly.
-/
namespace WOW394Checks
open WOW394Pure
set_option maxRecDepth 32000
set_option maxHeartbeats 0

def rowsWellFormed : Bool :=
  vertices.all fun v =>
    (neighbors v).all (fun w => vertices.contains w) &&
    ((neighbors v).eraseDups.length == (neighbors v).length)

def triangleFreeCheck : Bool :=
  vertices.all fun v => (neighbors v).all fun u =>
    (neighbors v).all fun w => !(neighbors u).contains w

theorem same_adjacency : ∀ v : Fin 15,
    WOW394.neighbors v.val = WOW394Pure.neighbors v.val := by decide

theorem valid_rows : rowsWellFormed = true := by decide
theorem triangle_free : triangleFreeCheck = true := by decide
theorem edge_count : edges.length = 20 := by decide
theorem local_values : vertices.map localIndep = [3,5,3,3,2,2,2,3,4,3,3,2,2,2,1] := by decide
theorem degrees : vertices.map (fun v => (neighbors v).length) = [3,5,3,3,2,2,2,3,4,3,3,2,2,2,1] := by decide
theorem minimum_local : minimumLocal = 1 := by decide

#print axioms same_adjacency
#print axioms valid_rows
#print axioms triangle_free
#print axioms edge_count
#print axioms local_values
#print axioms degrees
#print axioms minimum_local

end WOW394Checks
