# Version 10-H requires at least 336 expanded bits

For the [two encoder grammars](README.md) consider a fixed nonempty text
and prescribed raw bytes with minimum base version 10 at correction H.
Its minimum expanded price is at least **336 bits**. The [354-bit
example](VER10.md) gives an upper bound for the minimum across inputs.
Both prices require at least version 5. The new information concerns
the bits within that version.

## Starting range

Use X, Z, G, Y as in [the pressure bound](PRESSURE.md). Here X ≥ 801,
Z ≤ 976, G ≥ 808 and 4X−3Z ≥ 276. At Y ≤ 335 the copyable bound
X ≤ 8Y/5 and the implicit bound 4Y−X ≥ 704 both fail. In the declared
incompatible case 50Y ≥ 11×808 + 6×276 + 5642 = 16186. The remaining
score at Y = 335 is at most 564. No neutral segment or missing header
fits. The [profile identities](NARROW_L.md) give the following cases.

| Y | 324 | 325 | 326 | 327 | 328 | 329 | 330 | 331 | 332 | 333 | 334 | 335 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Profiles | 2 | 11 | 31 | 39 | 57 | 123 | 129 | 171 | 238 | 357 | 468 | 563 |

All 2,189 cases have b > t. Apply the [M and Q header classification](NARROW_MORE.md).
Use the two-mark inequality when the exit must be a declared singleton
page and J = 76, and the specialized GB search when such a page is
required and J is 80 or 92. For every other surviving case we test the
whole retained interval in both directions. H can have just one native
cell, so the four-cell prefix argument is unnecessary here.

The full search also checks a congruence. Each future header costs
12 or 16 bits, and only Hanzi costs 16. With R bits left the number of
future Hanzi segments is congruent to R/4 modulo 3. Before seeing the
exceptional dot, at least one such segment is still needed unless we
are already inside the shared segment. Each one needs a native cell.

## Completing the endpoints

Four relaxed searches admitted an apparent solution, all with J = 100.
Here the [header count](NARROW_MORE.md) forces a Byte start on 26,
28 or 29. For a terminal on a single-byte page, including a reverse
unmarked Latin-1 ending, both boundary segments are Byte. All h native
cells must occur in the interval because no header can be missing.

Let the interval have m non-ASCII Byte scalars, e excess Byte bytes and
v saved greedy openings, including any join on its closing step. Then

    b − m ≤ (t − e) + (u − v) + 1.

Indeed, every omitted non-ASCII scalar at the start uses at least
two bytes, so at most t−e can precede the interval. A strict crossing
at the other end is impossible. Each remaining expanded word is one
byte and every base word needs at least one, so a base lead could never
vanish. From alignment onward, all remaining words therefore coincide.
They can use the terminal assignment in one Byte run. With w such
non-ASCII words, at least w−1 joins are saved. Using independent covers
on disjoint pieces can only overestimate the number of runs needed
by the greedy cover. ASCII words do not interrupt the joins.

There is a further constraint when the initial page is UTF-8 and the
interval has already spent all d. Outside it each base word has at most
two bytes. Every initial non-ASCII UTF-8 word needs at least two bytes,
and ASCII lengths agree. Starting from alignment the expanded side
cannot fall behind, so it cannot enter this positive interval by a sign
crossing. Up to its start all lengths agree individually. Any omitted
non-ASCII prefix word would now be a two-byte UTF-8 identity with d = 0.
The catalogue in `larger.tables` verifies that no non-ASCII UTF-8 identity
shares a native assignment for the same scalar. Thus **e = t**.

For example a 334-bit profile has J = 100, h = 2, b = 23, t = 3,
u = 1 and d = 2. A candidate interval beginning on 26 and ending on
22 uses 21 Byte scalars and all its d but only one excess Byte byte.
It cannot be completed. This argument also applies in reverse byte
order. Terminals on pages with multibyte possibilities keep the
original, weaker tests.

## Replay

Run `python3 narrow_more.py` with assertions enabled after the checks
in [README.md](README.md). It generates 32 GB tests and 408 other H
patterns. In the 100-bit family, dominance across profiles requires
equal h, b and t. If the relaxed search reaches a terminal, the second
pass fixes the starting page and compares cached states only at equal
used m and e, in addition to the ordinary key. Lower used d and v can
only make completion easier. The four rechecks had (h,b,t) equal to
(2,23,3), (3,22,2), (4,21,1) and (5,20,1). None retained a terminal.
