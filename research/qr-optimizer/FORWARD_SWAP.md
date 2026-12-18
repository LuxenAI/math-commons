# UTF-8 then any Hanzi runs then a single-byte page

Use the [two QR Model 2 grammars](README.md). Hold the decoded Unicode
text, complete raw payload and correction level Q fixed within each
comparison. Suppose the base first fits version 10. Consider the
following declared expanded spellings in physical order.

1. U is one nonempty Byte segment on ECI 26, UTF-8.
2. There are one or more nonempty declared Hanzi segments. Each
   uses shared Hanzi on ECI 30 (S) or ordinary Hanzi on ECI 29 (G).
   Some S segment contains U+00B7.
3. C is one nonempty Byte segment on a supported single-byte page.

U and C can include ASCII. Any number of ASCII-only Byte, Numeric or
Alphanumeric segments may precede U or follow C. No assumption about
which spelling leads at a cut is needed.

**The minimum unpadded price is 463 bits.** The [Q example](v10_qh.py)
uses two UTF-8 bytes, one shared cell, 18 ordinary cells and 12 C
words. It reaches 5-Q. The [opposite order](SWAP_PRICE.md) reaches
460 on a different input. Historical priority is unverified.

The main proof below treats U S G C, which attains the minimum.
The final sections cover additional Hanzi runs, U G S C and U S C.

Run `PYTHONPATH=.deps:. python3 -B forward_swap.py` and, for the
single-run case, `PYTHONPATH=.deps:. python3 -B forward_76.py`. The
[verifier](forward_swap.py) regenerates the catalogue and pair
distances and compiles [the traversal](forward_swap.cpp) with C++20
in a temporary directory. The two readers verify the example, and
the [projection](PROJECTION.md) and [cuts](cuts.py) independently
check the indicated fixed-input prices.

## Why the search can start in U and stop in C

Use a middle-width optimal base spelling. At a cut let the lead be
the expanded byte count minus the base byte count. At positive lead
let q be the unmatched expanded bytes. For base and expanded words
x,y the new queue r obeys

    q y = x r.

The lead starts and ends at zero. U cannot decrease it. The
[shared-cell test](FORWARD_76.md) shows that no S cell can close
a positive lead. At zero it can leave only AE or B1, neither of
which permits another S step. The dot cannot align or leave zero.
Thus U must take the lead and S must preserve it.

The [two-mark check](PAIR_L.md) ensures that A4 from the dot is
still pending at entry to G. In G, a step changes the lead by at
most one. The [inverse closure](hanzi_exit.py) shows that only E4
or D1 could reach zero using G alone. Neither contains A4. Thus
the lead stays positive through G and closes in C, where it cannot
increase. All words after that alignment are identities.

Every non-ASCII expanded word in these segments has only high bytes.
Each ASCII scalar has the same one low byte in both spellings. From
the first strict departure in U, the equation above makes a first
ASCII step impossible until alignment. In particular there can be no
ASCII-only group between two of the four segments. Omit the aligned
U prefix and C suffix for the queue search. The remaining active
portion contains at least one U and one C word. The catalogue gives
nine possible U departures. Every C terminal has base spelling
x = c y with one extra byte c and is exclusive to UTF-8.

## Count reduction and declarations

Let X and Z be the optimal base prices at narrow and middle widths.
Write x₀ = 1,057 and z₀ = 1,232, so X ≥ x₀ and Z ≤ z₀. Let Y be
the tested expanded ceiling. Initially count **all** non-ASCII
words, including aligned ends. Write b,s for U bytes and scalars,
n for combined S and G cells, m for C scalars, N for non-ASCII
bytes and T for non-ASCII scalars. The four assignments and data
headers need at least 104 bits. Thus

    b ≥ 2s,    b ≤ 4s,    n ≥ 2,    m,s ≥ 1
    N = b+2n+m,    T = s+n+m,    E = N−T
    a = Y−104−8(b+m)−13n ≥ 0.

