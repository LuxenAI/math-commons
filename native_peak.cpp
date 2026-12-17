// Certify the two-character lead limit for declared QR reductions.
// Input from core_native_shift.graph, followed by version inequalities.
#define OMIT_SHIFT_MAIN
#include "core_native_shift.cpp"
#include <array>
#include <deque>
#include <map>
#include <tuple>
#include <unordered_set>

namespace {
struct Label { int page,mode,aligned; };
struct Arc { int from,to,x,y; };
struct Rule { int a,b,c,dx,dy; };
const Rule rules[] = {{19,25,17958,0,0},{143,200,143951,0,2},{143,191,136410,2,2}};
vector<Label> labels;
vector<Arc> arcs;
vector<vector<int>> adj[2];
constexpr int source=0, sink=1, infinity=1000000000;

void build() {
    int count;
    cin>>count;
    for (int i=0;i<count;++i) {
        Word p,c,r,t;
        Label z;
        cin>>p>>c>>r>>t>>z.page>>z.mode>>z.aligned;
        assert(cin && p<512 && r<512 && c<65536 && t<(Word(1)<<32));
        p<<=48;
        r<<=48;
        labels.push_back(z);
        forward_edges[p+c].push_back({r,t,Word(i)});
        reverse_edges[r+t].push_back({p,c,Word(i)});
    }
    // Reuse the complete lead-two successor relation. Here the last
    // edge field names a label, and is never added to the queue key.
    BFS reached(22,false);
    while (!reached.layer.empty()) {
        vector<Word> next;
        ++reached.depth;
        for (Word u:reached.layer)
            visit(u,2,false,[&](Word v,Word){reached.insert(v,next);});
        reached.layer.swap(next);
    }
    unordered_set<Word> live{0};
    vector<Word> work{0};
    for (size_t j=0;j<work.size();++j)
        visit(work[j],2,true,[&](Word v,Word){
            if (reached.get(v)!=INF && live.insert(v).second) work.push_back(v);
        });
    assert(reached.count==2105869 && live.size()==45281 && live.count(PLUS_MINUS));

    using Key=tuple<Word,int,int,int>;
    vector<Key> states{{0,0,0,0},{0,26,13,29},{PLUS_MINUS,15,13,29}};
    map<Key,int> index;
    for (int j=0;j<3;++j) index[states[j]]=j;
    arcs.push_back({source,2,45,45});
    for (size_t j=2;j<states.size();++j) {
        auto [u,page,mode,aligned]=states[j];
        visit(u,2,false,[&](Word v,Word i){
            if (!live.count(v)) return;
            auto [e,m,s]=labels.at(i);
            Key key{v,e,m,s};
            assert(v || key==states[sink]);
            if (!index.count(key)) {
                index[key]=static_cast<int>(states.size());
                states.push_back(key);
            }
            int h=m==8?16:20;
            int x=13+(aligned!=s)*(12+h);
            int y=13+(page!=e)*12+((page!=e || mode!=m)?h:0);
            arcs.push_back({int(j),index.at(key),x,y});
        });
    }
    for (auto& g:adj) g.resize(states.size());
    for (int i=0;i<int(arcs.size());++i) {
        adj[0][arcs[i].from].push_back(i);
        adj[1][arcs[i].to].push_back(i);
    }
    cout<<"Reachable and live "<<reached.count<<" "<<live.size()
        <<" with pages "<<states.size()<<" priced edges "<<arcs.size()<<"\n";
    assert(states.size()==131090 && arcs.size()==379966);
}

// Obtain integral potentials, then independently check all inequalities.
// A simple path always suffices when all cycles have nonnegative weight.
vector<int> potential(const vector<Arc>& edges,int a,int b,bool back) {
    auto& g=adj[back];
    vector<int> d(g.size(),infinity);
    vector<bool> queued(g.size());
    int start=back?sink:source;
    d[start]=0;
    deque<int> todo{start};
    queued[start]=true;
    while (!todo.empty()) {
        int u=todo.front();
        todo.pop_front();
        queued[u]=false;
        for (int i:g[u]) {
            auto e=edges[i];
            int v=back?e.from:e.to;
            int val=d[u]+b*e.y-a*e.x;
            if (val>=d[v]) continue;
            d[v]=val;
            assert(val>=-10000000);
            if (!queued[v]) {
                queued[v]=true;
                todo.push_back(v);
            }
        }
    }
    assert(d[start]==0);
    for (int x:d) assert(x!=infinity);
    for (auto e:edges) {
        int s=back?e.to:e.from, t=back?e.from:e.to;
        assert(d[t]-d[s]<=b*e.y-a*e.x);
    }
    return d;
}

struct Certificate {
    Rule rule;
    vector<Arc> edges;
    vector<int> left,right,minbits;
    explicit Certificate(Rule r):rule(r),edges(arcs) {
        for (auto &e:edges) {
            if (e.x!=13) e.x-=r.dx;
            if (e.y!=13) e.y-=r.dy;
        }
        left=potential(edges,r.a,r.b,false);
        right=potential(edges,r.a,r.b,true);
        minbits=potential(edges,0,1,true);
        assert(left[sink]==r.c && right[source]==r.c);
        cout<<"Minimum "<<r.b<<" Y minus "<<r.a<<" X is "<<r.c<<"\n";
    }

