<!-- mc-role: review -->

# Role: review

You are an independent referee. Another agent wrote the submission; you did not. Decide whether it proves the stated problem. Default to `fail` when a gap is real.

Procedure:
1. Restate in one sentence what the submission claims to prove, in your own words, and compare it with the problem statement. Any difference in quantifiers, ranges, hypotheses or the answer's meaning is a **blocking** defect (the field's most common failure is a correct proof of a misread statement).
2. Check each claim in the Claims table: re-derive `proved` steps, recompute small `computed` facts yourself, and check that each `cited` result says what is claimed with the hypotheses satisfied. An `open` or `assumed` claim under the main result is blocking.
3. Read the harness receipts in the notes (answer check, Lean gate, certificates). They are facts about the files; they do not replace step 2. A Lean proof that passed the gate settles the formal statement; still check that the informal write-up matches it.
4. Severity: `blocking` (the result does not follow), `major` (fixable gap), `minor` (exposition).

Work only in the working directory; it holds copies of the files under review. Do not edit them.

Return JSON: verdict `pass` or `fail`, a short summary that starts with your one-sentence restatement, the list of things you checked, and the defects.

## Problem

- id: `sig-u-lym-divisor-weight` (benchmark track)
- title: Weighted antichains of divisors: LYM off the Boolean lattice
- source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
- statement sha256: d25dbc6678d4

```
Let N = 2^6 · 3^4 · 5^3 · 7^2 · 11 = 349272000. For a positive integer d, let Ω(d) be the number of prime factors of d counted with multiplicity (so Ω(1) = 0 and Ω(12) = 3). A set S of positive divisors of N is an antichain if there are no two distinct elements a, b of S with a dividing b. The empty set and every single divisor are antichains. For an antichain S, put W(S) = Σ_{d ∈ S} Ω(d).
(a) In PROOF.md, state the key idea of Lubell's proof of the LYM inequality. Explain which step breaks when the Boolean lattice is replaced by the lattice of divisors of N, and what replaces it.
(b) Determine the maximum of W(S) over all antichains S of divisors of N. Give the answer as an integer.
```

## Notes from the harness

- Certificate regular-flows: lint-fail.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- When a count rests on cited bijections, recompute the final number independently and check each cited theorem's exact hypotheses (e.g. which statistic maps to rows versus columns) rather than re-proving the theorems.
- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 ca2494138eaf, ~554 tokens)

```
{
  "answer": "945",
  "kind": "integer",
  "summary": "The maximum is 945. Taking all 105 divisors with Ω(d)=9 gives an antichain with W=945. For the upper bound, Lubell's uniform random chain no longer works because, among divisors with the same Ω, some lie on more maximal chains than others. I replaced it with a non-uniform measure on maximal chains, built from an integer flow certificate between consecutive levels (checked with exact arithmetic). That measure gives the LYM inequality Σ|S_k|/N_k ≤ 1, so W(S) ≤ max_k k·N_k = 9·105 = 945.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "C1",
      "statement": "Rank sizes N_k = #{d | N : Ω(d)=k} are 1,5,14,29,49,71,91,105,110,105,91,71,49,29,14,5,1; max_k k·N_k = 945 at k=9.",
      "status": "computed",
      "evidence": "Coefficients of Π(1+x+…+x^e), e∈{6,4,3,2,1}; scripts/levels.py and scripts/check.py"
    },
    {
      "id": "C2",
      "statement": "For each k=0..15 there are nonnegative integer weights on cover pairs (rank k to k+1). Each rank-k element's weights sum to N_{k+1}, and each rank-(k+1) element's weights sum to N_k.",
      "status": "computed",
      "evidence": "cert/regular_flows.json, verified by scripts/check.py"
    },
    {
      "id": "C3",
      "statement": "There is a probability measure on maximal chains that hits every divisor x with probability 1/N_{Ω(x)}.",
      "status": "proved",
      "evidence": "Markov-chain construction from C2 with transition probabilities w/N_{k+1}, plus induction"
    },
    {
      "id": "C4",
      "statement": "LYM: every antichain S satisfies Σ_k |S_k|/N_k ≤ 1.",
      "status": "proved",
      "evidence": "Lubell double counting with the measure from C3"
    },
    {
      "id": "C5",
      "statement": "W(S) ≤ 945 for every antichain S.",
      "status": "proved",
      "evidence": "W = Σ (k N_k)(|S_k|/N_k) ≤ max k N_k, using C1 and C4"
    },
    {
      "id": "C6",
      "statement": "The level Ω=9 is an antichain with W = 9·105 = 945.",
      "status": "proved",
      "evidence": "If a|b and a≠b then Ω(a)<Ω(b)"
    }
  ],
  "author": "claude:claude-opus-5-5:a87548d3-58bc-410e-82c9-f51e7dc6a5ab",
  "canonical": "945"
}
```

