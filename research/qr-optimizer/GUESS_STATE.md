# Checking implicit Byte encodings with bounded state

The [text encoder](text_qr.py) first tries each route without enforcing
the two readers’ encoding guesses. When a candidate fails, refinement
must check each unmarked Byte segment. Without an ECI it must also
check all Byte data concatenated, omitting intervening packed and
native data. The [pinned heuristic](guess.py) defines both checks.

Keeping the actual concatenation can be exponential. Take 1,024
copies of A0 followed by ¡ on the Latin-1 route. Within each pair,
put either the A or the 0 in Byte mode and the other in Alphanumeric.
Every such prefix passes the segment checks, yielding at least
2^1024 distinct Byte histories. The cheapest unchecked route
leaves ¡ alone and fails its guess. The checked route moves ten
ASCII characters into that Byte segment, giving 11,334 data bits
in versions 27–40. Both readers accept the image.

## What must be remembered

[guess_state.py](guess_state.py) keeps a parser state and one score
per check. The parser state records all-ASCII, failure, or how
many UTF continuation bytes are still needed, using exactly the
high-byte rule in the guess. It also records whether Shift JIS
needs a trail byte, the last run of pair or Katakana tokens up to
length two, and the count of Katakana tokens up to three. For a
count of two it distinguishes adjacency. A run of three or a byte
in 128–159 sets a flag that settles the Shift JIS preference if
the tokenization finishes successfully. An invalid tokenization
cannot recover. Thus even when a segment or aggregate stops in
the middle of a possible word, the parser determines how any
future bytes will affect the checks.

The score is ten times the number of bytes in 160–191 or equal
to 215 or 247, minus total bytes. Once the preceding tests leave
the density test decisive, Shift JIS needs score ≥ 0 and Latin-1
needs score < 0. All-ASCII is neutral. The UTF-8 route always
passes this heuristic. The Latin-1 prefix before an ECI needs
only the segment check.

For identical parser states, each subsequent word adds the same
amount to both scores until a score becomes irrelevant or the
segment closes. A cheaper or equal prefix dominates when both
scores are at least as favorable to the chosen assignment. Sorting
by price and one score, then taking prefix minima of the other
score, implements this comparison. Continuing and splitting
adjacent Byte segments both remain available.

## Discarding irrelevant score differences

Orient scores so larger is better. Fix the parser state and
consider each possible future at which the current check might
end. It will either always accept, always reject, or accept above
an inclusive threshold on the current score. For the open segment,
consider every contiguous initial run of remaining Byte words,
including stopping now. For the aggregate, consider subsequences
containing all words that have no other mode. These sets include
every legal continuation, even when some choices are infeasible
because of other checks.

A backward pass records whether unconditional success is possible
and the least and greatest finite thresholds. To prepend a Byte
word, advance the parser and subtract that word’s score increment
from the successor thresholds. Combine alternatives by taking
their union’s extremes. For scores above the greatest threshold,
keeping the greatest suffices. Below the least, use one less than
the least. If no threshold exists the score is irrelevant.
A state with no possible success can be discarded. These operations
preserve every future acceptance decision.

For n input scalars the finite parser has a constant number of
states. The two scores each take O(n) integer values. This gives
O(n²) states per position and O(n³ log n) time including the
dominance pass, with ordinary constant-time dictionary operations.
The linked paths can retain up to O(n³) nodes across all positions.
The bound applies to this text-only search. It leaves the prescribed
raw-byte search unchanged.

## Replay

After [setup](README.md), run `PYTHONPATH=.deps:. python3 -B check_guess_state.py`.
The [checker](check_guess_state.py) compares against 126,441
raw byte strings, including every one- and two-byte word. It
independently enumerates complete segments for 13,356 short
route tests. Four long ambiguous inputs trigger refinement.
Three yield verified images and one has no admissible route
on the chosen assignment.
