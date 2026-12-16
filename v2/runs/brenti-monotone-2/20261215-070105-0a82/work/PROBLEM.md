# Brenti's monotonicity conjecture for Eulerian minors of size one and two

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.13 says that sliding a solid (consecutive rows and consecutive columns) block of the triangle down by one row never decreases its determinant. Prove this for blocks of size one and two, for every starting row $n\ge0$ and column $c\ge0$:

1. $E(n,c)\le E(n+1,c)$;
2. $E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c);\le;E(n+1,c)E(n+2,c+1)-E(n+1,c+1)E(n+2,c)$.

The Lean statement defines $E$ by the descent recurrence above.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
