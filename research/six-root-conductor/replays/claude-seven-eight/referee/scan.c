// Exhaustive scanner: X = core + nfree free roots in mu_N (standard exponents mod N, N even).
// For each X it decides, modulo primes l = 1 (mod N), the number c of units t with
// t(S)/S a root of unity, and reports X when c*phi(M)/phi(N) > bound (M = ratio conductor).
// One-sided: an exact projective symmetry is always a modular one, so nothing above the
// bound is missed; reported X must be re-checked exactly (false positives possible).
// Stage 1 tests only the units of prime order; a subgroup of order >= 6 that is not
// cyclic of order 2^a or 3^a has at least 3 such elements (asserted impossible below).
// usage: scan N nfree bound part nparts symfile core_exps...
//   symfile: lines "t k" = exact projective symmetries of the core (t(S)=zeta^k S), or "-"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint64_t u64; typedef uint32_t u32;
static u64 mulmod(u64 a,u64 b,u64 m){return (unsigned __int128)a*b%m;}
static u64 powmod(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulmod(r,a,m);a=mulmod(a,a,m);e>>=1;}return r;}
static int isprime(u64 n){if(n<2)return 0;u64 ps[]={2,3,5,7,11,13,17,19,23,29,31,37};for(int i=0;i<12;i++){if(n%ps[i]==0)return n==ps[i];}
  u64 d=n-1;int s=0;while(d%2==0){d/=2;s++;}
  for(int i=0;i<12;i++){u64 x=powmod(ps[i],d,n);if(x==1||x==n-1)continue;int ok=0;for(int j=0;j<s-1;j++){x=mulmod(x,x,n);if(x==n-1){ok=1;break;}}if(!ok)return 0;}return 1;}
static u64 gcd64(u64 a,u64 b){while(b){u64 t=a%b;a=b;b=t;}return a;}
static int N,nfree,ncore,n; static long bound;
static int core[32];
static u64 L1,L2; static u32 *pw1,*pw2;
static int nprimesN, primesN[32];
static int *units,nunits; static int *R,nR; // prime-order units
static u32 *tabR; // nR x N
// hash of roots mod L1 -> exponent
static u32 *hkey; static int *hval; static u32 hmask;
static inline u32 hslot(u32 x){return (u32)((x*0x9E3779B97F4A7C15ULL)>>40)&hmask;}
static inline int rootexp(u32 x){u32 s=hslot(x);while(hkey[s]){if(hkey[s]==x+1)return hval[s];s=(s+1)&hmask;}return -1;}
static u64 phi(u64 m){u64 r=m;for(u64 p=2;p*p<=m;p++){if(m%p==0){while(m%p==0)m/=p;r-=r/p;}}if(m>1)r-=r/m;return r;}
static void setup_prime(u64 start,u64 *L,u32 **pw){
  u64 ell=start-(start%N)+1; while(!isprime(ell))ell+=N; *L=ell;
  u64 g=0; for(u64 h=2;h<100000;h++){g=powmod(h,(ell-1)/N,ell);int ok=1;for(int i=0;i<nprimesN;i++)if(powmod(g,N/primesN[i],ell)==1){ok=0;break;}if(ok)break;}
  *pw=malloc(sizeof(u32)*N); u64 x=1; for(int e=0;e<N;e++){(*pw)[e]=(u32)x;x=mulmod(x,g,ell);} }
