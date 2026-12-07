/* PROBE, UNREVIEWED. Written by the r3333 refuter agent on 2026-12-07 (copied from its scratchpad by the
   completeness critic so the screen citation is durable). Usage: gcc -O2 -o cyc r3333_cyclic_search.c && ./cyc N K
   Exhaustive search for cyclic K-colourings of K_N with no monochromatic triangle (colour-permutation
   symmetry broken). Re-run 2026-12-07 01:07 ET: K=4 found at N=43,44; UNSAT at N=42 and 45..51 (N=51: 832003 nodes).
   Not a result: see ../r3333-lower-bound.md, "Refuter check". */
#include <stdio.h>
#include <stdlib.h>
/* Search cyclic 4-colourings of K_n (colour of edge {i,j} depends on min(|i-j|, n-|i-j|))
   with no monochromatic triangle. Distances d=1..n/2. Triangle: residues a,b,a+b nonzero. */
int n, H, K;
int col[64];
long long nodes=0;
static int rd(int x){ x%=n; if(x<0)x+=n; return x<=n-x? x : n-x; }
int ok(int d){ /* check all triangles involving distance d whose other distances are assigned (<=d) */
  int c=col[d];
  for(int a=1;a<=H;a++){ if(col[a]!=c) continue; if(a>d) continue;
    /* triangle with residues d, a, d+a  and d, a, d-a */
    int e1=rd(d+a); if(e1!=0 && e1<=d && col[e1]==c) return 0;
    int e2=rd(d-a); if(e2!=0 && e2<=d && col[e2]==c) return 0;
  }
  return 1;
}
int maxused(int d){int m=-1;for(int i=1;i<d;i++) if(col[i]>m)m=col[i];return m;}
int rec(int d){
  nodes++;
  if(d>H) return 1;
  int m=maxused(d);
  for(int c=0;c<K && c<=m+1;c++){ col[d]=c; if(ok(d) && rec(d+1)) return 1; }
  col[d]=-1; return 0;
}
int main(int argc,char**argv){ n=atoi(argv[1]); K=atoi(argv[2]); H=n/2;
  for(int i=0;i<64;i++) col[i]=-1;
  int r=rec(1);
  printf("n=%d K=%d found=%d nodes=%lld\n",n,K,r,nodes);
  if(r){ for(int d=1;d<=H;d++) printf("%d",col[d]); printf("\n"); }
  return 0; }
