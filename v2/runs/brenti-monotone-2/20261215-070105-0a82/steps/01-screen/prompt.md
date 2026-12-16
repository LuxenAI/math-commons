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

- id: `brenti-monotone-2` (open track)
- title: Brenti's monotonicity conjecture for Eulerian minors of size one and two
- source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
- statement sha256: 24193b7a701b

```
Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.13 says that sliding a solid (consecutive rows and consecutive columns) block of the triangle down by one row never decreases its determinant. Prove this for blocks of size one and two, for every starting row $n\ge0$ and column $c\ge0$:

1. $E(n,c)\le E(n+1,c)$;
2. $E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c);\le;E(n+1,c)E(n+2,c+1)-E(n+1,c+1)E(n+2,c)$.

The Lean statement defines $E$ by the descent recurrence above.
```

## Run limits

- Working directory: `runs/brenti-monotone-2/20261215-070105-0a82/screen` (your current directory). Write only inside it.
- Token budget for this step: 600,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
