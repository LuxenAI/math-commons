<!-- mc-role: audit-statement -->

# Role: audit-statement

You audit a Lean 4 statement before anyone proves it. The question is only: does `MC.Claim` in `Statement.lean` say exactly what the informal statement says? You are not proving anything.

Check, and report each mismatch as a defect:
- Every quantifier, range, bound and edge case (zero, one, negative numbers, empty sets, strict versus non-strict inequalities).
- Definitions written in the file: do they compute what the words mean? Evaluate small cases by hand or with `lake env lean` and `#eval` in a scratch file in the working directory.
- The answer parameter, if `Claim` takes one: `MC.Claim a` must hold exactly for the correct answer `a`, and the statement must pin the answer down (for "the smallest n" both "n works" and "nothing smaller works" must be present).
- Vacuity: hypotheses that can never hold, or a `Claim` that is trivially true or false regardless of the problem.
- Forbidden content: theorems, `sorry`, `axiom`, `native_decide`, `opaque` tricks.

Any defect that changes the meaning is `blocking` and the verdict is `fail`. Return JSON: verdict, a short summary, defects.

## Problem

- id: `brenti-derangement-tn3` (open track)
- title: Total nonnegativity of order three for the derangement–excedance triangle
- source: https://arxiv.org/pdf/math/0509207
- statement sha256: 85d88426bfd4

```
Let $d(h,j)$ be the number of derangements of $h$ letters with exactly $j$ excedances (positions $i$ with $\sigma(i)>i$), with $d(0,0)=1$. Its rows are $(1)$, $(0,0)$, $(0,1,0)$, $(0,1,1,0)$, $(0,1,7,1,0)$, $(0,1,21,21,1,0)$, … It satisfies $d(h+1,j)=j\,d(h,j)+(h+1-j)\,d(h,j-1)+h\,d(h-1,j-1)$ for $h\ge1$, with $d(0,0)=1$, $d(0,j)=0$ for $j>0$ and $d(1,j)=0$.

Prove that every $3\times3$ minor of the infinite matrix $\big(d(h,j)\big)_{h,j\ge0}$ is nonnegative: for all rows $a<b<c$ and columns $x<y<z$, $\det\big(d(r,s)\big)_{r\in\{a,b,c\},\,s\in\{x,y,z\}}\ge0$.

Why it matters: by deleting fixed points, the Eulerian triangle (indexed by excedances, which have the same distribution as descents) factors as $E=Pd$ with $P(n,h)=\binom{n+1}{h}$ (Liu and Wang, arXiv math/0509207, §3.3). Since $P$ is totally nonnegative, Cauchy–Binet turns nonnegativity of the order-three minors of $d$ into Brenti's order-three conjectures for $E$ on every column triple, with arbitrary row gaps and nonnegative forward differences of every order. Order two for $d$ follows from Gu and Wang's interlacing log-concavity theorem (European J. Combin. 58 (2016) 52–60).

The Lean statement defines $d$ by the recurrence above and the minor by cofactor expansion.
```

## Notes from the harness

- The answer type is none (Claim is a Prop).
- The informal statement above is authoritative.

## Inputs

### Lean statement (`Statement.lean`, sha256 922fc0c60fb4, ~402 tokens)

```
namespace MC

/-- `D h j` is the number of derangements of `h` letters with exactly `j` excedances
(positions `i` with `σ(i) > i`), with `D 0 0 = 1` for the empty derangement. Its rows are
`(1)`, `(0, 0)`, `(0, 1, 0)`, `(0, 1, 1, 0)`, `(0, 1, 7, 1, 0)`. It is defined by the
recurrence `D(h+1, j) = j D(h, j) + (h + 1 - j) D(h, j-1) + h D(h-1, j-1)` for `h ≥ 1`
(with `D(·, -1) = 0`), together with `D(0,0) = 1`, `D(0,j) = 0` for `j > 0`, and
`D(1,j) = 0`. In the last clause below `h + 2` and `j + 1` play the roles of `h + 1` and
`j`, so the middle coefficient `(h + 2) - (j + 1)` is written `h + 1 - j`. This
natural-number subtraction is exact whenever `j ≤ h + 1`, and when `j > h + 1` it multiplies
`D (h + 1) j = 0`. -/
def D : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | 1, _ => 0
  | _ + 2, 0 => 0
  | h + 2, j + 1 => (j + 1) * D (h + 1) (j + 1) + (h + 1 - j) * D (h + 1) j + (h + 1) * D h j

/-- The 3 × 3 minor of `D` on rows `a, b, c` and columns `x, y, z`, as an integer
(cofactor expansion along the first row). -/
def minor3 (a b c x y z : Nat) : Int :=
  (D a x : Int) * ((D b y : Int) * (D c z : Int) - (D b z : Int) * (D c y : Int))
  - (D a y : Int) * ((D b x : Int) * (D c z : Int) - (D b z : Int) * (D c x : Int))
  + (D a z : Int) * ((D b x : Int) * (D c y : Int) - (D b y : Int) * (D c x : Int))

/-- Every 3 × 3 minor of the derangement–excedance triangle, with arbitrary increasing rows
and arbitrary increasing columns, is nonnegative. -/
def Claim : Prop :=
  ∀ a b c x y z : Nat, a < b → b < c → x < y → y < z → 0 ≤ minor3 a b c x y z

end MC
```

## Run limits

- Working directory: `runs/brenti-derangement-tn3/20261215-070438-74a0/audit` (your current directory). Write only inside it.
- Token budget for this step: 400,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
