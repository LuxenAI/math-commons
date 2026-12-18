# Closing sharp native periods at arbitrarily large lead

The [parity construction](NATIVE_EVEN.md) can be entered from an
empty reader queue and closed back to empty **at every fixed lead
q ≥ 5**. The entry and exit never exceed q. The [lead-four
example](NATIVE_EVEN.md) and [lead-three example](NATIVE_PERIOD.md)
supply smaller cases.

Use the same 13,976 strict native cells and the same text and raw
bytes in each comparison. Both readings require at least one ECI.
The aligned reading has common scalar boundaries throughout. The
other may have **any** intermediate lead. Count headers, payloads
and declarations at the selected widths, before termination and
padding. For asymptotic rates use the formal cost model without
count and capacity limits. Each constructed input is a single
finite sequence with no residual at either end. These rates do not
mean that arbitrary lengths fit a physical QR symbol.

## A bound on every whole input

Let X be the aligned optimum and Y the price of any accepted declared
reading, including the unrestricted optimum. Set A to 41 or 43 at
middle or wide widths for X. Set B to 29 or 31 at middle or wide
widths for Y. Read the following counts in the fixed input or
competing reading as indicated.

* n is the number of two-byte cells.
* r is the number of maximal runs of a fixed native mode in the input.
* δ is the number of Hanzi runs minus the number of Kanji runs. It
  is −1, 0 or 1.
* e counts runs of constant effective assignment in the competing
  reading, including the first. Ignore empty declarations and coalesce
  adjacent equal effective pages.
* J sums the native header widths of the competing reading at changes
  of assignment **inside** a native mode run. For each such change
  add 14 for Kanji or 18 for Hanzi at middle widths, 16 or 20 at wide
  widths. These amounts exclude the ECI itself.

Then

    A Y − B X ≥ (A − B) (13(n − r) + 2δ) + A (12e + J).

The [word and mode analysis](NATIVE_EXACT.md) fixes the native
cells and permits replacing competing Byte segments by their native
modes at these widths without extra cost. Standard aligned pages 20
and 29 give one declaration and header per mode run. No aligned
assignment can combine a Kanji word and a Hanzi word under one page.
Native spelling attains X. The shifted side pays at least for every
mode run, every assignment run and the additional headers in J.
Thus

    X = 13n + (A − 13)r + 2δ,
    Y ≥ 13n + (B − 13)r + 2δ + 12e + J.

The bound follows by subtraction. In particular at wide widths,

    43Y − 31X ≥ 156(n − r) + 24δ + 516e + 43J.

No lead cap enters this inequality. Since e ≥ 1, every individual
input has Y/X strictly greater than B/A. At equal widths, the same
prices give X − Y ≤ 12(r − e) − J, strictly below 12n.

## Entry and exit for arbitrary q

The [generator](native_lift.py) uses a queue of completed C++
characters awaiting JS. A single ordinary step consumes one queued
character and appends the C++ output. A three-cell UTF-8 sequence
can also consume three and append two, with no unfinished bytes at
its end. The [finite scripts](native_lift.txt) give the position,
input character, assignment, mode and hexadecimal word for each
step. Index −1 groups the last three rows into one UTF-8 operation.
Index −2 gives a direct closing path.

To operate at position i in the queue, rotate the i preceding
characters by consuming and reproducing them with aligned spellings.
Apply the step. Rotate the previously unprocessed tail the same way.
This puts the new output in place of the affected input. These
rotations preserve the lead and are available for every passive
character used here. For a three-cell operation starting at zero,
rotate only after all three words. Hence each of the first six
substitutions below works at the front with **any number of passive
怫 characters** behind it. The checker replays every substitution
with no passive tail, including the peak within it.

| Script | Before | After |
|---|---|---|
| expand | ± | ±怫 |
| enter | ± | 怫怫圉圉 |
| first | 圉圉怫 | 衽◇ |
| second | 衽◇怫 | 瘁菀 |
| third | 瘁菀怫 | 枸菀 |
| repeat | 枸菀怫 | 枸菀 |
| exit5 | 瘁菀怫 | empty |
| exit6 | 枸菀怫 | empty |

Start with ” on 15, leaving ±. Apply expand q − 4 times, then
enter. Rotate two places to obtain two copies of 圉 followed by
q − 2 copies of 怫.

Run the [two-chain schedule](NATIVE_EVEN.md) for this q. Every
queue entry advances two steps on its own chain and returns two
steps. A pair of page runs rotates the queue by s positions, where
s = 8q + 2 for odd q and s = 8q + 4 for even q. Repeat that pair
q / gcd(q,s) times to restore the original order. The resulting
period can be repeated any positive number of times. Its cyclic
saving is 12k/(k + 1) bits per cell with k = 4q for odd q and k = 2q
for even q.

To close, apply first and second, leaving 瘁菀 and q − 4 copies of
怫. At q = 5 apply exit5. Otherwise apply third, then repeat q − 6
times, then exit6. The repeat step is what permits an arbitrary
tail length. Its final three native cells spell 譫歌準 in JS and
枸菀 in C++ on page 26.

## Limits with both ends closed

At fixed q, the entry and exit contribute a bounded number of bits
independent of the number of periods. For odd q the native modes
alternate throughout the periodic part. Each page pair uses just
two ECI changes in 8q + 2 cells. The aligned price in the period
is A per cell, and the constructed shifted price is B + 24/(8q + 2)
per cell, up to fixed end costs. First take arbitrarily many periods,
then arbitrarily large odd q. The upper bound supplied by these
competitors and the universal lower bound prove

    infimum of unrestricted Y/X = B/A,
    supremum of (X − Y)/n at equal widths = 12 bits per cell.

The infimum and supremum are over complete formal inputs with
strict native cells. The lower bound holds even if an optimal solver
chooses a different lead from the constructed one.

## Replay

With the [pinned dependencies](CORE_ORDER.md#replay), run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_lift.py

The [log](out/replay-native-lift.txt) includes the script checks and
complete sequences at q = 5 through 32. The induction above extends
the result beyond this finite control range. To generate a sequence
in Python, use `build(graph(), q, repeats)` in `native_lift`. Its
first result lists character, ECI, mode and raw word. Concatenating
the characters and raw words gives the two fixed inputs.