The ASCII allowance a includes headers of any extra end segments.
As in [the opposite order](SWAP_PRICE.md#with-ascii), a narrow
cover paying one Byte opening per non-ASCII scalar gives

    X ≤ 8N+24T+a [a ≥ 8].

Brackets denote an indicator. Any ASCII costs at least eight bits
and all ASCII together costs at least 10/3 per scalar. The checker
verifies N+⌊3a/10⌋ < 256. Both count bands can accommodate the
copies used below.

If the base were fully implicit, retaining all guessed segments or
declaring the common Byte assignment between successive native cells
would give the two bounds

    X ≤ 8N+12T+E+20⌊3a/10⌋
    X ≤ 8N+24 min(T,2E+1)+a.

The first pays at most 20 per ASCII scalar. The second uses at most
E native cells, separating at most E+1 stretches. Extra ASCII ends
can be reattached using implicit Latin-1 before the first declaration
and the last declared page afterwards. Keep any UTF-8 U+FEFF with
its preceding Byte word. The start of U already rules out exposing
U+FEFF there.

At Y = 462 the cover leaves 3,362 profiles, all with b ≤ 26. The
smaller implicit bound is at most 1,046 bits, a contradiction.
Consequently every base plan declares.

## Two prices on the active part

From here on b,s,m count **active** words or bytes. Let l be the
number of omitted non-ASCII bytes and g the number of ends with an
omitted non-ASCII word. Each such end is one Byte run in a narrow
copy. A U identity forces 26 and cannot share a page with the shorter
first active U spelling. A C identity has one byte and cannot share
a page with the two-byte UTF-8 terminal. Each omitted high piece
therefore forces an additional assignment run.

The all-Byte charges for one declared opening per active scalar are

    A = 40n+32m+8b+24s       B = 48n+40m+8b+32s.

Use the [forced-block accounting](NATIVE_PRICES.md). Greedily keep
the intersection of assignment masks until empty. Each successful
join saves 24 narrow and 32 middle bits. A native-eligible spelling
forces page 20 or 29. In the narrow copy a pure block of k native
cells additionally saves 3k for Kanji or max(0,3k−4) for Hanzi.
Leave mixed blocks as Byte. Write D for the total narrow saving.
Write F for 32 per join plus three per eligible cell and a bonus
of six per pure Kanji block or two per pure Hanzi block.

The [width difference](SWAP_PRICE.md#5-aligned-ends-with-arbitrary-ascii)
and the direct narrow copy yield

    a = Y−104−8(b+m+l)−13n
    W = (a + 12 [b>2s]) [a≥8]
    X ≤ A−D + 8l+24g + W
    Z−X ≥ B−F−A+D+8g.

In the first copy, attach ASCII to any aligned high pieces. At C,
even if there is no such piece, the terminal forces a Byte block.
On the U side only a three-byte or longer first active word can
shorten to a native spelling. If that happens, a separate Byte
header on its page suffices for preceding ASCII. This explains W.

For the difference, reprice the full middle optimum, converting
singleton Hanzi to Byte on the current page 29. Each assignment
run contributes at least eight bits unless it is entirely native.
The exceptions can save at most six, or five for a Hanzi singleton.
Deleting ASCII for this run count preserves the g extra runs. The
stated bound also credits mixed blocks three per eligible cell, which
only weakens it. This argument never trims a guessed Byte segment.

## Completing a partial state

Track the pending queue, current mask, length of an open pure block
or a mixed flag, segment phase and narrow discount d. Count open
block joins in d and charge native savings only at a block's end.
Keep the greatest middle credit f at a duplicate state. Give a
native cell nine for Kanji or five for Hanzi unless continuing an
open pure block, when it gets three. Overcrediting a block that
becomes mixed is safe.

Let j count future active joins, k the cells in future pure Kanji
blocks yet to start and r an upper bound on future eligible cells.
Then D ≥ d+24j+3k and F ≤ f+32j+5r+4k. Substitute M=m+l in
A,B to obtain A′,B′ and set j′=j+l−g. For
v=A′−x₀−d and L=v+W the two price tests imply

    24j′+3k ≤ L
    f ≥ B′−z₀−5r−v−8j′−k.

Reject L < 0. Otherwise 8j′+k ≤ min(⌊L/3⌋,8⌊L/24⌋+r).
The checker minimizes the required f over all choices of n and M.
These additional l words and l−g joins are only arithmetic allowances.

After i Hanzi cells, let e be the queue length. The remaining base
excess is e+n−i. The final C step uses one unit without native
eligibility. Each remaining base word uses at most two units, and
a word using two cannot be native. Hence

    r = e+n−i−1 − 2 max(0, e−(n−i)−M)

is an upper bound. Before U finishes, replace e by its current
length plus remaining U bytes minus remaining U scalars. Omit the
last subtraction there since this length may be an overestimate.
The remainder of the known pending bytes is also checked against
arbitrary base U words and then S words up to a possible dot,
allowing a final partial word. Unlisted UTF-8 identities can rotate
a matching whole word. They have no proper self-overlap.

## A price on each pending C byte

For each page the Python file supplies one or two tables P of byte
prices in twelfths of a bit. A linear program selected the tables.
The replay needs no solver. It verifies every inequality on the
actual high-byte rules. Extend P additively to strings. Each rule
x → y satisfies

    P(x) − P(y) ≥ 72 for eligible Kanji, 60 for eligible Hanzi,
                  0 otherwise.

As q y = x r, sum to the empty queue. Thus P(q)/12 covers six per
future Kanji and five per future Hanzi. These charges cover every
remaining pure-block width bonus. For a multiple-cell Hanzi block
the bonus is six in total. An already open singleton has five
credited, so one more cell can cover the remaining one. The other
open blocks already have enough credit. Mixed blocks need no bonus.

The width difference now gives

    f ≥ x₀−z₀+d+8(n+s+M)−8j′−⌊P(q)/12⌋.

Dropping 3k from the narrow test and using W ≤ a+δ with
δ=12[b>2s] eliminates the unknown final count M, giving

    f ≥ x₀−z₀+d + 8 ceil((x₀+104−Y−3n+d−δ)/24) − ⌊P(q)/12⌋.

Take the stronger result from the two tables. This test applies at
entry to C and again at every later positive C queue.

## A circular parse with both a word limit and an excess limit

For a C word, charge its byte length minus one and subtract one
if eligible. Call this nonnegative charge its loss. A nonterminal
step consumes x from the front of the queue and appends y. The last
step has the form x = c y and costs one loss. Before it, the queue
has been contracted to c by unary, binary and ternary rules.

Use the [synchronized pass argument](681_L.md) with a loss coordinate,
as in the [prefix parser](prefix_9.py). Every true history admits a
cut of the initial circle at the leftmost leaf of the final ordered
tree. No contraction straddles that cut. Before the head first reaches
the cut the initial prefix is rewritten once. Every later pass rewrites
the full current queue. Thus for each rotation q[i:] followed by q[:i],
give the first part initial height 0 and the second height −1.
The chart over two copies of q computes every rotation together.

For each substring and possible output byte keep triples of height h,
steps minus height t and loss. An identity wait increases h by one
at unit cost and zero loss. Allow these waits even when a particular
identity is unavailable. Consequently componentwise smaller triples
dominate. For a rule of arity k, bring all children to their maximum
height u, then apply the rule. The resulting height and t are

    h = u+1                   t = sum(child t) + (k−1)u.

Add the losses of the children and the rule. A w-leaf subtree of
an e-byte queue leaves e−w further reductions of length, each step
removing at most two bytes. Reserve ceil((e−w)/2) other steps and
the terminal. A root that permits the terminal contributes its
loss plus one. The minimum over roots is a lower bound on the loss
of any closure within the available word count.

Use both this test and the cheaper [adjacent-pair bounds](PAIR_L.md)
on word count and loss. For a loss lower bound t ≥ 1, at most e−t
future cells can be eligible. The code reads the C completion table
at e′=e−t+1. If e′≤M this gives exactly e−t. Otherwise the bound
2M−e′−1 is at least the previous 2M−e−1, since e′≤e.
Only the surviving states need exact C steps.

## Replay results

As a control, the checker generates 613 reverse C histories of at
most four steps. Each gives a realizable upper bound on the chart's
minimum. On page 22, the chart assigns minimum loss three to
`A1 A5 A1 E3` with at most 12 steps. The Q example gives an actual
12-word closure of that loss.

The positive traversal at 463 fixes b = 2, s = 1, n = 19 and M = 12.
It visits 53 C states and records six alignments, including the one
with m = 12, page 22, D = 126 and f = 209. Its difference bound is

    8(1+19+12)+126−209 = 173 = 1,231−1,058.

The exclusion traversal through 462 uses every feasible count.
Of 1,566,725 C entries that reach the circular parse, 16 survive.
The exact C search visits 35 states and gives two complete alignments,
both with b = 2, s = 1, n = 18, page 22 and m = 13. Their active
price is 104+13·18+8(2+13) = 458. Only four bits remain, so there is
no room for ASCII or an omitted high word. Consequently l = g = 0.

Closing the final block gives the exact narrow discount D for this
copy. The recorded f still upper-bounds the middle credit F. Thus
the final test is Z−X ≥ 8(1+18+13)+D−f.

| D | f | Minimum Z−X |
|---:|---:|---:|
| 74 | 139 | 191 |
| 98 | 171 | 183 |

Both exceed 1,232−1,057 = 175. This excludes every plan through 462
in the stated family, and the 463-bit control attains the bound.

## Corollary for additional Hanzi runs

Keep U and C in those positions and allow at least three nonempty
Hanzi segments between them, alternating between S and G. A shared
segment still contains a middle dot. As before, ASCII can occur in
U and C and in additional end groups. **No such spelling costs
462 bits or less.** This is a lower bound with no claim of attainment.

Reserve 28 additional bits for one more declared Hanzi opening.
For the initial count reduction use n ≥ 3. Here U can be entirely
ASCII, corresponding to b = s = 0 and a ≥ 8. Its ASCII can be
attached to the first declared Byte word in the two all-Byte
copies. There are 726 surviving count profiles. The largest implicit
upper bound is 915 and total b is at most 16.

The new order permits earlier alignments. The only negative
departure in G or S uses base E7 BC 82 and expanded E7 BC. No
Hanzi word can supply the pending 82 at the next step. If instead
C follows, the negative lead cannot recover. The dot still requires
a positive lead and leaves A1 A4 pending. Even allowing arbitrary
G and S changes, the inverse closure permits only D1 or E4 before
a Hanzi-only alignment. Hence there is no alignment after the
dot until C.

The search removes only aligned ends of U and C. It retains every
Hanzi word. If all U words are identities, the active search starts
with an empty queue and b = s = 0. Every G or S word starting at
alignment without a negative lead has a base spelling incompatible
with page 26, so omitting an aligned U run still forces the extra run
in the difference test. In this case with ASCII, also allow the
extra 12 bits in W and δ since the first retained word could be native.

For this traversal the checker uses Y = 462−28 = 434 in the original
104-bit formulas, retaining even n = 2 as a relaxation. It permits
free changes between G and S, starts at either type and tests every
alignment in that stretch. The marked dot must occur before C.
The necessary prefix test also permits both G and S before the dot.
Of 13,920 C entries reaching the circular parse, none survives. This
excludes all the stated orders simultaneously.
## When ordinary Hanzi comes first

In U G S C, the same opening charge of 104 bits applies. The count
and alignment reductions for extra runs still work with n ≥ 2. If
all U words are identities, the first positive departure has to use
one base byte A1 in a Hanzi segment. The catalogue checks that no
such departure uses Latin-1 or UTF-8. Neither native mode can consume
a one-byte base word. This rules out implicit plans for these starts,
including wholly ASCII U. There are 3,555 initial profiles, 193 with
b = 0. The others satisfy the original implicit bound of 1,046 bits.

Keep every G cell, including aligned ones. An aligned entry into S
cannot reach the mandatory dot, and S cannot close a positive lead.
Use one or more G cells followed by one or more S cells, requiring
the mark before C. At a positive lead the verification indexes
candidate edges by one or two pending bytes, then checks the full
matching equation.

### Counting native words in possible C endings

Here the [direct-exit theorem](ROUND_PRICE.md) applies because no
G can follow the mark. After it, all S words and all C words
through alignment have high bytes. Only pages 7, 21, 22 and 23
remain. Write m for the active C count. It cannot exceed 41 by
the header and data costs. The replay requires m ≥ 9 and C loss
at least five if m = 9, four if 10 ≤ m ≤ 14 and three otherwise.
For the last case a loss of at most two would require 87 words.

We also need an **upper bound on the number of native-eligible
base words in C**. Native eligibility earns credit even if the
chosen base mode is Byte. Unlike a loss floor, this bound works
when many bytes are still pending. For instance at 12 C words
there are at most two such eligible words.

| C word allowance | 9 | 10 | 11–14 | 15–18 | 19–20 | 21–23 | 24–25 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maximum eligible words allowed by the test | 0 | 1 | 2 | 3 | 4 | 5 | 6 |

To verify these values, read a possible C entry queue with the
[direct-exit automaton](round_price.py). Either A1 A4 survives
together, with a suffix of whole S cells, or A4 is first and the
last S cell ends with A1, AE, B1 or C1. Use the same two-copy
construction for a final partial inverse pass, discarding words
with low bytes. Keep the **maximum** eligible count at each state
pair, height and exact number of C steps. Untouched letters earn
zero. A substitution y → x spends one step and earns one precisely
for a native-eligible x. Concatenating child paths adds counts and
scores at common endpoints.

At height zero, allow untouched letters on the first copy, one
jump from acceptance to the start, and one substitution per
rewritten letter on the second. A full inverse pass applies a
substitution and concatenates the previous-height matrices for
the bytes of x. Match the same automaton state on the two copies
at an allowed terminal root. That terminal itself costs one word
and earns zero. Every full pass costs at least one step, so checking
heights 0 through 24 suffices. The maxima over the four pages and
two forms give the nondecreasing table. This uses a relaxed queue
language and makes no assertion of attainability on full symbols.

Write c(M) for the table bound with M = m+l, or simply M above 25.
As M ≥ m, the same loss and eligibility tests with M are safe.
After i Hanzi cells and before entering C, further limit the
future eligible count by

    e+n−i−loss_floor(M)        and        n−i+c(M).

Before finishing U with u U words still to come, use the overestimate
of e described earlier and replace the second bound by u+n−1+c(M).
The required dot is never native-eligible. Once C starts the
ordinary partial-queue tests resume, since earlier C steps may
already have spent some loss.

### Reaching the dot in time

For a still unmarked state in G or S, find a lower bound on how
many Hanzi cells are needed to include the dot. Starting at each
position of q in reverse order, allow an immediate mark if the
remaining string starts with B7 or C2 B7, or is just C2. Otherwise
consume any G or S base word from the prefix at unit cost and
continue. A final partial word may finish for one step. At an
empty remainder, still count one step for the mark. Reject if
the current depth plus this minimum exceeds the largest n with a
feasible count and nonnegative narrow allowance. Granting switches
between G and S here can only decrease the minimum.

### A joint bound on entry length and eligibility

Let L be the queue length at entry to C. Instead of separately
maximizing L and the eligible count, rerun the same pass matrices
with each C rule earning its eligibility indicator **plus** its
base length minus one. The terminal earns one. By adding the
length changes over C, the new score is exactly L plus the eligible
count. The resulting ceilings t(M) are

| M | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| t(M) | 5 | 6 | 9 | 9 | 11 | 13 | 13 | 14 | 14 |

| M | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| t(M) | 16 | 17 | 19 | 21 | 22 | 24 | 25 | 26 |

The [283-bit control](shortest_witness.py) attains both nine-word
ceilings locally. It enters C with `A7 A1 A4 A1 B1` and uses payload
`C0 88 A7 D0 88 A7 A3 C2 A7` on page 22. The matching base words
are `A7A1 A4 A1B1 C0 88 A7 D088 A7A3 C2A7`. None is eligible,
so the two scores are zero and five. This example is a direct exit
outside the version 10 hypothesis.

Above 25 use 2M−1, since no step earns more than two. A future
Hanzi word shrinking the lead by one must have three base bytes
and cannot be native. Thus after i Hanzi cells the eligible count
on all remaining words is at most

    n−i−e+t(M).

For a partial U, let v bytes and u words of U remain and e₀ be
the current queue length. All active U base words have length at
most three. Four-byte UTF-8 identities must be aligned. Their lead
byte cannot first appear in the pending queue, since the listed
departures and all listed UTF-8 words emit no such byte. Unlisted
identities can only repeat a word already present there, since they
have no proper self-overlap.

The future U and Hanzi words therefore consume at most 3(u+n)
base bytes minus one per eligible word and one for the non-native
dot, whose base length is at most two. They must consume exactly
e₀+v+2n−L base bytes. Adding the maximum C credit in eligible
words gives the combined bound

    3u+n−1−e₀−v+t(M) = 2u+n−1−(e₀+v−u)+t(M).

Here e₀+v−u is the same length used in the partial U table.

A separate prefix test counts compulsory non-native words before
the dot. Match the known pending bytes against any number of U base
words followed by arbitrary G or S base words. Stop on a possible
mark, using the same prefixes as in the distance test. Minimize the
number of matched words that have no native spelling, allowing
unlisted UTF-8 identities as non-native. A final partial match in a
catalogue prefix can have zero charge. If the result is p, the
count-only bound u+n−1+c(M) decreases by at least p. Each unit
of this decrease raises the required f by at least five, since
the cap on 8j′+k can only decrease. The verifier checks this
separately from the other bounds, avoiding double counting.

The complete U G S C search through 462 checks all U sizes
through 26 bytes. No active U longer than 23 survives the prefix
bounds. The earlier tests send 21,019 C entries to the circular
parse. None survives it.

## The one-run order

With only S between U and C, the [three-segment proof](FORWARD_76.md)
gives at least 499 bits at level Q. To cover extra ASCII-only Byte
segments at the outer ends, put their narrow headers and data in its
exterior charge Q together with Numeric and Alphanumeric segments.
The same proof works. A nonempty ASCII Byte segment costs at least
20 bits, at least 10/3 per character, and has a middle header at
least as expensive as its narrow one.

In the narrow copy, reattach leading ASCII-only Byte segments under
implicit Latin-1 and trailing ones on the final declared page.
Any declaration needed for U can be charged to U even if originally
made earlier. If the base is entirely implicit, the terminal forces
UTF-8. Reattaching ASCII preserves that page and all complete UTF-8
words. An ASCII-only segment passes the local guess on either page
and its addition to UTF-8 preserves the aggregate guess. No new
leading U+FEFF can be exposed at the beginning of U. Thus the
[exterior calculation](forward_76.py) still applies unchanged.

With adjacent equal Hanzi types merged, the single run, the two
possible two-run orders and the additional-run case exhaust the
specified family.
