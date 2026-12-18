// Recover all routes up to eleven steps longer than the shortest bridge.
#include "core_triple_length.cpp"

using Send = void (*)(U32,U32,U32,U32,U32,U32,U32,U32);

namespace {
Send report;

void edge(const Search& x, U32 part, U32 i, U64 a, U64 b) {
    auto tag = [&](U64 v) { return x.g.codes[prefix(v)] | (U32(v>>63)<<31); };
    report(part,i,tag(a),U32(a),U16(a>>32),tag(b),U32(b),U16(b>>32));
}

// Distance is a necessary condition. Exact reachability, flags and
// declaration charges are checked by the subsequent layered program.
void layers(Search& x, bool reverse, int steps, std::unordered_set<U64> layer) {
    for (int d=steps; d>0; --d) {
        std::unordered_set<U64> next;
        for (U64 v : layer) {
            x.g.next(v,!reverse,[&](U64 z) {
                for (U64 u : {z,z | FLAG}) {
                    if (U16(u>>32) && !(u & FLAG))
                        continue;
                    if (bool(v & FLAG)!=bool((u & FLAG) || U16(v>>32)))
                        continue;
                    if ((reverse ? x.back : x.front).cost(u)>d-1)
                        continue;
                    next.insert(u);
                    if (reverse)
                        edge(x,steps,steps-d,v,u);
                    else
                        edge(x,0,d-1,u,v);
                }
            },true);  // A copy that leaves the state intact still uses one step.
        }
        layer.swap(next);
    }
}
}

extern "C" void callback(Send f) { report = f; }

extern "C" int curve(int forward, int reverse, int lg, int approach, Supply supply,
                     const U32* pairs, int count, U32* out) {
    assert(!approach && forward==39 && report);
    assert((reverse==36 && lg==25) || ((reverse==37 || reverse==38) && lg==26));
    Search x(lg,supply,pairs,count);
    std::unordered_set<U64> contacts[2], lhs, rhs;
    x.contacts = contacts;
    if (!x.bfs(reverse,true,false))
        return -1;
    x.g.memo[1].clear();
    if (!x.bfs(forward,false,false))
        return -1;
    int n = x.emit(out);
    assert(n==66);
    for (int flag=0; flag<=1; ++flag)
        for (auto a : contacts[flag]) {
            U64 b = (a & ~FLAG) | (flag ? FLAG : 0);
            lhs.insert(a);
            rhs.insert(b);
            edge(x,1,0,a,b);
        }
    layers(x,false,forward,lhs);
    for (int i=n-forward; i<=reverse; ++i)
        layers(x,true,i,rhs);
    return n;
}
