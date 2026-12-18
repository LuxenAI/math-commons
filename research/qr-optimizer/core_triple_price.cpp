// Reuse the exact distance search. Only shortest layered edges reach Python.
#include "core_triple_length.cpp"

using ReportArc = void (*)(U32,U32,U32,U32,U32,U32,U32);

namespace {
ReportArc report;

U32 tag(const Search& x, U64 v) {
    return x.g.codes[prefix(v)] | (U32(v>>63)<<31);
}

// Start at the sole meeting and walk toward each endpoint. Include
// every edge whose predecessor has exactly one less unit of distance.
void reach(Search& x, bool reverse, int steps, U64 key) {
    std::unordered_set<U64> layer{key};
    for (int d=steps; d>0; --d) {
        std::unordered_set<U64> next;
        for (U64 v : layer) {
            x.g.next(v,!reverse,[&](U64 z) {
                for (U64 u : {z,z | FLAG}) {
                    if (U16(u>>32) && !(u & FLAG))
                        continue;
                    if (bool(v & FLAG)!=bool((u & FLAG) || U16(v>>32)))
                        continue;
                    if ((reverse ? x.back : x.front).cost(u)!=d-1)
                        continue;
                    next.insert(u);
                    // Always report arcs in forward text order.
                    U64 a = reverse ? v : u;
                    U64 b = reverse ? u : v;
                    U32 i = reverse ? x.best-d : d-1;
                    report(i,tag(x,a),U32(a),U16(a>>32),
                             tag(x,b),U32(b),U16(b>>32));
                }
            });
        }
        assert(!next.empty());
        layer.swap(next);
    }
}
}

extern "C" void callback(ReportArc r) { report = r; }

extern "C" int dag(int forward, int reverse, int lg, int approach, Supply supply,
                   const U32* pairs, int count, U32* out) {
    assert(!approach && lg==23 && forward==34 && reverse==32 && report);
    Search x(lg,supply,pairs,count);
    if (!x.bfs(reverse,true,false))
        return -1;
    x.g.memo[1].clear();
    if (!x.bfs(forward,false,false))
        return -1;
    int n = x.emit(out);
    assert(x.meetings[0].size()+x.meetings[1].size()==1 && n==forward+reverse);
    reach(x,false,forward,x.target);
    reach(x,true,reverse,x.suffix);
    return n;
}
