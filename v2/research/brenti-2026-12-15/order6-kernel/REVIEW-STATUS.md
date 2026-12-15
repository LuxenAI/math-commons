# Order 6: review status

**Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.**

- **Claim.** Every minor of order 1 ≤ r ≤ 6 of the Eulerian triangle E(n,k) = A(n+1,k) is ≥ 0, and it is > 0 iff it is admissible. This is the r ≤ 6 case of Brenti's Conjecture 2.12. The exact statement is in [STATEMENT.md](STATEMENT.md). The proof is in [ADDENDUM.md](ADDENDUM.md).
- **Reviewed version.** ADDENDUM.md sha256 `9bf4add451af5cf996de45e2aa7b59db09ffea06d1166a155c0f24a1a62b8e21`. The commit that adds this file contains it.
- **What it builds on.** The order-5 manuscript `../order5/order-kernel/MANUSCRIPT.md` (sha256 `ad652fdc…`, commit 50814a3) and its self-contained L4 proof `supplement/L4-PROOF.md` (`1b01e161…`).
- **Key computation.** `cert_m6_a8.json` (sha256 `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e`) certifies K_{6,8} ≥ 0. It has 18,734 leaves and 29,615,323,530 leaf minors, none negative. Three exact checkers accept it:
  - check6, written in the generator's session;
  - kcheck6, adapted from the order-5 C checker;
  - `verify/`, a blind checker that read only the certificate and the format description.
  The referee re-ran `verify/` in full.

| round | reviewed text | verdict | record |
|---|---|---|---|
| 1 | ADDENDUM.md `128a0022…` | pass, 4 minor defects | [referee/REPORT.md](referee/REPORT.md) |
| 2 | ADDENDUM.md `9bf4add4…` | pass, 3 minor defects | [referee2/round1/REPORT.md](referee2/round1/REPORT.md) |
| critic | `9bf4add4…` | ready for external review; all hashes match | [referee2/CRITIC.md](referee2/CRITIC.md) |

**Known minor errata,** left unfixed so the reviewed hash stays valid:
- The header of the order-5 L4 supplement still says "not reviewed". referee3 round 2 has since accepted it.
- "r ≤ 6" should read "1 ≤ r ≤ 6". At r = 5 the theorem implies the order-5 target; it is not identical to it.
- The reproduction commands in §9 write over the hashed logs. Redirect output to a scratch path instead.
- §8 and §10 predate the round-2 review.
