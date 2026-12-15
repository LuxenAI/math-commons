#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define MAXN 64
typedef long double R;
R F[MAXN][MAXN]; // E(n,k)/(n+1)!
int N, ORD;
R det(R a[5][5], int m){
  R d=1;
  for(int c=0;c<m;c++){int p=c; for(int r=c+1;r<m;r++) if(fabsl(a[r][c])>fabsl(a[p][c])) p=r;
    if(a[p][c]==0) return 0;
    if(p!=c){for(int j=0;j<m;j++){R t=a[p][j];a[p][j]=a[c][j];a[c][j]=t;} d=-d;}
    d*=a[c][c];
    for(int r=c+1;r<m;r++){R f=a[r][c]/a[c][c]; for(int j=c;j<m;j++) a[r][j]-=f*a[c][j];}
  }
  return d;
}
int main(int argc,char**argv){
  N=atoi(argv[1]); ORD=atoi(argv[2]);
  // E via recurrence scaled: F(n,k)=E(n,k)/(n+1)!
  static R E[MAXN][MAXN];
  for(int n=0;n<=N;n++)for(int k=0;k<=N;k++)E[n][k]=0;
  E[0][0]=1;
  for(int n=1;n<=N;n++)for(int k=0;k<=n;k++){
    R v=(k+1)*E[n-1][k]; if(k>0) v+=(n-k+1)*E[n-1][k-1]; E[n][k]=v/(n+1);}
  int a[5],b[5]; R best=1e300; int ba[5],bb[5]; long cnt=0,neg=0;
  // enumerate
  int m=ORD;
  // generic combination enumeration
  int A[5],B[5];
  for(int i=0;i<m;i++)A[i]=i;
  while(1){
    for(int i=0;i<m;i++)B[i]=i;
    while(1){
      int ok=1; for(int i=0;i<m;i++) if(B[i]>A[i]) ok=0;
      if(ok){
        R M[5][5]; R norm=1;
        for(int i=0;i<m;i++){R s=0; for(int j=0;j<m;j++){M[i][j]=E[A[i]][B[j]]; s+=M[i][j]*M[i][j];} norm*=sqrtl(s);} 
        R d=det(M,m)/norm; cnt++;
        if(d<0) neg++;
        if(d<best){best=d; for(int i=0;i<m;i++){ba[i]=A[i];bb[i]=B[i];}}
      }
      int i=m-1; while(i>=0 && B[i]==A[m-1]-(m-1-i)) i--; // B up to A[m-1]
      if(i<0) break; B[i]++; for(int j=i+1;j<m;j++)B[j]=B[j-1]+1;
    }
    int i=m-1; while(i>=0 && A[i]==N-(m-1-i)) i--;
    if(i<0) break; A[i]++; for(int j=i+1;j<m;j++)A[j]=A[j-1]+1;
  }
  printf("N=%d ord=%d count=%ld neg=%ld min normalized=%Lg at rows",N,m,cnt,neg,best);
  for(int i=0;i<m;i++)printf(" %d",ba[i]); printf(" cols"); for(int i=0;i<m;i++)printf(" %d",bb[i]); printf("\n");
}
