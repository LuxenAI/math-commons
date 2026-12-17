# A size certificate for a specific QR code

Use the [quick start](QUICK.md) for commands or inspect a
[sample certificate](out/text-proof/url.json). The encoder can
write the report with `--proof`. The [replay](text_proof.py)
recreates the image under the pinned settings and checks the
complete JSON and PNG. It fails if either one has changed.
The report includes the text and raw data. The SHA-256 digest
binds it to one PNG and supplies no proof of authorship.

## Independent pricing without packing phases

For an aligned solution ignore implicit guess restrictions, count
overflows and the choice of mask. A closed price at a position
is an integer in bits for each active character set. A new segment
can start there at that price, or after a 12-bit change from the
cheapest eligible closed price. Implicit roots cannot change to
another implicit root. The Latin-1 prefix route must eventually
enter a declared page.

Measure an open segment in **sixths of a bit**. Charge 20 per
digit, 33 per Alphanumeric character, 48 per Byte byte and 78 per
native cell. These reproduce the exact packed body price on
rounding up at the end of each segment. Let E be the entry price
in bits for the current page, H the header and A the new scalar's
charge. At fixed page and mode the best open cost satisfies

    next = min(previous, 6(E + H)) + A.

Discard a mode if it cannot spell this character. Ending a segment
costs ceil(next/6). This replaces all possible starting indices
by their minimum. Future extensions add the same value to each,
and rounding up is monotone. Keep the unrounded value for a
continuation. With the fixed tables, processing time is linear in
text length. The verifier also takes the [six-count bound](TEXT_BOUNDS.md).

For the default route, a disagreement in word boundaries requires
the [forced opening and terminal triple](BLOCK_FLOOR.md). If the
text admits those patterns, additionally allow a differing plan
at the price of the cheapest payload per JavaScript scalar plus
[14 declarations with data openings](QUEUE_FLOOR.md). Take the
lesser of this lower bound and the aligned price, then the greater
of that result and the count bound. With `--declared`, use the
aligned model and allow only Latin-1 as an implicit Byte charset.

If the resulting price exceeds the capacity of the largest
smaller version in each count-width band, every smaller version
is excluded. This test can succeed even if the exact minimum
price remains unresolved. The verifier deliberately leaves the
claim open whenever its inequalities are insufficient. Its scope
is the [specified grammar](TEXT_QR.md), with U+FEFF excluded.

## Replay results

Run `PYTHONPATH=.deps:. python3 -B check_text_proof.py` for the
[checks](out/replay-text-proof.txt). They compare all three bands
against whole-segment enumeration over 974 texts, replay 21
positive certificates, test two gaps and reject an altered report
and an altered PNG. The sample URL takes exactly 263 bits, too
many for 1-L at 152 bits. It fits 2-L with nine bits to spare.
