// Enumerate all E subset of primes<=Y with sum_{E} 1/p < S_Y - 2 (+1e-9 slack),
// i.e. all U = primes<=Y minus E with sum_U 1/p > 2 (superset, safe).
// Print U (as excluded mask) when every odd p in U has prod_{r in U, r!=p} r a QR mod p.
#include <stdio.h>
#include <stdlib.h>
typedef unsigned __int128 u128;
#include "params.h"
static double W[N];
static unsigned long long nodes=0, surv=0;
static void out(u128 E){ surv++; printf("E");
  for(int j=0;j<N;j++) if((E>>j)&1) printf(" %d",PR[j]); printf("\n"); fflush(stdout);}
static void rec(int i,double b,u128 E,u128 v){
  nodes++;
  {u128 f=(v&~E)&ODD; printf("%016llx%016llx %016llx%016llx\n",(unsigned long long)(E>>64),(unsigned long long)E,(unsigned long long)(f>>64),(unsigned long long)f);}
  for(int j=i;j<N;j++){ if(W[j]<b) rec(j+1,b-W[j],E|((u128)1<<j),v^COL[j]); }
}
int main(int argc,char**argv){
  init(); for(int j=0;j<N;j++) W[j]=1.0/PR[j];
  // optional split: argv[1]=k, argv[2]=m -> only top-level branch index set with (index % m == k); branch -1 = empty E handled by k==0
  int k=argc>2?atoi(argv[1]):0, m=argc>2?atoi(argv[2]):1;
  u128 v=RR;
  if(k==0){ nodes++; if(((v)&ODD)==0) out(0); }
  for(int j=0;j<N;j++) if(j%m==k && W[j]<BUDGET) rec(j+1,BUDGET-W[j],(u128)1<<j,v^COL[j]);
  fprintf(stderr,"nodes=%llu survivors=%llu\n",nodes,surv);
  return 0;
}