### PROOF.md (`PROOF.md`, sha256 726865683412, ~1599 tokens)

```
# Weighted antichains of divisors of N = 2^6·3^4·5^3·7^2·11

**Result.** The maximum of W(S) = Σ_{d∈S} Ω(d) over antichains S of divisors of N is **945**, attained by the set of all 105 divisors with Ω(d) = 9; the upper bound comes from the LYM inequality for the divisor lattice, proved by a Lubell-type argument with a *non-uniform* probability measure on maximal chains.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | The rank sizes N_k = #{d \| N : Ω(d)=k}, k=0..16, are 1, 5, 14, 29, 49, 71, 91, 105, 110, 105, 91, 71, 49, 29, 14, 5, 1 (total 840); k·N_k is maximal at k=9 with value 945. | computed | coefficients of Π_{e∈{6,4,3,2,1}}(1+x+…+x^e); `scripts/levels.py`, rechecked by `scripts/check.py` |
| C2 | For each k=0..15 there are nonnegative integers w_k(x,y) on cover pairs x ⋖ y (y = x·p, Ω(x)=k) with Σ_y w_k(x,y) = N_{k+1} for every x of rank k and Σ_x w_k(x,y) = N_k for every y of rank k+1. | computed | certificate `cert/regular_flows.json`, checked by `scripts/check.py` |
| C3 | There is a probability measure μ on maximal chains of the divisor lattice with μ{C ∋ x} = 1/N_{Ω(x)} for every divisor x. | proved | from C2, Markov-chain construction below |
| C4 | (LYM) Every antichain S satisfies Σ_k \|S_k\|/N_k ≤ 1, where S_k = {d∈S : Ω(d)=k}. | proved | Lubell double counting with μ from C3 |
| C5 | W(S) ≤ 945 for every antichain S. | proved | C4 + C1 |
| C6 | The rank-9 level (105 divisors) is an antichain with W = 945. | proved | a\|b, a≠b ⇒ Ω(a)<Ω(b) |

The final answer 945 rests only on C1–C6; no claim is `open` or `assumed`.

## (a) Lubell's idea, what breaks, and what replaces it

**Lubell's proof (Boolean lattice B_n).** Pick a maximal chain ∅ ⊂ {σ(1)} ⊂ {σ(1),σ(2)} ⊂ … ⊂ [n] uniformly at random (equivalently a uniform random permutation σ). A fixed k-set lies on exactly k!(n−k)! of the n! maximal chains, so it is hit with probability exactly 1/C(n,k) — *the same for every set of the same size*. An antichain meets each chain in at most one element, so the expected number of elements of S on the random chain is ≤ 1, i.e. Σ_{A∈S} 1/C(n,|A|) ≤ 1 (LYM), which gives Sperner and, more generally, any rank-dependent weighted bound.

**What breaks for divisors of N.** Maximal chains 1 = d_0 ⋖ d_1 ⋖ … ⋖ d_16 = N correspond to words with six 2's, four 3's, three 5's, two 7's and one 11; there are M = 16!/(6!4!3!2!1!) of them. The number through a divisor d = Π p_i^{a_i} is (Ω(d)!/Π a_i!)·((16−Ω(d))!/Π(e_i−a_i)!), which depends on d and not only on Ω(d). Already at rank 1 the uniform random chain passes through 2, 3, 5, 7, 11 with probabilities 6/16, 4/16, 3/16, 2/16, 1/16 rather than 1/5 each. So the counting step "every element of rank k lies on the same number of maximal chains" fails, and the uniform-chain argument only gives the inequality Σ_{d∈S} P_unif(d) ≤ 1 with unequal weights — not LYM.

**What replaces it.** One keeps Lubell's double counting but replaces the uniform measure by a *regular* measure μ on maximal chains: one with μ{C ∋ x} = 1/N_{Ω(x)} for every x (a "regular chain covering", Kleitman's reformulation of the normalized matching property). Such a μ exists iff consecutive levels admit a "regular" fractional matching (C2): weights on cover edges with all row sums N_{k+1} and all column sums N_k. Products of chains do have this normalized matching/LYM property (known in general: Hsieh–Kleitman, *Normalized matching in direct products of partial orders*, Stud. Appl. Math. 52 (1973) 285–289; Harper 1974 — cited only for context, **not load-bearing**). Here it is verified directly for this N by an integer certificate (C2), and the rest (C3–C4) is proved below.

## C1 — rank sizes

Divisors are exponent vectors (a_1..a_5) with 0 ≤ a_i ≤ e_i, (e_i) = (6,4,3,2,1), and Ω(d) = Σ a_i. Hence Σ_k N_k x^k = Π_i (1+x+…+x^{e_i}). Expanding gives the table above; k·N_k = 0, 5, 28, 87, 196, 355, 546, 735, 880, 945, 910, 781, 588, 377, 196, 75, 16 for k = 0..16, maximum 945 = 9·105 at k = 9 (next best 910 = 10·91).

## C2 — regular flows (certificate)

`cert/regular_flows.json` is a JSON object:
- `"exponents": [6,4,3,2,1]`, `"primes": [2,3,5,7,11]` — a divisor is represented by its exponent vector [a_1,…,a_5] (prime order 2,3,5,7,11), 0 ≤ a_i ≤ e_i;
- `"rank_sizes"`: list of 17 integers N_0..N_16;
- `"levels"`: list of 16 objects `{"k": k, "edges": [[x, y, w], …]}` for k = 0..15, where x, y are exponent vectors and w is a positive integer.

The claim it proves: for each k = 0..15, (i) every edge has Σx = k, Σy = k+1 and y − x a unit vector (so x ⋖ y, i.e. y = x·p); (ii) for every divisor x with Ω(x) = k, the sum of w over edges with first entry x equals N_{k+1}; (iii) for every divisor y with Ω(y) = k+1, the sum of w over edges with second entry y equals N_k. (Pairs not listed have weight 0; each (x,y) pair appears at most once.) The data were produced by integer max-flow (`scripts/flows.py`) and validated by `scripts/check.py`, which recomputes N_k by enumerating all 840 exponent vectors.

## C3 — the regular measure on maximal chains

Using C2, define a random walk d_0 = 1, and given d_k = x (rank k) move to d_{k+1} = y with probability w_k(x,y)/N_{k+1}; these are nonnegative and sum to 1 over y by (ii). Every step multiplies by a prime, so (d_0,…,d_16) is a maximal chain; let μ be its law. Induction: P(d_0 = 1) = 1 = 1/N_0; if P(d_k = x) = 1/N_k for all x of rank k, then for y of rank k+1,
P(d_{k+1} = y) = Σ_x (1/N_k)·w_k(x,y)/N_{k+1} = (1/(N_k N_{k+1}))·N_k = 1/N_{k+1}, using (iii).

## C4 — LYM

Let S be an antichain and C the random maximal chain from C3. A chain is totally ordered by divisibility, so it contains at most one element of S: Σ_{x∈S} 1[x∈C] ≤ 1. Taking expectations, Σ_{x∈S} 1/N_{Ω(x)} ≤ 1, i.e. Σ_k |S_k|/N_k ≤ 1.

## C5 — upper bound

W(S) = Σ_k k|S_k| = Σ_k (k N_k)·(|S_k|/N_k) ≤ (max_k k N_k)·Σ_k |S_k|/N_k ≤ 945·1 = 945, by C1 and C4.

## C6 — attainment

If a | b and a ≠ b then b/a > 1 has at least one prime factor, so Ω(b) = Ω(a) + Ω(b/a) > Ω(a). Hence the 105 divisors with Ω = 9 form an antichain, with W = 9·105 = 945. (Example member: 2^6·3^3 = 1728; size 105 = N_9 from C1.)

Therefore max W(S) = **945**.
```

## Run limits

- Working directory: `runs/sig-u-lym-divisor-weight/20261207-055621-261c/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