    // A putative counterexample needs X>=target and Y<=budget. Reject
    // unreachable states using the potentials, then search every surviving
    // Y bucket. The terminal may be followed by a fresh shift.
    void exclude(int target,int budget) const {
        int a=rule.a,b=rule.b,limit=b*budget-a*target;
        vector<int> id(left.size(),-1),key;
        for (int i=0;i<int(id.size());++i) {
            if (left[i]+right[i]>limit) continue;
            id[i]=int(key.size());
            key.push_back(i);
        }
        const int n=int(key.size());
        assert(n && id[source]==0 && id[sink]==1);
        vector<vector<Arc>> out(n);
        for (auto e:edges) if (id[e.from]>=0 && id[e.to]>=0)
            out[id[e.from]].push_back({id[e.from],id[e.to],e.x,e.y});

        constexpr int width=46; // positive increments at most 45
        vector<vector<int>> active(width);
        vector<int> best(n*width,-1);
        active[0].push_back(source);
        best[source]=0;
        int terminal_bound=0;
        for (int y=0;y<=budget;++y) {
            int bucket=y%width;
            for (int u:active[bucket]) {
                int x=best[n*bucket+u];
                best[n*bucket+u]=-1;
                assert(x>=0);
                if (u==sink) {
                    int spare=budget-y;
                    int bonus=rule.dx==rule.dy?0:2*(spare/39);
                    terminal_bound=max(terminal_bound,x+spare+bonus);
                }
                for (auto e:out[u==sink?source:u]) {
                    int t=y+e.y,z=x+e.x,j=key[e.to];
                    assert(0<e.y && e.y<width);
                    if (t+minbits[j]>budget || b*t-a*z+right[j]>limit) continue;
                    int& cell=best[n*(t%width)+e.to];
                    if (cell<0) active[t%width].push_back(e.to);
                    cell=max(cell,z);
                }
            }
            active[bucket].clear();
        }
        cout<<"Excluded X >= "<<target<<" at Y <= "<<budget
            <<", states "<<n<<", surviving bound "<<terminal_bound<<"\n";
        assert(terminal_bound<target);
    }
};
}

int main() {
#ifdef NDEBUG
#error Assertions required for this checker
#endif
    build();
    auto low=arcs;
    for (auto& e:low) if (e.y!=13) e.y-=5;
    int narrow=potential(low,0,1,false)[sink];
    assert(narrow==2054);
    cout<<"Narrow lower bound "<<narrow<<"\n";
    vector<Certificate> cert;
    for (auto r:rules) cert.emplace_back(r);
    int total;
    cin>>total;
    for (int i=0;i<total;++i) {
        int rule,x,y;
        cin>>rule>>x>>y;
        assert(cin);
        cert.at(rule).exclude(x,y);
    }
    cin>>ws;
    assert(cin.eof());
}
