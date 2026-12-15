# Why version 10-M cannot shrink below version 5

Version 4-M holds **512 data bits**. Every input requiring base
version 10-M under the [comparison rules](README.md) needs **at least
513 expanded bits**. The [verified 554-bit example](VER10.md) fits
version 5-M. This proves the exact minimum version. A [later refinement](WIDTHS.md) puts the bit minimum
between 546 and 554 inclusive after [further exclusions](ENDPOINTS.md#excluding-545-bits-at-m).

## A sharp price bound

Fix the Unicode text, concatenated raw payload bytes and correction
level throughout. Let X and Z be the minimum base prices with version
1–9 and 10–26 count widths respectively. Let Y be the price of any
narrow expanded spelling using an explicit declaration and at least
one Hanzi unit outside the strict base table. Relax count limits as
in [the earlier two-width bound](BRIDGE.md).

**50Y ≥ 24X + 88 ceil(X/8) − 18Z + 5,642.**

The constant is sharp. For every n ≥ 32, substituting X = 32n−8,
Z ≤ 40n−16 and Y = 8n+113 from [the cycle proof](LONG_PRICES.md)
forces Z ≥ 40n−16 by this inequality, so equality follows. The price model permits arbitrarily long words.
Physical examples must fit the stated version capacities.

Use the notation and two elementary estimates of BRIDGE.md. Choose
a base spelling achieving Z. Its greedy Byte cover costs G, a multiple
of eight with G ≥ X. For U, count a base word as native-eligible only
when it has two bytes and assignment 20 is available, or when it has
two bytes and assignment 29 is available with first byte in A1–A4 or
B0–FA. These are necessary conditions for the base native modes. In
particular, a GB2312 word in row A7 cannot be a strict Hanzi cell here.

Recall that J counts the expanded headers and declarations, h the
expanded native cells, t the extra bytes of expanded non-ASCII Byte
words beyond one byte apiece, u the saved base run openings, and d
the total excess bytes above one per scalar less U. Let P be the
expanded data cost of the ASCII scalars and a their number. Weight the two estimates
differently, taking 11 times S = 4Y−G minus 6 times B = 4X−3Z−Y. Then

    50Y − 11G − 24X + 18Z
        ≥ 50J + 24h + 174t + 264u + 90d + 50P − 166a.

A complete Numeric segment of k digits costs ceil(10k/3) data bits.
All other ASCII data cost at least as much per scalar. Thus P ≥ 10a/3
and the final two terms together are nonnegative. Drop them. As in
BRIDGE.md, each contribution to d can be counted on the base side and
all remaining charges are nonnegative. The finite search below excludes
a score of at most 5,641. Substitution of G ≥ 8 ceil(X/8) gives the result.

## The queue search

The QR_PRESSURE variant of sweep.cpp uses the same positive interval,
catalogue and free ASCII rotations as [ONSET.md](ONSET.md). The score
is additive on retained transitions. A state records the pending bytes,
the expanded page and mode, the intersection of base assignments and
whether the exceptional dot has been seen. Both directions are tested.
Every increase in queue length has positive cost. A reached state can
be replaced by a cheaper copy. The search has no length cutoff.

Three additional checks make this run practical.

1. **The next dot.** Before the first dot, reserve its body, the
   required change to page 30 if applicable, and a change to another
   page afterward. The reverse Latin-1 exception needs an intervening
   declared page by [BOUND352.md](BOUND352.md). Every possible forward
   terminal body costs at least 90, checked during catalogue loading.
   If less than one more 24-bit change is affordable and the current
   page is 26 or 30, the only possible pages before the dot are 26
   followed by 30, or 30 alone. The program parses the known pending
   bytes up to that dot. It allows arbitrary continuations at the end
   of those bytes, zero-cost ASCII, free joins and extra UTF-8 identities.
   Any valid continuation must consume this prefix in order until it
   reaches the dot. For a queue over 512 bytes this extra test is
   disabled, so it cannot impose a queue cutoff.
2. **The final page.** Once a page change is unaffordable after the dot,
   include only that page's transitions. Index the cheapest terminal
   body independently of the current mode. On a single-byte page also
   assign each byte a weight of 0 or 45. The code checks for every
   possible interior step x,y of body charge c that w(x) ≤ w(y)+c,
   with w additive on bytes. Since q+y=x+r, that step costs at least
   w(q)−w(r). At termination, separately minimize c−w(q) over all
   alignments and sign crossings. Adding this minimum to the current
   queue weight bounds the remaining score below. ASCII rotation
   preserves the weight exactly.
3. **Memory.** The two queues of work are independent of their caches.
   A cache entry can only discard a state after full key equality
   and a score comparison. Clearing the cache leaves all queued work
   intact. An absent entry is processed. This can repeat work, so the
   program verifies exhaustion of both queues.

The replay found zero terminals in 55,392,417 forward visits and
1,722,495 reverse visits. These are visits including repeated work.
Run `python3 bridge.py` to regenerate both two-width searches and
check the constants. Run `python3 v10_lower.py` for the implicit case.

## Applying the bound

A base version 10 input must exceed the version 9 capacity at narrow
widths and fit the version 10 capacity at middle widths. At M these
facts give X ≥ 1,457, G ≥ 1,464 and Z ≤ 1,728. Hence

    50Y ≥ 24 × 1457 + 11 × 1464 − 18 × 1728 + 5642 = 25,610.

Dividing by 50 and rounding up gives 513. For copyable expanded plans
X ≤ 8Y/5, and for incompatible implicit plans [4Y−X ≥ 704](V10_LOWER.md).
Those bounds also exclude 512. Greater count widths only raise prices.

| Level | Floor from this calculation | Strongest combined floor | Version 4 capacity | Minimum version |
|---|---:|---:|---:|---:|
| L | 626 | 659 | 640 | **5** |
| M | 513 | 546 | 512 | **5** |
| Q | 411 | 447 | 384 | **5** |
| H | 324 | 350 | 288 | **5** |

A later
[refinement](NARROW_L.md) raises the L floor to 641. [The same approach](NARROW_MORE.md)
raises the M and Q floors to 525 and 423. The [endpoint proof](NARROW_HIGH.md)
raises H to 336. The [run bound](WIDTHS.md) then gives 528, 426 and 340.
[An integer refinement](REPRICE.md) adds one bit at every level.
[Endpoint and segment bounds](ADDITIONAL.md) and [additional ASCII
cases](EXPANDED_PRICES.md) narrow the range. [The final H checks](H350.md) prove 350 is exact. A [prefix bound](PREFIX_PRICE.md) raises M and Q again. The [terminal checks](TERMINAL_PRICE.md) and [reverse closure](REVERSE_GATE.md) are followed by [last assignment checks](LAST_GROUP.md) and a [reverse bound](REVERSE_SHRINK.md). The [latest arithmetic](EXTENDED_SLACK.md)
raises L and Q again. All four minima have [two-reader examples](VERSIONS.md). These conclusions apply to the specified pair of encoder
grammars. Historical priority has not been established.
