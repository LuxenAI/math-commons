# Counting single-byte words in reverse intervals

Fix a positive interval of the [declared pressure search](NARROW_L.md)
read from right to left. It retains exactly 76 header bits including
declarations. Denote by h a lower bound on its retained native cells,
by b an upper bound on its non-ASCII Byte words and by t an upper bound
on their total excess above one byte each. One of these is necessary.

* b ≥ 40.
* t ≥ h+1 and b ≥ 26 + ⌈(h+1)/2⌉.
* t ≥ h+2 and b ≥ 17 + ⌈(h+2)/2⌉.

For example h=10, b=19, t=10 is impossible regardless of how many d
or saved openings are available. The checks use the same text, raw
payload and correction level on both sides. Exterior ASCII is allowed.
These are necessary conditions, without any claim that equality can
occur on real inputs.

## An unmatched prefix

In scan order the only possible labels are F S C, with F UTF-8,
S shared Hanzi containing the dot and C a single declared byte page.
This follows from the [start and last group tests](LAST_GROUP.md).
In particular the non-C exits fail by closure, and a strict terminal
crossing is impossible on C. All expanded bytes are high. The initial
lead consists of high bytes, so no ASCII rotation can ever be the
first in this interval. A low base byte is impossible as well.

Let n ≥ h be the actual count of retained S cells and let e be the
length of the unmatched expanded queue when C starts in reverse.
In physical order this queue is a prefix of S followed by F. It can
start in reverse even within a word, since already matched bytes can
end in its interior. All its letters after the intact reversed mark
A4 A1 are complete reversed S cells by [the marked pair](PAIR_L.md).
If f counts the retained UTF-8 scalars, then

    e ≤ n + min(t, 2f).

An S word can add at most one byte to the queue. Every F word can add
at most its excess and at most two bytes. The latter follows from
the catalogue for words with alternatives. Four-byte words have only
their UTF-8 identity and grow the queue by zero. The same inequalities
hold at a crossing start, which leaves fewer bytes unmatched.

## Counting the final C words

Assume b < 40 and use the [synchronized passes](ROUND_PRICE.md).
The [verifier](prefix76.py) filters the reversible C rules to high
bytes and checks the two-mark distances. Only pages 7, 21, 22 and
23 can work. Testing through 50 C words suffices under this assumption.

If e ≤ 2n, everything fits within S. Allow a partial pair then
any Hanzi pairs before the mark in scan order. These are exactly
the relaxed [contained queues](REVERSE_HANZI.md). The relaxed minimum
is 39 C words. A nonempty F adds at least one more, contradicting b < 40.

Otherwise, e ≥ 2n+1. In scan order the overflow consists of a reversed
prefix of UTF-8, then whole reversed S cells through the mark and
beyond it. Permit the UTF-8 prefix to be empty, to begin with a
partial word in scan order and to use the same relaxed byte ranges as
in [the four-segment proof](REVERSE_HANZI.md). Unlike that proof the
mark can follow UTF-8 immediately. Require every intervening cell to
be shared. The two-copy pass recurrence gives these counts.

| C assignment | Contained | Overflow |
|---|---:|---:|
| 7 | >50 | 26 |
| 21 | 45 | 45 |
| 22 | >50 | 17 |
| 23 | 39 | 37 |

Except on page 22 this requires 26 C words or more. Since e ≥ 2n+1,
t ≥ n+1 and 2f ≥ n+1. Page 22 instead preserves an A0 from its
terminal through all of C. That byte cannot occur in S or as the first
physical UTF-8 byte. Thus e ≥ 2n+2, requiring t ≥ n+2 and 2f ≥ n+2.
Adding the respective lower bounds on C and F proves all alternatives.

Run `python3 prefix76.py` after the checks in [README.md](README.md).
The interval search uses `-DQR_PREFIX76`. It also applies the
[reverse 88-bit rule](SHORT_LABELS.md) through d = 15 with
`-DQR_REVERSE88`. Only F S C and unmarked Latin-1 can remain in
that case. Keep the minimum retained S count, reserve three d for
the exit, and restrict C to the four possible pages. The prefix
parser with explicit d is used only when at most one d remains
available before or at the dot.
