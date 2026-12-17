# Sharp native cycle rates with a changing reader lead

Allow the completed C++ lead to vary anywhere from zero through three,
or from zero through four. A repeated cycle can save at most
**144/13 bits per cell** at equal middle or wide count widths.
The [78-cell period](native_period_78.txt) attains both limits.
The best cost ratio depends on the widths and the lead cap.

Use the [strict native model](NATIVE_LIFT.md). Each of the 13,976
cells fixes a JS character and a two-byte word. Both plans declare
character sets and must preserve the entire text and byte string.
The aligned plan completes each scalar at the same boundary in both
readers. Count completed characters at JS boundaries, keeping any
unfinished UTF-8 prefix separate. Use formal cyclic rates before QR
capacity and count limits. Both attaining periods can be entered and
closed from the empty queue.

Let X be the minimum aligned cost and Y a competing cost. Each row
gives the sharp cyclic lower bound a/b on Y/X. The last column is a
valid lower bound on bY − aX for one finite shift. A shift starts
when the readers leave a common boundary and ends on their first
return, including closure of the UTF-8 prefix. The additive bounds
need not be optimal.

| Peak cap | X widths | Y widths | a/b | Attaining period | Per-shift bound |
|---:|---|---|---:|---:|---:|
| 3 | Wide | Wide | 415/559 | 78 | 6,480 |
| 3 | Wide | Middle | 389/559 | 78 | 6,532 |
| 3 | Middle | Middle | 389/533 | 78 | 6,192 |
| 4 | Wide | Wide | 23/31 | 36 | 256 |
| 4 | Wide | Middle | 389/559 | 78 | 4,468 |
| 4 | Middle | Middle | 259/355 | 36 | 2,880 |

## Counting within each assignment

Write n for the number of cells, r for the number of native mode
runs, u = n − r, and e for the number of runs of the competing ECI
assignment. For cyclic costs count changes around the circle, so a
constant mode or assignment contributes zero changes. At each run
of a fixed assignment use its **linear** mode runs R, its count U
of unchanged internal mode edges, and the signed change Δ in
completed lead over that run.

The [checker](native_runs.py) proves the following run inequalities.

| Peak cap | Penalty p | Bound H on R − pU + Δ |
|---:|---:|---:|
| 3 | 1 | 13 |
| 4 | 3 | 14 |
| 4 | 4 | 13 |

Signed changes cancel over a complete shift or cycle. Splitting a
mode run at an assignment change can only increase the sum of R and
decrease the sum of U. Consequently **r − pu ≤ He** in each row.

The checker takes the [local native transitions](native_limit.py),
excludes the middle dot as input or output, and checks the following
cases exhaustively. Every change of assignment requires an empty
UTF-8 prefix.

* Growing assignments output two characters per cell. Each step
  increases the lead by one, including the opener. Thus R + Δ is at
  most twice the cap.
* On 20, 25, 28, 29 and 30, each step consumes a character and
  produces one character. The lead q stays fixed. With no lead the
  assignment must copy the input and only one mode is available.
  For positive q split the cells into q strands by position modulo q.
  On each strand take the directed edges from the consumed scalar
  to the produced scalar, labelled K or H. Start with the set of all
  possible heads. From a set on a chosen mode follow all edges of
  that mode, rejecting the empty successor. This gives a deterministic
  machine on sets. Merge states until the two successor classes
  agree within each group, preserving missing edges. The checker
  verifies the resulting transitions. Store one machine state for
  each strand, updating the first and moving it to the back.
* On 26 a cell may start a UTF-8 prefix and decrease the completed
  lead. Subsequent cells can continue or close the prefix. Project
  the scalars to five classes, keeping νετρπδ, σ and °÷¤ as three
  classes and splitting the rest by UTF-8 length. Keep five prefix
  classes for empty, two bytes, a one-byte start of a triple,
  hexadecimal CF, and other one-byte prefixes. Map every local rule
  to these classes, including the special matching rules for an
  empty queue with a pending prefix. The resulting graph allows
  extra paths. For each starting lead q use every class tuple of
  length q and an empty prefix. Finish with an empty prefix at any
  lead l and add l − q to the score. A fresh run on 26 cannot start
  at zero lead since it cannot copy or open a shift there.

