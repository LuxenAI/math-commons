# Remaining words and headers at version 10-M and 10-L

The [10-M lower bound](HS_PRICE.md) increases by one more bit to
**540**. The 539-bit test has slack 1,340 and maximum retained s
1,316. All 8,506 profiles meet the [updated arithmetic](EXTENDED_SLACK.md).
The [interval checker](narrow_l.cpp) tests 846 retained patterns in
both directions, the two Byte prefixes and 157 GB cases. The first
75 patterns passed without the new tests. They are included in the
full replay with the tests enabled. The [554-bit example](VER10.md)
leaves a 14-bit gap.

At L the same argument raises the lower bound to **652 bits**.
The 651-bit test uses X ≥ 1,857 and Z ≤ 2,192. It gives slack
1,292, maximum retained s of 1,268 and 5,930 profiles. The verifier
matched all 523 retained patterns in both directions, both Byte
prefix tests and 133 GB cases. Patterns 1–30 ran without the new
tests, 31–32 used the no-ASCII phase test and the rest used the
full test below. Replaying from source enables all three reductions.
The [687-bit example](VER10.md) leaves 35 bits unresolved.

The subsequent L test excludes **652 bits**, leaving 34 bits between
the new floor of 653 and the example. The same conditions still hold
at slack 1,342. Among 8,175 profiles the maximum s is 1,318. Every
neutral profile has s below 600, so no neutral profile loses an
opening. Both directions pass all 781 retained patterns. Both Byte
prefix tests and all 156 GB cases pass in `out/replay-L652.txt`.

## A fifth exterior join

The next test excludes **540 bits at M**, raising the lower bound
to 541 and leaving 13 bits to the example. The price allowance is
1,390. With s as in [the ASCII enumeration](EXPANDED_PRICES.md),
the largest surviving s is 1,366. There are 10,433 arithmetic
profiles, 1,024 patterns checked in both directions, two Byte
prefix checks and 170 GB tests. See `out/replay-M540.txt`.

The [one neutral segment argument](EXTENDED_SLACK.md) still applies
below 1,404. A surviving neutral profile with s ≥ 600 now occurs
once, at J = 80 and s = 602. Any omitted opening would leave fewer
than 76 header bits, so the earlier exclusion of a neutral segment
and an omitted opening still holds here. All profiles satisfy
s < 1,400, excluding any loss over 24 bits.

Each exterior greedy join costs 264 points. When s ≥ 1,320, allow
one more unchanged singleton at the implicit endpoint in the test
that forces a single-byte page. The cases with J = 80 or 92 that
can reach the specialized GB search still have s < 1,320, checked
by assertion. That search therefore keeps its limit of five
omitted singletons. The full search has no such limit.

## Omitted Byte words

Use these endpoint tests only on a refined profile with exact full b,t.
After retaining m non-ASCII Byte words and e excess Byte bytes,

    t − e ≤ 3(b − m).

Each omitted Byte scalar contributes at most three excess bytes, even
for an uncatalogued four-byte UTF-8 scalar. ASCII contributes none.
The inequality works for a strict crossing in either orientation.

If the terminal label is a single-byte assignment, then e = 0 forces
t = 0. A Byte start must be multibyte by the start catalogue. The
first retained label is therefore native. With all headers retained
the omitted ends can only continue that native label and the terminal
single-byte label. Neither spends t. We apply this second test only to full patterns with flag 1. Both tests
preserve refined dominance because the cache then fixes m and e.

At 539-M with (J,h,b,t,u,d) = (104,15,27,3,1,6), the original
relaxation admitted 15 terminal hits. All used 27 Byte words and
zero excess bytes, starting on Hanzi under 29 and ending on 22.

## Twelve remaining bits in forward traversal

For a retained pattern with exactly 12 header bits left in forward
order, the declared assignment cannot change. A different declaration
and its data cost at least 24, and the implicit prefix is unavailable.
Repeated identical labels have been merged. Neutral ASCII is separately
charged and contributes no retained header. The last opening therefore
changes mode on the current page. Hanzi needs 16. A final Kanji label
cannot close forward by the terminal catalogue. This leaves only a
switch from native to Byte on 20 or 29. On 29 a retained non-ASCII
Byte scalar costs one more t. The search retains no ASCII-only label.
This test is monotone in t already used.

## Further forward tests

Once 29 consumes the final header, the nonempty queue must be E4 or
D1 by the inverse closure in SHIFT_EXIT.md. Both modes on declared
29 use the same strict mapping. The closure includes overlaps.

For a full profile with no ASCII, positive t, zero used t and d < 20,
the first retained label is native. No earlier Byte word was omitted.
A final single-byte label makes it impossible to spend any more t.
This also applies before the dot when exactly S (if not yet open)
and 24 more header bits are available, unless the present mode is
Byte on 20. All other labels usable so far either are native or emit
singletons, since multibyte-only Byte labels would already have spent
t. The last assignment directly follows S and must be single-byte
by SHIFT_EXIT.md. For this early test separate zero from positive
used t even in the coarse cache. The other dominance coordinates are
unchanged.

## High queues with ASCII elsewhere

For the full R=104 test in PHASE_PRICES, after spending all t take a
queue consisting entirely of high bytes. In either tested suffix,
every further non-ASCII y consists entirely of high bytes by
phase_prices.edges. The exceptional dot and all S words do as well.
An ASCII step requires a low first byte, so induction keeps every
remaining queue high up to closure. A strict crossing still cannot be
repaired by singleton words or ASCII outside the interval. Therefore
the all-high phase bounds apply even with ASCII elsewhere in the full
input. The separate parity test for page 20 may keep its original
no-ASCII hypothesis. At L651 row 33 with a=1 the extension gave
18,470,779 forward visits, zero reverse and no hits.

Run `python3 expanded_prices.py` after the checks in [README.md](README.md).
The new conditions are enabled by `-DQR_REMAINDER`. This is a
bound for the two stated encoder grammars. Historical priority is open.

## Extending the unspent excess test to exterior ASCII

The forward full-profile test with t>0 and no used excess applies
also when ASCII is allowed. ASCII contributes zero to t in every
mode. A full retained pattern pays for all the non-ASCII openings
in the profile. An omitted non-ASCII word at either end therefore
has to continue its endpoint label. Neutral words may be omitted
without contributing to t. If a neutral segment separates identical
labels whose headers are merged upon retention, that is a loss
case. The full-profile test cannot discard its separate loss branch.

Consequently the same proof as in [the no-ASCII
case](#further-forward-tests) applies, including the exception for
Byte on 20. In particular the dot still requires the [direct-exit
bound](SHIFT_EXIT.md) when only 24 header bits remain after S.
Keep the cache distinction between zero and positive used t.

For the 654-L pattern with 104 header bits, 22 native cells of
which at least 19 are retained, b=31, t=1, u≤1, d≤7, k≤4 and one
ASCII, this gives 15,877,675 visits forward and 74 in reverse.
Both searches exclude the pattern.
