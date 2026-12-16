# Brenti's monotonicity conjecture for solid Eulerian minors of size three

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

For $n,c\ge0$ let $S(n,c)=\det\big(E(n+i,c+j)\big)_{0\le i,j\le 2}$, the solid $3\times3$ minor on rows $n,n+1,n+2$ and columns $c,c+1,c+2$. Brenti's Conjecture 2.13 at size three asserts $S(n,c)\le S(n+1,c)$ for every $n,c\ge0$. Prove it.

The Lean statement defines $E$ by the descent recurrence above and $S$ by cofactor expansion.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
