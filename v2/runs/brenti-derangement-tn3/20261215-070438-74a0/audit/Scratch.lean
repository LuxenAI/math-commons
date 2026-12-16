namespace MC
def D : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | 1, _ => 0
  | _ + 2, 0 => 0
  | h + 2, j + 1 => (j + 1) * D (h + 1) (j + 1) + (h + 1 - j) * D (h + 1) j + (h + 1) * D h j
def minor3 (a b c x y z : Nat) : Int :=
  (D a x : Int) * ((D b y : Int) * (D c z : Int) - (D b z : Int) * (D c y : Int))
  - (D a y : Int) * ((D b x : Int) * (D c z : Int) - (D b z : Int) * (D c x : Int))
  + (D a z : Int) * ((D b x : Int) * (D c y : Int) - (D b y : Int) * (D c x : Int))
#eval (List.range 9).map fun h => (List.range (h+2)).map fun j => D h j
#eval minor3 0 1 2 0 1 2
#eval minor3 2 3 4 1 2 3
#eval Id.run do
  let mut m : Int := 1000000
  for a in List.range 9 do for b in List.range 9 do for c in List.range 9 do
    if a<b && b<c then
      for x in List.range 9 do for y in List.range 9 do for z in List.range 9 do
        if x<y && y<z then
          let v := minor3 a b c x y z
          if v < m then m := v
  return m
end MC
