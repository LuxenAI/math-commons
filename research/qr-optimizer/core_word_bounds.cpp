// Bidirectional shortest paths for the two-lead reader graph.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U16 = std::uint16_t;
using U32 = std::uint32_t;
using U64 = std::uint64_t;
struct Move {
    U32 prefix;
    U16 first,second,label,body,tag;
};
using Supply = int (*)(U32,U32,U32,Move*);


namespace {
constexpr U32 INF = 60000;
struct Visit {
    U64 k;
    U32 next;
    U16 cost,label,tag;
};

class Graph {
    Supply supply;
    std::unordered_map<U64,std::vector<Move>> cache[3];
    std::unordered_set<U32> pairs;

    const std::vector<Move>& options(U32 kind,U32 p,U32 word) {
        U64 k = (U64(p)<<32) | word;
        auto& table = cache[kind];
        auto it = table.find(k);
        if (it!=table.end()) return it->second;
        Move data[512];
        int n = supply(p,word,kind,data);
        assert(0<=n && n<=512);
        return table.emplace(k,std::vector<Move>(data,data+n)).first->second;
    }

public:
    Graph(Supply f,const U32* data,int n):supply(f),pairs(data,data+n) {}

    template<class F> void adjacent(U64 k,bool reverse,F offer) {
        U32 p = k>>32, q = k;
        int n = (q>>16) ? 2 : q ? 1 : 0;
        // Restore the aligned rotations of a two-entry queue. Singletons
        // and repeated letters give removable copies with no mark.
        if (!p && n==2 && U16(q)!=q>>16) {
            U32 c = reverse ? q>>16 : U16(q);
            for (auto m:options(2,0,c))
                offer((q<<16) | (q>>16),m);
        }
        if (!reverse) {
            for (auto m:options(0,p,U16(q))) {
                if (n==2 && m.second) continue;
                U32 s = m.first | U32(m.second)<<16;
                U64 v = (U64(m.prefix)<<32) | (q>>16) | (s<<(n==2 ? 16 : 0));
                if (v) offer(v,m);
            }
        } else {
            // Undo r C++ outputs. The only implicit two-output inverse
            // outside the explicit tables has a final ASCII scalar.
            for (int r=(n==2); r<=n; ++r) {
                U32 t = r ? (q>>(16*(n-r))) : 0;
                if (r==2 && (p || ((t>>16)>=128 && !pairs.count(t)))) continue;
                for (auto m:options(1,p,t)) {
                    if (!m.first && n>r) continue;
                    U64 v = (U64(m.prefix)<<32) | m.first | (n>r ? q<<16 : 0);
                    if (v) offer(v,m);
                }
            }
        }
    }
};

class Search {
    Graph& g;
    const U16* h;
    U32 limit;
    std::vector<std::vector<U32>> buckets;

    U32 fee(U16 x,U16 y) const {
        return x==y ? 0 : h[y%16]+12*((x>>4)!=(y>>4));
    }

    void offer(U64 k,U16 tag,U16 label,U32 d) {
        if (d>limit) return;
        U32& start = heads[k];
        U32 pos = 0;
        for (U32 i=start; i; i=visits[i].next) {
            const auto& a = visits[i];
            if (a.tag==tag && a.cost+fee(a.label,label)<=d) return;
            if (a.label==label && a.tag==tag) pos=i;
        }
        if (!pos) {
            assert(visits.size() < UINT32_MAX);
            pos = visits.size();
            visits.push_back({k,start,U16(d),label,tag});
            start = pos;
        } else {
            visits[pos].cost = d;
        }
        buckets[d].push_back(pos);
    }

public:
    std::unordered_map<U64,U32> heads;
    std::vector<Visit> visits;
    Search(Graph& g,const U16* h,U32 limit):g(g),h(h),limit(limit),buckets(limit+1),visits(1) {}

    void run(bool back) {
        if (!back) {
            offer(0xb1,0,15*16+13,25+h[13]);
        } else {
            offer(0x8c48,0,26*16+8,51+h[8]+h[13]);
            offer(0x59e3,0,26*16+13,51+h[8]+2*h[13]);
        }
        U32 expanded = 0;
        for (U32 d=0; d<=limit; ++d) {
            for (U32 i:buckets[d]) {
                auto a = visits[i];
                if (a.cost!=d) continue;
                bool dominated = false;
                for (U32 j=heads.at(a.k); j; j=visits[j].next) {
                    const auto& b = visits[j];
                    if (j!=i && b.tag==a.tag && b.cost+fee(b.label,a.label)<=d) {
                        dominated = true;
                        break;
                    }
                }
                if (dominated || d+3>limit) continue;
                ++expanded;
                g.adjacent(a.k,back,[&](U64 k,Move m){
                    U32 cost = d+fee(a.label,m.label)+m.body;
                    // The current target may have been marked earlier.
                    // Alternatively select this label as the first mark.
                    offer(k,a.tag,m.label,cost);
                    if (!a.tag && m.tag) offer(k,m.tag,m.label,cost);
                });
            }
            std::vector<U32>().swap(buckets[d]);
        }
        std::printf("%s limit %u keys %zu visits %zu expansions %u\n",
                    back?"Reverse":"Forward",limit,heads.size(),visits.size()-1,expanded);
        std::fflush(stdout);
    }
};

} // namespace

static void prices(Graph& g,const U16* h,U32 l,U32 r,U32* best) {
    Search a(g,h,l),b(g,h,r);
    a.run(false);
    b.run(true);
    std::fill(best,best+65536,INF);
    for (auto entry:a.heads) {
        auto found = b.heads.find(entry.first);
        if (found==b.heads.end()) continue;
        for (U32 i=entry.second; i; i=a.visits[i].next) {
            auto p=a.visits[i];
            for (U32 j=found->second; j; j=b.visits[j].next) {
                auto q=b.visits[j];
                U32 rebate = 12*((p.label>>4)==(q.label>>4))+(p.label==q.label ? h[p.label%16] : 0);
                U32 cost = p.cost+q.cost-rebate;
                if (bool(p.tag)!=bool(q.tag)) {
                    U16 t = p.tag | q.tag;
                    best[t] = std::min(best[t],cost);
                }
            }
        }
    }
}

// All three bands share the decoder transitions, but no pricing states.
extern "C" void bounds(Supply supply,const U32* pairs,int n,const U16* headers,
                       const U32* limits,U32* results) {
    Graph g(supply,pairs,n);
    for (int b=0;b<3;b++) {
        prices(g,headers+16*b,limits[2*b],limits[2*b+1],results+65536*b);
    }
}
