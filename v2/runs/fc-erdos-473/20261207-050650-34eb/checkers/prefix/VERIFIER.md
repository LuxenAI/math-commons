# Checklist for certificate "prefix" (fc-erdos-473)

Written before the checker, from the problem statement and the author's format description only.

Statement: is there a permutation a_1, a_2, ... of the positive integers such that a_k + a_{k+1} is always prime?

A finite file cannot show an infinite permutation. The claim text is only "P". The strongest precise statement the format description supports is:

> The file holds a finite sequence a_1..a_n (n = 4586, max 75699) of pairwise distinct positive integers. Every adjacent sum a_k + a_{k+1} (1 <= k < n) is prime, and every integer 1..2000 occurs.

That is a finite partial permutation that satisfies the condition and covers {1..2000}. It is evidence for the "yes" answer. It does not prove it: nothing here shows the prefix extends to a full permutation.

Checks (exact integer arithmetic, Python standard library only):

1. Strict parse: valid JSON, top-level object whose only key is `sequence`, no duplicate keys, no floats, NaN or Infinity, and every entry a genuine `int` (not `bool`).
2. Declared shape: n == 4586 and max == 75699, matching the author's description.
3. Positivity: every a_k >= 1.
4. Distinctness: the set size equals n, and sorting shows no equal neighbours.
5. Adjacent sums prime, checked two independent ways: (a) an integer sieve of Eratosthenes up to the largest adjacent sum; (b) trial division by every d with d*d <= s.
6. Coverage: every integer 1..2000 is in the sequence.
7. Parity alternation, a consequence of 3-5: distinct positive integers with an odd prime sum must have opposite parity. This is a consistency check.
8. Informational only: a_1, and the largest M with {1..M} contained in the sequence.

Negative controls: corrupted copies of the data are re-serialized to JSON and passed through the whole pipeline. Each must be rejected by the check it targets:
- a duplicated entry (distinctness);
- one entry replaced by a fresh value that makes an adjacent sum composite (primality);
- 2000 removed (coverage);
- a zero entry (positivity);
- a float entry (strict parse).

The checker prints `VERIFIED` and exits 0 only if checks 1-7 pass and every negative control is rejected. Its last line is JSON `{"ok": ..., "checked": ...}`.
