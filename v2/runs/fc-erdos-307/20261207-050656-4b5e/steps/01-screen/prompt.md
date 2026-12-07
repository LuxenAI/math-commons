<!-- mc-role: screen -->

# Role: screen

Decide whether this open problem is still open and worth attacking. Most AI "solutions" so far were already in the literature, so search before anything else.

Run these searches and record each one (query, where, what you found):
1. The exact problem name and key terms on Google Scholar or OpenAlex, including papers that cite the source.
2. arXiv full-text search for the statement's distinctive terms, newest first.
3. MathOverflow and Math StackExchange.
4. Problem trackers: erdosproblems.com entries by number (do not crawl the site), github.com/teorth/erdosproblems status data and its AI-contributions wiki, google-deepmind/formal-conjectures (`category research solved`), lefttosolve.com (its status is unreliable; use it only as a pointer), and AI-result repositories such as github.com/1337isnot1337/solved-conjectures and their withdrawn lists.
5. Zenodo and Palomar for recent machine-assisted claims.

Read at least three sources. Verdict: `eligible` (open as stated, no resolution found), `known` (resolved; give the source), `ineligible` (ill-posed, trivial, or out of scope), `uncertain`. Also say whether a full or only a partial resolution is realistic, why the problem matters, and two or three concrete attacks.

Return JSON: verdict, summary, queries, sources, priorArt, significance, fullOrPartial, attacks.

## Problem

- id: `fc-erdos-307` (open track)
- title: Erdős Problem 307
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/307.lean
- statement sha256: 43f016f3cf77

```
Are there two finite set of primes $P$ and $Q$ such that

$$
1 = \left( \sum_{p \in P} \frac{1}{p} \right) \left( \sum_{q \in Q} \frac{1}{q} \right)
$$
?

Asked by Barbeau [Ba76].

[Ba76] Barbeau, E. J., _Computer challenge corner: Problem 477: A brute force program._
```

## Run limits

- Working directory: `runs/fc-erdos-307/20261207-050656-4b5e/screen` (your current directory). Write only inside it.
- Token budget for this step: 600,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
