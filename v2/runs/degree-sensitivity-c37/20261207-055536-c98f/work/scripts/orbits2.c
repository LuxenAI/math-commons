/* orbits2.c : like orbits.c but works level by level with ranked k-subsets (n <= 62),
   and only emits high constraints for sizes d+1..L.

   input (stdin):  n d L ngens  then ngens lines of n integers
   output:
     L <id> <k> <repmask> <orbitlen>
     H <repmask> <size> <orbitlen> <nterms> (<lowid> <coef>)*
   Representatives are the colex-minimal (= smallest integer mask) element of each orbit. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64;
static u64 Cb[64][64];
static int n,d,L,ng; static int perm[64][64];
static u64 rank_(u64 m){ u64 r=0; int i=1; while(m){ int b=__builtin_ctzll(m); r+=Cb[b][i]; i++; m&=m-1; } return r; }
static u64 nextc(u64 c){ u64 t=c|(c-1); return (t+1)|(((~t&-~t)-1)>>(__builtin_ctzll(c)+1)); }
static u64 tab[64][8][256];
static u64 img(int g,u64 x){ u64 y=0; for(int b=0;b<8 && x>>(8*b);b++) y|=tab[g][b][(x>>(8*b))&255]; return y; }
static int32_t *par[64];
static int32_t fr(int32_t *p,int32_t x){ while(p[x]!=x){ p[x]=p[p[x]]; x=p[x]; } return x; }
static int32_t *lowid[64]; /* per level k<=d: id of orbit root, indexed by rank (only valid at roots) */

int main(void){
  if(scanf("%d %d %d %d",&n,&d,&L,&ng)!=4) return 1;
  for(int g=0;g<ng;g++) for(int i=0;i<n;i++) if(scanf("%d",&perm[g][i])!=1) return 1;
  for(int i=0;i<64;i++){ Cb[i][0]=1; for(int j=1;j<=i;j++) Cb[i][j]=Cb[i-1][j-1]+Cb[i-1][j]; }
  for(int g=0;g<ng;g++) for(int b=0;b<8;b++) for(int v=0;v<256;v++){
    u64 r=0; for(int j=0;j<8;j++) if(v>>j&1){ int i=8*b+j; if(i<n) r|=1ULL<<perm[g][i]; } tab[g][b][v]=r; }
  int nl=0;
  for(int k=0;k<=L && k<=n;k++){
    u64 N=Cb[n][k];
    int32_t *p=malloc(sizeof(int32_t)*N); par[k]=p;
    for(u64 r=0;r<N;r++) p[r]=(int32_t)r;
    for(int g=0;g<ng;g++){
      u64 c=(k==0)?0:((1ULL<<k)-1);
      for(u64 r=0;r<N;r++){
        u64 y=img(g,c); int32_t a=fr(p,(int32_t)r), b=fr(p,(int32_t)rank_(y));
        if(a!=b){ if(a<b) p[b]=a; else p[a]=b; }
        if(k>0) c=nextc(c);
      }
    }
    for(u64 r=0;r<N;r++) p[r]=fr(p,(int32_t)r);
    int32_t *cnt=calloc(N,sizeof(int32_t));
    for(u64 r=0;r<N;r++) cnt[p[r]]++;
    if(k<=d){
      lowid[k]=malloc(sizeof(int32_t)*N);
      u64 c=(k==0)?0:((1ULL<<k)-1);
      for(u64 r=0;r<N;r++){
        if(p[r]==(int32_t)r){ lowid[k][r]=nl; printf("L %d %d %llu %d\n",nl,k,(unsigned long long)c,cnt[r]); nl++; }
        if(k>0) c=nextc(c);
      }
    } else {
      /* emit constraints for this level's orbits */
      long long *coef=calloc(nl,sizeof(long long)); int *touched=malloc(sizeof(int)*nl); char *mark=calloc(nl,1);
      u64 c=(1ULL<<k)-1;
      for(u64 r=0;r<N;r++, c=nextc(c)){
        if(p[r]!=(int32_t)r) continue;
        int s=k, nt=0, bits[64], m=0;
        for(int i=0;i<n;i++) if(c>>i&1) bits[m++]=i;
        for(int u=0;u<=d;u++){
          long long w=(long long)Cb[s-u-1][d-u]; if((d-u)&1) w=-w;
          if(u==0){ int id=lowid[0][0]; if(!mark[id]){mark[id]=1;touched[nt++]=id;} coef[id]+=w; continue; }
          u64 cc=(1ULL<<u)-1;
          while(cc < (1ULL<<s)){
            u64 U=0; u64 t=cc; while(t){ int j=__builtin_ctzll(t); U|=1ULL<<bits[j]; t&=t-1; }
            int id=lowid[u][par[u][rank_(U)]];
            if(!mark[id]){mark[id]=1;touched[nt++]=id;} coef[id]+=w;
            cc=nextc(cc);
          }
        }
        int cn=0; for(int q=0;q<nt;q++) if(coef[touched[q]]) cn++;
        printf("H %llu %d %d %d",(unsigned long long)c,s,cnt[r],cn);
        for(int q=0;q<nt;q++){ int id=touched[q]; mark[id]=0; if(coef[id]) printf(" %d %lld",id,coef[id]); coef[id]=0; }
        printf("\n");
      }
      free(coef); free(touched); free(mark); free(p); par[k]=NULL;
    }
    free(cnt);
    fflush(stdout);
  }
  return 0;
}
