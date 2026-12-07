// Brute force: count connected labelled graphs on n vertices in which every block
// is a complete graph or an odd cycle (Gallai trees). Independent of the EGF.
#include <stdio.h>
#include <stdlib.h>
int n, adj[16][16], disc[16], low[16], tim, stk[64][2], sp, ok;
void checkblock(int eu,int ev){ // pop edges until (eu,ev); check block
  int vs[16]={0}, m=0, cnt=0; int deg[16]={0};
  while(1){ int a=stk[sp-1][0], b=stk[sp-1][1]; sp--; m++;
    if(!vs[a]){vs[a]=1;cnt++;} if(!vs[b]){vs[b]=1;cnt++;}
    deg[a]++;deg[b]++;
    if(a==eu&&b==ev) break; }
  if(m==cnt*(cnt-1)/2) return; // complete
  if(m==cnt && cnt%2==1){ // cycle block with odd length (2-connected, m==cnt => cycle)
    return; }
  ok=0;
}
void dfs(int u,int p){ disc[u]=low[u]=++tim;
  for(int v=0;v<n;v++) if(adj[u][v]){
    if(!disc[v]){ stk[sp][0]=u;stk[sp][1]=v;sp++; dfs(v,u);
      if(low[v]<low[u]) low[u]=low[v];
      if(low[v]>=disc[u]) checkblock(u,v);
    } else if(v!=p && disc[v]<disc[u]){ stk[sp][0]=u;stk[sp][1]=v;sp++; if(disc[v]<low[u]) low[u]=disc[v]; }
  }}
int main(int argc,char**argv){ n=atoi(argv[1]); int E=n*(n-1)/2; int eu[64],ev[64],k=0;
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){eu[k]=i;ev[k]=j;k++;}
  long long tot=0, conn=0;
  for(long long mask=0;mask<(1LL<<E);mask++){
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)adj[i][j]=0;
    for(int e=0;e<E;e++) if(mask>>e&1){adj[eu[e]][ev[e]]=adj[ev[e]][eu[e]]=1;}
    for(int i=0;i<n;i++)disc[i]=0; tim=0; sp=0; ok=1; dfs(0,-1);
    if(tim<n) continue; conn++;
    if(ok) tot++;
  }
  printf("n=%d connected=%lld gallai=%lld\n",n,conn,tot);
}
