#include <stdio.h>
int n=14,w[15];long long cnt=0,tot=0;
int lis(int dec){int t[15],len=0;for(int i=1;i<=n;i++){int v=dec?-w[i]:w[i];int lo=0,hi=len;while(lo<hi){int m=(lo+hi)/2;if(t[m]<v)lo=m+1;else hi=m;}t[lo]=v;if(lo==len)len++;}return len;}
void rec(int fx){int i=1;while(i<=n&&w[i])i++;if(i>n){tot++;if(fx==2&&lis(0)==4&&lis(1)==5)cnt++;return;}
 w[i]=i;rec(fx+1);w[i]=0;
 for(int j=i+1;j<=n;j++)if(!w[j]){w[i]=j;w[j]=i;rec(fx);w[i]=w[j]=0;}}
int main(){rec(0);printf("%lld involutions, count %lld\n",tot,cnt);}