static inline u64 mm1(u64 a,u64 b){return a*b%L1;}
static u64 inv1(u64 a){ long long t=0,nt=1; long long r=(long long)L1,nr=(long long)a; while(nr){long long q=r/nr; long long x=t-q*nt;t=nt;nt=x; x=r-q*nr;r=nr;nr=x;} if(t<0)t+=(long long)L1; return (u64)t;}
static long long stage1=0,stage2=0,total=0,zeros=0; static long maxpg=0; static long long hist[4096];
static int X[32];
static void full_check(void){
  stage2++;
  u64 s1=0,s2=0; for(int i=0;i<n;i++){s1+=pw1[X[i]];s2+=pw2[X[i]];} s1%=L1;s2%=L2;
  if(s1==0||s2==0){zeros++;printf("ZERO");for(int i=0;i<n;i++)printf(" %d",X[i]);printf("\n");return;}
  u64 iv=inv1(s1); long c=0;
  for(int u=0;u<nunits;u++){int t=units[u];u64 a=0,b=0;for(int i=0;i<n;i++){int e=(int)((long long)t*X[i]%N);a+=pw1[e];b+=pw2[e];}
    a%=L1;b%=L2;int k=rootexp((u32)mm1(a,iv)); if(k<0)continue; if(mulmod(pw2[k],s2,L2)!=b)continue; c++;}
  u64 g=N; for(int i=1;i<n;i++){int d=(X[i]-X[0])%N; if(d<0)d+=N; g=gcd64(g,d);} u64 M=N/g;
  u64 num=(u64)c*phi(M); u64 den=nunits; long pg=(long)(num/den);
  if(pg<4096)hist[pg]++; if(pg>maxpg)maxpg=pg;
  if(pg>bound||num%den){printf("HIT pg=%ld c=%ld M=%llu exps:",pg,c,(unsigned long long)M);for(int i=0;i<n;i++)printf(" %d",X[i]);printf("\n");fflush(stdout);} }
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 2;}
  N=atoi(argv[1]);nfree=atoi(argv[2]);bound=atol(argv[3]);int part=atoi(argv[4]),nparts=atoi(argv[5]);const char*symfile=argv[6];
  ncore=argc-7;for(int i=0;i<ncore;i++)core[i]=((atoi(argv[7+i])%N)+N)%N; n=ncore+nfree;
  if(N%2){fprintf(stderr,"N must be even\n");return 2;}
  {int m=N;for(int p=2;p<=m;p++)if(m%p==0){primesN[nprimesN++]=p;while(m%p==0)m/=p;}}
  setup_prime((1ULL<<31)-4*(u64)N,&L1,&pw1); setup_prime((1ULL<<30)+12345,&L2,&pw2);
  if(L1>=(1ULL<<32)||L2>=(1ULL<<32)||L1==L2){fprintf(stderr,"prime setup\n");return 2;}
  int hs=1;while(hs<8*N)hs<<=1;hmask=hs-1;hkey=calloc(hs,sizeof(u32));hval=calloc(hs,sizeof(int));
  for(int e=0;e<N;e++){u32 x=pw1[e];u32 s=hslot(x);while(hkey[s])s=(s+1)&hmask;hkey[s]=x+1;hval[s]=e;}
  units=malloc(sizeof(int)*N);R=malloc(sizeof(int)*N);
  for(int t=1;t<N;t++)if(gcd64(t,N)==1){units[nunits++]=t;
    // order of t
    int ord=1;long long x=t;while(x!=1){x=x*t%N;ord++;}
    if(ord%27==0||ord%32==0){fprintf(stderr,"element of order %d: stage-1 threshold not rigorous\n",ord);return 2;}
    int pr=ord>1;for(int p=2;p*p<=ord;p++)if(ord%p==0)pr=0; if(pr)R[nR++]=t;}
  tabR=malloc(sizeof(u32)*(size_t)nR*N);
  for(int r=0;r<nR;r++)for(int e=0;e<N;e++)tabR[(size_t)r*N+e]=pw1[(long long)R[r]*e%N];
  // orbit representatives for the first free term
  int *rep=malloc(sizeof(int)*N);for(int e=0;e<N;e++)rep[e]=e; int nsym=0;
  if(strcmp(symfile,"-")){FILE*f=fopen(symfile,"r");if(!f){fprintf(stderr,"symfile\n");return 2;}int t,k;
    while(fscanf(f,"%d %d",&t,&k)==2){nsym++;
      for(int e=0;e<N;e++){int img=(int)((((long long)t*e-k)%N+N)%N);int a=e,b=img;while(rep[a]!=a)a=rep[a];while(rep[b]!=b)b=rep[b];if(a<b)rep[b]=a;else if(b<a)rep[a]=b;}}
    fclose(f);}
  int *reps=malloc(sizeof(int)*N),nreps=0;for(int e=0;e<N;e++){int a=e;while(rep[a]!=a)a=rep[a];if(a==e)reps[nreps++]=e;}
  fprintf(stderr,"N=%d phi=%d primeorder=%d core=%d nfree=%d bound=%ld syms=%d reps=%d L1=%llu L2=%llu\n",N,nunits,nR,ncore,nfree,bound,nsym,nreps,(unsigned long long)L1,(unsigned long long)L2);
  for(int i=0;i<ncore;i++)X[i]=core[i];
  // partial sums: depth d (0..nfree), index r (nR prime-order units) plus the identity
  u64 *P=malloc(sizeof(u64)*(nfree+1)*(nR+1));
  #define PS(d,r) P[(size_t)(d)*(nR+1)+(r)]
  for(int r=0;r<nR;r++){u64 s=0;for(int i=0;i<ncore;i++)s+=tabR[(size_t)r*N+core[i]];PS(0,r)=s%L1;}
  {u64 s=0;for(int i=0;i<ncore;i++)s+=pw1[core[i]];PS(0,nR)=s%L1;}
  if(nfree==0){full_check();}
  else{
    int idx[8]; long long counter=0;
    // depth 0 ranges over reps; deeper levels nondecreasing among themselves
    for(int i0=0;i0<nreps;i0++){
      int f0=reps[i0]; X[ncore]=f0; for(int r=0;r<nR;r++)PS(1,r)=(PS(0,r)+tabR[(size_t)r*N+f0])%L1; PS(1,nR)=(PS(0,nR)+pw1[f0])%L1;
      if(nfree==1){ if((counter++)%nparts!=part)continue; total++;
        u64 s1=PS(1,nR); if(s1==0){full_check();continue;} u64 iv=inv1(s1); int hits=0;
        for(int r=0;r<nR;r++){ if(rootexp((u32)mm1(PS(1,r),iv))>=0){hits++; if(hits>=3)break;} }
        if(hits>=3){stage1++;full_check();}
        continue; }
      // generic nested loops over nfree-1 further terms, nondecreasing
      int d=1; idx[1]=0;
      while(d>=1){
        if(idx[d]>=N){d--; if(d>=1)idx[d]++; continue;}
        int e=idx[d]; X[ncore+d]=e;
        if(d<nfree-1){
          if(d==1){ if((counter++)%nparts!=part){idx[d]++;continue;} }
          for(int r=0;r<nR;r++)PS(d+1,r)=(PS(d,r)+tabR[(size_t)r*N+e])%L1; PS(d+1,nR)=(PS(d,nR)+pw1[e])%L1;
          d++; idx[d]=idx[d-1]; continue; }
        // innermost
        if(nfree==2){ if((counter++)%nparts!=part){idx[d]++;continue;} }
        total++;
        u64 s1=(PS(d,nR)+pw1[e])%L1;
        if(s1==0){full_check();idx[d]++;continue;}
        u64 iv=inv1(s1); int hits=0;
        for(int r=0;r<nR;r++){ u64 v=(PS(d,r)+tabR[(size_t)r*N+e])%L1; if(rootexp((u32)mm1(v,iv))>=0){hits++; if(hits>=3)break;} }
        if(hits>=3){stage1++;full_check();}
        idx[d]++;
      }
    }
  }
  printf("DONE part %d/%d total=%lld stage2=%lld zeros=%lld maxpg=%ld hist(top):",part,nparts,total,stage2,zeros,maxpg);
  int shown=0;for(int v=4095;v>=0&&shown<8;v--)if(hist[v]){printf(" %d:%lld",v,hist[v]);shown++;}
  printf("\n");return 0;}