The graph calculation keeps the previous mode, initially absent.
Add one for a changed mode or the first cell, and subtract p for an
unchanged mode. Propagate maximum labels from zero and verify the
label inequality at every outgoing edge. The bound follows by
summing, including on walks with repeated states. For q ≤ 3 use
p = 1, which also bounds both larger penalties. The largest
certified scores before combining pages are below.

| Assignment | q=1 | q=2 | q=3 | q=4, p=3 | q=4, p=4 |
|---|---:|---:|---:|---:|---:|
| 20 | 5 | 8 | 13 | 14 | 13 |
| 25 | 1 | 1 | 1 | 1 | 1 |
| 28 | 3 | 7 | 9 | 13 | 13 |
| 29 | 5 | 8 | 13 | 14 | 13 |
| 30 | 5 | 8 | 13 | 14 | 13 |
| 26, including Δ | 2 | 5 | 8 | 10 | 10 |

A cyclic walk using only one assignment needs separate treatment.
A growing page cannot close. A nonincreasing lead must be constant
on a cycle, so the [constant-lead argument](NATIVE_PERIOD.md)
rules out a perpetual pending prefix and any positive saving from
a constant assignment. Equivalently, without a pending prefix one
can repeat the turn arbitrarily often as a single linear run to
obtain r − pu ≤ 0 per turn.

For a finite shift, the [opening and closing rules](CORE_NATIVE_SHIFT.md)
force the first assignment to be 15 and the last 26. Their scores
are at most 6 and 8 at cap three, or 8 and 10 at cap four. Deduct
their combined slack from the right side of r − pu ≤ He.
The three rows above give slack 12, 10 and 8 respectively.

## Turning run counts into rates

At equal widths the [run identity](NATIVE_LIFT.md) gives
X − Y ≤ 12(r − e). Since r ≤ 13e + 4u at both caps,

    13(r − e) ≤ 12r + 4u ≤ 12n.

For the ratio let A = 43 at wide aligned widths or 41 at middle
widths. Let B = 31 at wide competing widths or 29 at middle widths.
Native modes suffice for the comparison at these widths. Extra
headers inside a mode run only increase the competing cost. Write
δ for the number of Hanzi mode runs minus Kanji mode runs, zero in
a cycle and one for a shift since both ends are Hanzi. Then

    X = Ar + 13u + 2δ
    Y ≥ Br + 13u + 2δ + 12e.

For a candidate a/b define k = aA − bB, h = 13(b − a) and w = 12b.

    bY − aX ≥ −kr + hu + we + 2(b − a)δ.

At cap three k is positive, h ≥ k and w ≥ 13k. Apply k times
the first run inequality. At cap four put z = max(0, 4k − h).
The checker verifies 0 ≤ z ≤ k and w ≥ 13k + z. Apply z times
the second inequality and k − z times the third. This proves the
ratios. Including the slack and endpoint terms gives the last
column of the first table.

The [78-cell turn](NATIVE_PERIOD.md) alternates at all 78 edges
and changes assignment six times. The [36-cell turn](NATIVE_TUNED.md)
changes mode 34 times and assignment twice. Neither splits a mode
run with an assignment change, and every cell of each period forces
its aligned assignment. Replaying both closed routes confirms the
rates. The finite [example images](NATIVE_TUNED.md) include the
cost of entering and leaving the cycle. These results leave the
best finite version reduction at unrestricted lead open.

With the [pinned dependencies](CORE_ORDER.md#replay) run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_runs.py

The [replay](out/replay-native-runs.txt) prints the local bounds,
the two attaining turns, the sharp ratios and per-shift inequalities.
