// Meet at a JS word boundary, retaining the complete decoder state.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <unordered_map>
#include <vector>

using U16 = std::uint16_t;
using U32 = std::uint32_t;
using U64 = std::uint64_t;
struct Move {
    U32 prefix;
    U16 first, second, label, body, empty;
};
using Supply = int (*)(U32, U32, U32, Move*);

namespace {
// Pack each clean BMP scalar in 16 bits, oldest first at the low end.
// p contains the unfinished bytes, their assignment, and the peak flag.
struct State {
    U64 q;
    U32 p, list;
};
struct Visit {
    U32 next;
    U16 x, cost;
};
constexpr U32 FLAG = 1u << 31;
constexpr int INF = 30000;

struct Search {
    int limit, cap, peak;
    bool reverse;
    const U16* h;
    Supply supply;
    std::deque<State> states{1};
    std::deque<Visit> visits{1};
    std::vector<U32> slots = std::vector<U32>(1u << 18);
    std::unordered_map<U64,std::vector<Move>> cache;
    std::vector<std::vector<U64>> pending;

    Search(int limit, int cap, int peak, bool reverse, const U16* h, Supply supply)
      : limit(limit),cap(cap),peak(peak),reverse(reverse),h(h),supply(supply),pending(limit+1) {}

    // Hash for indexing only. Compare both fields before accepting a hit.
    U32 slot(U32 p, U64 q) const {
        U64 key = q ^ (U64(p)*0x9e3779b97f4a7c15ULL);
        key = (key^(key>>30))*0xbf58476d1ce4e5b9ULL;
        key = (key^(key>>27))*0x94d049bb133111ebULL;
        key ^= key>>31;
        U32 i = key & (slots.size()-1);
        while (slots[i]) {
            const State &s = states[slots[i]];
            if (s.p==p && s.q==q)
                break;
            i = (i+1) & (slots.size()-1);
        }
        return i;
    }

    int fee(int x,int y) const {
        return x==y ? 0 : h[y & 15]+12*((x>>4)!=(y>>4));
    }

    void offer(U32 p, U64 q, U16 x, int cost) {
        if (cost>limit || (!q && !(p & ~FLAG)))
            return;
        if (q >> (16*(peak-1)))
            p |= FLAG;
        if (states.size()*4 > 3*slots.size()) {
            assert(slots.size() < (1u<<30));
            slots.assign(2*slots.size(),0);
            for (U32 i=1; i<states.size(); ++i)
                slots[slot(states[i].p,states[i].q)] = i;
        }
        U32 &id = slots[slot(p,q)];
        if (!id) {
            id = states.size();
            states.push_back({q,p,0});
        }
        auto &list = states[id].list;
        U32 pos = 0;
        for (U32 j=list; j; j=visits[j].next) {
            const Visit &v = visits[j];
            // A cheaper visit can cover even the largest lost merge.
            if (cost >= v.cost+fee(v.x,x))
                return;
            if (x==v.x)
                pos=j;
        }
        if (pos)
            visits[pos].cost = cost;
        else {
            assert(visits.size() < UINT32_MAX);
            pos = visits.size();
            visits.push_back({list,x,static_cast<U16>(cost)});
            list = pos;
        }
        pending[cost].push_back((U64(id)<<32)+pos);
    }

    const std::vector<Move>& moves(U32 p,U32 t) {
        U64 key=(U64(p)<<32)+t;
        auto it = cache.find(key);
        if (it!=cache.end())
            return it->second;
        Move data[512];
        int n=supply(p,t,reverse,data);
        assert(0<=n && n<=512);
        return cache.emplace(key,std::vector<Move>(data,data+n)).first->second;
    }

    void step(const State s, const Visit v) {
        U32 p=s.p & ~FLAG;
        int n=0;
        for (U64 z=s.q; z; z>>=16)
            ++n;
        assert(n<=cap);
        // Forward removes the oldest entry (if present). In reverse,
        // try every possible length of the emitted suffix.
        int first=reverse ? 0 : std::min(1,n);
        int last=reverse ? std::min(2,n) : first;
        for (int r=first; r<=last; ++r) {
            int k=n-r;
            U32 t=reverse ? (r ? U32(s.q>>(16*k)) : 0) : U16(s.q);
            for (auto &w : moves(p,t)) {
                int d=v.cost+fee(v.x,w.label)+w.body;
                if (d>limit || k+bool(w.first)+bool(w.second)>cap || (w.empty && k))
                    continue;
                U64 q;
                if (reverse) {
                    // Drop the emitted suffix and restore a consumed character, if any.
                    assert(!w.second && k<4);
                    U64 mask=(U64(1)<<(16*k))-1;
                    q=((s.q & mask)<<(16*bool(w.first)))+w.first;
                } else {
                    assert(k<4);
                    q=(s.q>>16)+((w.first+(U64(w.second)<<16))<<(16*k));
                }
                if (q!=s.q || p!=w.prefix)
                    offer(w.prefix | (s.p & FLAG),q,w.label,d);
            }
        }
    }

    void run() {
        U64 expanded=0;
        for (int d=0; d<=limit; ++d) {
            for (U64 ticket : pending[d]) {
                auto s = states[ticket>>32];
                U32 j = U32(ticket);
                auto v = visits[j];
                if (v.cost!=d)
                    continue;
                bool drop=false;
                for (U32 i=s.list; i; i=visits[i].next)
                    if (i!=j && d>=visits[i].cost+fee(visits[i].x,v.x)) {
                        drop=true;
                        break;
                    }
                if (!drop && d+3<=limit) {
                    ++expanded;
                    step(s,v);
                }
            }
            std::vector<U64>().swap(pending[d]);
        }
        cache.clear();
        std::printf("%s budget %d keys %zu labels %zu expansions %llu\n",
                    reverse?"Reverse":"Forward",limit,states.size()-1,visits.size()-1,
                    static_cast<unsigned long long>(expanded));
        std::fflush(stdout);
    }

    int meet(const Search &r) const {
        U64 contacts=0;
        int best=INF;
        for (U32 i=1; i<states.size(); ++i) {
            auto s=states[i];
            for (U32 p : {s.p | FLAG, s.p & ~FLAG}) {
                if (!((s.p | p) & FLAG))
                    continue;
                U32 j=r.slots[r.slot(p,s.q)];
                if (!j)
                    continue;
                ++contacts;
                for (U32 a=s.list; a; a=visits[a].next)
                    for (U32 b=r.states[j].list; b; b=r.visits[b].next) {
                        auto x=visits[a],y=r.visits[b];
                        int rebate=12*((x.x>>4)==(y.x>>4))+h[x.x & 15]*(x.x==y.x);
                        best=std::min(best,x.cost+y.cost-rebate);
                    }
            }
        }
        std::printf("Flagged contacts %llu\n",static_cast<unsigned long long>(contacts));
        std::fflush(stdout);
        return best;
    }
};
}

extern "C" int join(int left,int right,int cap,int peak,const U16* h,Supply supply) {
    assert(2<=peak && peak<=cap && cap<=3 && left<INF && right<INF);
    Search back(right,cap,peak,true,h,supply);
    back.offer(0,0x8c48,26*16+8,51+h[8]+h[13]);
    back.offer(0,0x59e3,26*16+13,51+h[8]+2*h[13]);
    back.run();
    Search front(left,cap,peak,false,h,supply);
    front.offer(0,0x2016,0,0);
    front.run();
    return front.meet(back);
}
