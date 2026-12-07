/* orbits.c : orbits of a permutation group G on all subsets of [n] (n <= 27),
   and, for every orbit of sets of size > d, the linear form expressing the
   degree-<=d extension value P(S) in terms of the orbit values of sets of size <= d:

     P(S) = sum_{U subset S, |U|<=d} (-1)^{d-|U|} C(|S|-|U|-1, d-|U|) f(U).

   input (stdin):  n d ngens  then ngens lines of n integers (images of 0..n-1)
   output (stdout):
     L <id> <size k> <repmask> <orbitlen>          for each orbit with k<=d
     H <repmask> <size> <orbitlen> <nterms> (<lowid> <coef>)*   for each orbit with size>d
   Low orbit ids are numbered in order of increasing min-representative.        */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int32_t *par;
static int32_t findr(int32_t x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x];} return x; }

int main(void){
  int n,d,ng; if(scanf("%d %d %d",&n,&d,&ng)!=3) return 1;
  int perm[64][32];
  for(int g=0;g<ng;g++) for(int i=0;i<n;i++) if(scanf("%d",&perm[g][i])!=1) return 1;
  uint32_t N=1u<<n;
  par=malloc(sizeof(int32_t)*N);
  for(uint32_t x=0;x<N;x++) par[x]=x;
  /* byte tables */
  int nb=(n+7)/8;
  static uint32_t tab[64][4][256];
  for(int g=0;g<ng;g++) for(int b=0;b<nb;b++) for(int v=0;v<256;v++){
    uint32_t r=0; for(int j=0;j<8;j++) if(v>>j&1){ int i=8*b+j; if(i<n) r|=1u<<perm[g][i]; }
    tab[g][b][v]=r; }
  for(int g=0;g<ng;g++) for(uint32_t x=0;x<N;x++){
    uint32_t y=0; for(int b=0;b<nb;b++) y|=tab[g][b][(x>>(8*b))&255];
    int32_t a=findr(x), c=findr(y); if(a!=c){ if(a<c) par[c]=a; else par[a]=c; } }
  for(uint32_t x=0;x<N;x++) par[x]=findr(x); /* root = min element of orbit */
  int32_t *orbsz=calloc(N,sizeof(int32_t));
  for(uint32_t x=0;x<N;x++) orbsz[par[x]]++;
  int32_t *lowid=malloc(sizeof(int32_t)*N); int nl=0;
  for(uint32_t x=0;x<N;x++){ lowid[x]=-1; }
  for(uint32_t x=0;x<N;x++) if(par[x]==(int32_t)x && __builtin_popcount(x)<=d){
    lowid[x]=nl++; printf("L %d %d %u %d\n",lowid[x],__builtin_popcount(x),x,orbsz[x]); }
  long long C[40][40]; memset(C,0,sizeof C);
  for(int i=0;i<40;i++){ C[i][0]=1; for(int j=1;j<=i;j++) C[i][j]=C[i-1][j-1]+C[i-1][j]; }
  long long *coef=calloc(nl,sizeof(long long));
  int *touched=malloc(sizeof(int)*nl); char *mark=calloc(nl,1);
  for(uint32_t S=0;S<N;S++){
    if(par[S]!=(int32_t)S) continue;
    int s=__builtin_popcount(S); if(s<=d) continue;
    int nt=0;
    int bits[32],m=0; for(int i=0;i<n;i++) if(S>>i&1) bits[m++]=i;
    /* enumerate subsets of size <=d via Gosper on index sets */
    for(int u=0;u<=d;u++){
      long long w=C[s-u-1][d-u]; if((d-u)&1) w=-w;
      if(u==0){ int id=lowid[0]; if(!mark[id]){mark[id]=1; touched[nt++]=id;} coef[id]+=w; continue; }
      uint32_t c=(1u<<u)-1;
      while(c < (1u<<s)){
        uint32_t U=0; for(int j=0;j<s;j++) if(c>>j&1) U|=1u<<bits[j];
        int id=lowid[par[U]];
        if(!mark[id]){mark[id]=1; touched[nt++]=id;} coef[id]+=w;
        uint32_t t=c|(c-1); c=(t+1)|(((~t&-~t)-1)>>(__builtin_ctz(c)+1));
      }
    }
    /* compact: count nonzero */
    int cnt=0; for(int k=0;k<nt;k++) if(coef[touched[k]]) cnt++;
    printf("H %u %d %d %d",S,s,orbsz[S],cnt);
    for(int k=0;k<nt;k++){ int id=touched[k]; mark[id]=0; if(coef[id]){ printf(" %d %lld",id,coef[id]); coef[id]=0; } }
    printf("\n");
    /* clear any touched that became zero (already zero) */
  }
  return 0;
}
