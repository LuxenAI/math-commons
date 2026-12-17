// Intersect bounded forward and reverse searches for a QR shift of <=85 cells.
// Emit the exact subgraph vertex set. Distances exclude the first cell.
#define OMIT_SHIFT_MAIN
#include "core_native_shift.cpp"
#include <deque>
#include <set>
struct Peer {
    BFS grid;
    unordered_map<Word,int> remains;
    deque<Word> work;
    Peer(int lg,bool reverse,int steps) : grid(lg,reverse) {
        while (grid.depth<steps) {
            grid.expand(3);
        }
    }
    void add(Word s,int d,int bound) {
        if (grid.get(s)+d>bound) return;
        auto [it,ok]=remains.emplace(s,d);
        if(ok || d<it->second) {
            it->second=d;
            work.push_back(s);
        }
    }
    void complete(int bound) {
        while (!work.empty()) {
            Word s=work.front();work.pop_front();
            int d=remains.at(s);
            visit(s,3,!grid.backwards,[&](Word u,Word mark){add(u,d+1,bound);});
        }
    }
};

int main() {
    Word p,c,r,t;
    while (cin>>p>>c>>r>>t) {
        assert(p<512 && r<512 && c<65536 && t<(Word(1)<<32));
        p<<=48;
        r<<=48;
        forward_edges[p+c].push_back({r,t,0});
        reverse_edges[r+t].push_back({p,c,0});
    }
    assert(cin.eof());
    Peer f(25,false,39), b(25,true,45);
    // Any route of length <=84 can be split at a state in both balls.
    // Walk from all such meetings back to the opener and on to the end.

    int limit=f.grid.depth+b.grid.depth;
    for (size_t i=0;i<f.grid.keys.size();i++) {
        if (!f.grid.distance_plus_one[i]) continue;
        Word s=f.grid.keys[i];
        if(b.grid.get(s)==INF)continue;
        f.add(s,b.grid.get(s),limit);
        b.add(s,f.grid.get(s),limit);
    }
    cout<<f.grid.count<<" "<<b.grid.count<<" "<<f.remains.size()<<"\n";
    f.complete(limit);
    b.complete(limit);
    set<Word> all;
    for (auto [s,d]:f.remains) all.insert(s);
    for (auto [s,d]:b.remains) all.insert(s);

    for(Word s:all) {
        int a=f.grid.get(s),z=b.grid.get(s);
        if (b.remains.count(s))a=min(a,b.remains.at(s));
        if (f.remains.count(s))z=min(z,f.remains.at(s));
        assert(a+z<=limit);
        cout<<s<<" "<<a<<" "<<z<<"\n";
    }
}
