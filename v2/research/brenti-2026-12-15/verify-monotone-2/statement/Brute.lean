open MC

def insertAll (x : Nat) : List Nat → List (List Nat)
  | [] => [[x]]
  | a :: t => (x :: a :: t) :: (insertAll x t).map (a :: ·)

-- all permutations of [0, ..., m-1]
def permsN : Nat → List (List Nat)
  | 0 => [[]]
  | m + 1 => (permsN m).flatMap (insertAll m)

def descents : List Nat → Nat
  | a :: b :: t => (if a > b then 1 else 0) + descents (b :: t)
  | _ => 0

def bruteE (n k : Nat) : Nat :=
  ((permsN (n+1)).filter (fun p => descents p == k)).length

#eval (List.range 9).map (fun m => (permsN m).length)
#eval (List.range 8).all (fun n => (List.range 10).all (fun k => bruteE n k == E n k))
#eval (List.range 8).map (fun n => (List.range 10).map (fun k => bruteE n k))
#print axioms bruteE
