# Closing two more version 10 prices

Use the [version 10 arithmetic](H350.md) and the [phase and dot
prices](PHASE_PRICES.md). All comparison rules and the level are
fixed. The retained interval tests cover both scan directions.

| Excluded bits | Slack | Maximum s | Profiles | Header patterns | GB tests | New floor |
|---|---:|---:|---:|---:|---:|---:|
| 650 at L | 1,242 | 1,218 | 5,215 | 465 | 98 | 651 |
| 437 at Q | 1,312 | 1,288 | 7,210 | 922 | 58 | 438 |

The new Q run crosses a threshold in the earlier proof. A Numeric
segment of length a costs at least 700 + 50⌈10a/3⌉ − 166a points,
with minimum 702. Alphanumeric costs at least 650 + 50⌈11a/2⌉ − 166a,
with minimum 784. Therefore below 1,404 points there is at most one
neutral segment. There may also be ASCII in Byte mode.

The earlier proof used slack below 1,302 to rule out a neutral
segment and a missing header at the same time. Here that implication
is unnecessary. Enumerate each neutral size and the other ASCII.
Use the single-Numeric endpoint deduction only if all the ASCII
is in that segment and less than 600 points remain after ASCII.
Apply every other arithmetic test without that deduction when 600
or more remain. In every surviving neutral profile the code checks
directly that the retained excess s is below 600. Thus these
profiles cannot lose any header.

The replay checks s below 1,320 for *all* survivors, so there are
still at most four exterior joins. A loss of 28 header bits alone
costs 1,400. All omissions fit the same cases as in the
[two-header calculation](H350.md). No new label exclusion is needed.

Run `python3 expanded_prices.py` after the earlier checks in
[README.md](README.md). The two logs are `out/replay-L650.txt`
and `out/replay-Q437.txt` in the checkpoint. The [460-bit Q
example](HANZI_SWAP.md) gives the updated interval 438–460.
Historical priority has not been verified.
