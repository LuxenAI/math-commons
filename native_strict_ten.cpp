// Minimum middle and wide prices at every feasible length and repeat count.
// The source represents a single shift. The opener carries its full price.
#include <algorithm>
#include <cassert>
#include <deque>
#include <iostream>
#include <utility>
#include <vector>
#ifdef NDEBUG
#error Compile with assertions enabled
#endif
using namespace std;
constexpr int inf=1000000;
struct Edge {int u,v,repeat,wide;};
struct Step {int u,v,middle,wide;};

vector<int> distances(int n,int start,const vector<Edge>& edges,bool reverse){
    vector<vector<pair<int,int>>> adj(n);
    for(auto&e:edges){
        int u=reverse?e.v:e.u,v=reverse?e.u:e.v;
        adj[u].emplace_back(v,e.repeat);
    }
    vector<int> dist(n,inf);
    deque<int> queue={start};
    dist[start]=0;
    while(!queue.empty()){
        int u=queue.front();queue.pop_front();
        for(auto [v,c]:adj[u])if(dist[u]+c<dist[v]){
            dist[v]=dist[u]+c;
            if(c)queue.push_back(v);else queue.push_front(v);
        }
    }
    for(int u=0;u<n;u++)for(auto [v,c]:adj[u])assert(dist[v]<=dist[u]+c);
    assert(dist[start]==0);
    return dist;
}

int main(){
    ios::sync_with_stdio(false);
    int n,end,length;
    assert(cin>>n>>end>>length);
    // The independently generated lead-two graph starts at nine
    // repeats. Replay twelve layers on that graph as a cross-check.
    const bool two=n==130521;
    const int cap=two?12:10, first=two?9:8;
    assert((two || n==867504) && end>0 && end<n && length==(two?769:1819));
    int u,v,d,w;
    vector<Edge> edges;
    while(cin>>u){
        assert(cin>>v>>d>>w);
        assert(0<=u && u<n && u!=end && 0<v && v<n && (d==0 || d==1));
        assert(w==13 || w==29 || w==33 || w==41 || w==45);
        edges.push_back({u,v,d,w});
    }
    assert(cin.eof() && edges.size()==(two?378347:2555458));
    auto f=distances(n,0,edges,false),g=distances(n,end,edges,true);
    assert(f[end]==first && g[0]==first);
    // At u retain only repeat counts in [f[u],cap-g[u]].
    vector<int> base(n);
    int states=0;
    for(int i=0;i<n;i++){
        base[i]=states-f[i];
        states+=max(0,cap+1-f[i]-g[i]);
    }
    vector<Step> steps;
    for(auto&e:edges)for(int i=f[e.u];i+e.repeat+g[e.v]<=cap;i++){
        assert(i+e.repeat>=f[e.v] && i+g[e.u]<=cap);
        int a=base[e.u]+i,b=base[e.v]+i+e.repeat;
        assert(0<=a && a<states && 0<=b && b<states);
        // A continued segment costs 13. Every new header is two bits
        // shorter at middle widths, including one without a new ECI.
        steps.push_back({a,b,e.wide-2*(e.wide>13),e.wide});
    }
    assert(states==(two?6074:946109) && steps.size()==(two?14691:1782833) && base[0]==0);
    vector<int> M(states,inf),W=M,nextM=M,nextW=M;
    M[0]=W[0]=0;
    for(int t=1;t<=length;t++){
        fill(nextM.begin(),nextM.end(),inf);
        fill(nextW.begin(),nextW.end(),inf);
        for(auto&e:steps){
            nextM[e.v]=min(nextM[e.v],M[e.u]+e.middle);
            nextW[e.v]=min(nextW[e.v],W[e.u]+e.wide);
        }
        for(int j=first;j<=cap;j++){
            int k=base[end]+j;
            assert((nextM[k]==inf)==(nextW[k]==inf));
            if(nextM[k]==inf)continue;
            assert((t-j)%2==1 && 13*t<=nextM[k] && nextM[k]<=nextW[k] && nextW[k]<=45*t);
            cout<<t<<" "<<j<<" "<<nextM[k]<<" "<<nextW[k]<<"\n";
        }
        nextM.swap(M);nextW.swap(W);
    }
}
