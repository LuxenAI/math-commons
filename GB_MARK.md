# Where can the next middle dot occur?

Consider the forward `GBStart` interval in [NARROW_L.md](NARROW_L.md).
Use one or more expanded pairs on 29, then shared Hanzi S with a
middle dot, then a declared singleton page C. The words on 29 may
use ordinary Hanzi or Byte. In scan order the pending bytes r
satisfy r+y = x+q for each step, with strict spelling x, expanded
spelling y and new pending bytes q. Every expanded word has only
high bytes. The lead starts at alignment and no first ASCII
rotation is possible. The [crossing test](GSC_PRICE.md) also
excludes ending in a deficit.

## Without Byte on 29

With `-DQR_GSC`, let n bound all pair cells and m bound the C
words. If 80+13n+8m ≤ 664, the [three-segment proof](GSC_PRICE.md)
requires at least 21 pairs and 37 C words. It leaves exactly one
possible queue at C. That lead has at most 38 C words within
the same budget and requires at least eleven d on C, as checked
by `gsc_price.run_bounds`. Reject if any of those three allowances
is too small. Omitted words can only reduce what the interval
can use. The check uses the local result on retained words with
their assigned opening prices. It makes no assumption on the
minimum version of the complete input.

## Reserving the exit

With `-DQR_GBMARK`, require m < 87. By [ROUND_PRICE.md](ROUND_PRICE.md)
the final C needs at least three d. Here d is base length minus one
per word with a discount for native-eligible pairs. Reject whenever
fewer than three remain. With exactly three left **before** the
first dot, [NOJOIN38.md](NOJOIN38.md) also requires at least 38
C words with zero remaining joins or 37 with one. Joins counted
locally from that dot can never exceed the unused global allowance.
These checks remain valid if some cells or C words were omitted.

## A bound on the source of B7

Before the dot, let L count remaining pair cells including the dot
and s be the d left after reserving three. If L is zero, reject.
The dot consumes B7 or C2 B7, costing zero or one d. The other
high base words have length at most three and length three costs
two d. Thus the dot's B7 must occur at zero-based offset at most

    D = 2(L−1) + min(L, floor((s+1)/2))

in the queue followed by future outputs. Indeed if j preceding
words have length three and the dot ends at offset k within its
word, then j ≤ L−1, k ≤ 1, 2j+k ≤ s. This bounds j+k by the final
term. An existing B7 within the bound is allowed immediately.

Otherwise, writing b = D−length(r), the B7 must come from an
appended pair at an offset no larger than b. A pair emitted after
i further steps supplies it at offset 2i+k for k equal to zero
or one. Its corresponding base word starts at offset a with

    a ≤ 2i + min(i, floor(s/2)).

Use i = floor(b/2) for a bound on a, rejecting immediately if b
is negative. If a could already lie beyond r, permit the branch.
For positions within r keep the earliest B7 offset among rules
matching the available first one or two bytes of x. One-byte
words allow any high second byte. At the last byte of r the
second index is zero and all overhangs are allowed. The test
ignores the third input byte and all mode, mask and price
constraints on this producer. At each a the earliest possible
step is bounded below by

    max(ceil(a/3), ceil((a−floor(s/2))/2)).

A branch survives whenever a candidate with that many steps
and the stored B7 offset fits b. Every actual producer satisfies
the test. This is only a necessary condition.

## Checks

After the cited certificates run `python3 gb_mark.py`. It compares
all 65,536 source slots for the high alphabet, checks 1,292
positional boundaries and feeds the traversal three known
positive paths, using just their rules and strict native twins.
One has 21 ordinary and shared Hanzi and 37 singletons, the
[649-bit example](GSC_PRICE.md). The other two have eight Byte
pairs, three native pairs and 16 singletons, the [387-bit
examples](BSC_PRICE.md). The linked certificates check the
complete symbols with both readers.

In a nine-row test at L658, rows 87, 115, 140, 158, 190, 205,
224, 231 and 235 went from 168,853,528 to 5,820,587 counted
prefix visits. This counts visits after each enabled rejection
test, so the ratio describes search size. The [L659 replay](out/replay-gbmark-L659.txt)
covers 344 GB rows, 23,545,016 prefix visits and 963,186 suffix
visits. Its first two Headers lines come from one control row.
It makes no claim about the other header cases.
