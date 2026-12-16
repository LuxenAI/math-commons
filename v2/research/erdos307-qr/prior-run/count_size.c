#include <stdio.h>
#include <stdlib.h>
int P[2000],np=0; double W[2000], SUF[2000][80]; // SUF[i][k] = sum of W[i..i+k-1]
unsigned long long cnt=0;
void rec(int i,int k,double s){ // need k more primes from index>=i, have sum s
  if(k==0){ if(s>2.0-1e-9) cnt++; return; }
  for(int j=i;j<np;j++){ if(s+SUF[j][k]<=2.0-1e-9) break; rec(j+1,k-1,s+W[j]); }
}
int main(int c,char**v){int n=atoi(v[1]);
 for(int x=2;np<1500;x++){int ok=1;for(int d=2;d*d<=x;d++)if(x%d==0){ok=0;break;} if(ok)P[np++]=x;}
 for(int i=0;i<np;i++)W[i]=1.0/P[i];
 for(int i=0;i<np;i++){double s=0;SUF[i][0]=0;for(int k=1;k<80;k++){s+=(i+k-1<np)?W[i+k-1]:0;SUF[i][k]=s;}}
 rec(0,n,0); printf("n=%d count=%llu\n",n,cnt);}
