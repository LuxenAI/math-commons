"""Check that every verbatim quotation in MANUSCRIPT.md that is attributed to
literature/primary-quotes.md occurs there word for word (whitespace and '>' markers normalised)."""
import re
def norm(s): return re.sub(r'\s+', ' ', s.replace('\n>', ' ').replace('> ', ' ')).strip()
ms = norm(open('MANUSCRIPT.md', encoding='utf-8').read())
pq = norm(open('literature/primary-quotes.md', encoding='utf-8').read())
quotes = [
 'A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have nonnegative determinant.',
 'For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of permutations in S_n that have k descents). The following conjecture was first put forward in [25, Conj. 6.10].',
 'Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.',
 'It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP.',
 'F. Brenti, Combinatorics and total positivity, J. Combin. Theory Ser. A, 71 (1995), 175–218.',
 'The Eulerian triangle is totally positive of order 3. Moreover, every admissible minor of order at most 3 is strictly positive.',
 'However, because the AI-generated argument has not been independently verified by hand, we do not regard it as a proof of TP4.',
 'Let M = [M(n, k)]_{0≤k≤n≤N} be a finite lower triangular matrix, and let r ≥ 1 be fixed. Suppose that every admissible minor with consecutive s rows and consecutive s columns is strictly positive for 1 ≤ s ≤ r. Then every admissible minor of M of order at most r is strictly positive. In particular, M is TP_r.',
 'b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b',
]
bad = 0
for q in quotes:
    a, b = norm(q) in ms, norm(q) in pq
    print('OK ' if a and b else 'MISSING ', 'manuscript' if a else '-', 'primary-quotes' if b else '-', q[:60])
    bad += not (a and b)
# every double-quoted span in sections 1.2, 1.3, 6.3, 6.5 attributed to the primary text
for sec, end in (('### 1.2', '### 1.4'), ('### 6.3', '### 6.4'), ('### 6.5', '### 6.6')):
    t = open('MANUSCRIPT.md', encoding='utf-8').read(); t = t[t.index(sec):t.index(end)]
    for q in re.findall(r'"([^"]{25,})"', norm(t)):
        inpq = norm(q) in pq
        print(('OK ' if inpq else 'NOT-IN-PQ ') + sec, q[:70]); bad += (not inpq) and sec != '### 1.2x'
print('mismatches', bad)
