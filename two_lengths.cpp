// Price frontiers by interval length. See TWO_LENGTHS.md.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
#ifdef NDEBUG
#error Keep assertions enabled
#endif

using namespace std;
struct Edge { int v,dx,dy,len; };
using Row = vector<pair<int,int>>; // Paired cost and negative copy cost.

size_t compact(Row& q) {
    sort(q.begin(),q.end());
    int record=0;
    size_t k=0;
    for (auto [y,x]:q) {
        if (x>=record) continue;
        record=x;
        q[k++]={y,x};
    }
    return k;
}

int main() {
    int n,first,x,y,cap,limit;
    cin>>n>>first>>x>>y>>cap>>limit;
    assert(cin && n>0 && first>=1 && first<=2 && x>0 && y>0 && cap<=110);
    vector<vector<Edge>> g(n);
    vector<bool> end(n);
    vector<int> dist(n,cap+1);
    for (int i=0;i<n;++i) {
        int terminal,z;
        cin>>terminal>>z;
        assert(cin && z>=0 && (!terminal || !z));
        end[i]=terminal;
        if (terminal) dist[i]=0;
        while (z--) {
            Edge e;
            cin>>e.v>>e.dx>>e.dy>>e.len;
            assert(cin && e.v>=0 && e.v<n && 1<=e.len && e.len<=4);
            assert(e.dx>=0 && e.dx<=64 && e.dy>0);
            g[i].push_back(e);
        }
    }
    // Lower bound on length remaining. Check the triangle inequalities.
    for (bool more=true;more;) {
        more=false;
        for (int i=n-1;i>=0;--i)
            for (const Edge& e:g[i])
                if (dist[i]>e.len+dist[e.v]) {
                    more=true;
                    dist[i]=e.len+dist[e.v];
                }
    }
    for (int i=0;i<n;++i)
        for (const Edge& e:g[i]) assert(dist[i]<=e.len+dist[e.v]);
    // Every edge advances between one and four units.
    vector<vector<Row>> dp(5,vector<Row>(n));
    dp[first%5][0].push_back({y,-x});
    for (int i=first;i<=cap;++i) {
        Row complete;
        for (int u=0;u<n;++u) {
            Row& q=dp[i%5][u];
            if (q.empty()) continue;
            auto size=compact(q);
            if (end[u]) complete.insert(complete.end(),q.begin(),q.begin()+size);
            for (const Edge& e:g[u]) {
                if (i+e.len+dist[e.v]>cap) continue;
                Row& r=dp[(i+e.len)%5][e.v];
                for (size_t j=0;j<size;++j) {
                    auto [b,a]=q[j];
                    // Retain an overflow bin to recover unconditional maxima.
                    r.emplace_back(min(limit+1,b+e.dy),a-e.dx);
                }
            }
            q.clear();
        }
        auto count=compact(complete);
        for (size_t j=0;j<count;++j)
            cout<<i<<' '<<complete[j].first<<' '<<-complete[j].second<<'\n';
    }
}
