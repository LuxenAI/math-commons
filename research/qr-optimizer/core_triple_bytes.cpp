// Price every step in raw bytes with an ordered queue and a peak flag.
#include "core_triple_length.cpp"

namespace {
U8 copy_size[65536];

int charge(U64 from,U64 to) {
    U64 q = from & QUEUE;
    U16 c = U16(q);
    if (!prefix(from) && !prefix(to) && c) {
        U64 rotated = (q>>16) | (U64(c)<<(16*(width(q)-1)));
        if ((to & QUEUE)==rotated)
            return copy_size[c];
    }
    // Audited by core_bytes.audit. An empty-queue move costs two.
    return (c && (c<128 || (c>=0xff61 && c<=0xff9f))) ? 1 : 2;
}

// Track the largest scalar count amongst equal minimum-byte paths.
// All incoming edges of a state have positive weight, so even the
// last tie is resolved before expanding that state.
struct Cuts {
    Search& search;
    std::vector<U8> back,front;
    int best = INF, longest = 0;

    explicit Cuts(Search& x)
        : search(x),back(x.back.keys.size()),front(x.front.keys.size()) {}

    void join(U64 v,int bytes,int steps) {
        const auto& dist = search.back;
        for (U64 u : {v | FLAG,v & ~FLAG}) {
            if (!((u | v) & FLAG))
                continue;
            U32 i = dist.slot(u);
            if (!dist.keys[i])
                continue;
            int total = bytes+dist.depth[i];
            if (total<best) {
                best = total;
                longest = 0;
            }
            if (total==best)
                longest = std::max(longest,steps+back[i]);
        }
    }
};

bool walk(Search& x, Cuts& cuts, int limit, bool reverse, bool approach) {
    auto& size = reverse ? cuts.back : cuts.front;
    auto& dist = reverse ? x.back : x.front;
    std::vector<std::vector<U64>> pending(limit+1);
    if (approach)
        pending[0] = reverse ? std::vector<U64>{0x2225} : std::vector<U64>{0xb1};
    else
        pending[0] = reverse ? std::vector<U64>{0x8c48,0x59e3} : std::vector<U64>{0x2016};
    for (U64 v : pending[0])
        dist.add(v,0);

    for (int d=0; d<=limit; ++d) {
        for (U64 v : pending[d]) {
            if (dist.cost(v)!=d)
                continue;
            int n = size[dist.slot(v)];
            if (reverse)
                x.mark(v);
            else
                cuts.join(v,d,n);
            if (d==limit)
                continue;
            x.g.next(v,reverse,[&](U64 u) {
                int cost = d + (reverse ? charge(u,v) : charge(v,u));
                if (cost>limit)
                    return;
                if (width(u & QUEUE)==3 || (v & FLAG))
                    u |= FLAG;
                if (!reverse) {
                    if (cost==limit) {
                        cuts.join(u,cost,n+1);
                        return;
                    }
                    if (limit-cost<3 && !x.possible(u & QUEUE,limit-cost))
                        return;
                }
                U32 i = dist.slot(u);
                if (dist.keys[i] && dist.depth[i]<=cost) {
                    if (dist.depth[i]==cost && size[i]<n+1)
                        size[i] = n+1;
                    return;
                }
                if (!dist.keys[i]) {
                    dist.keys[i] = u;
                    ++dist.count;
                }
                size[i] = n+1;
                dist.depth[i] = cost;
                pending[cost].push_back(u);
            });
            if (4*U64(dist.count)>3*dist.keys.size())
                return false;
        }
        std::vector<U64>().swap(pending[d]);
    }
    std::printf("%s %d bytes, %u stored states\n",reverse?"Reverse":"Forward",limit,dist.count);
    std::fflush(stdout);
    return true;
}
}

extern "C" void lengths(U8* data) {
    std::copy(data,data+65536,copy_size);
    for (int i=1;i<65536;++i)
        assert(copy_size[i]>=1 && copy_size[i]<=3);
}

extern "C" int byte_distance(int forward,int reverse,int lg,int approach,Supply supply,
                             const U32* pairs,int count,U32* out) {
    assert(forward>0 && reverse>0 && forward+reverse<200 && lg>=18 && lg<=27);
    Search x(lg,supply,pairs,count);
    Cuts cuts(x);
    if (!walk(x,cuts,reverse,true,approach))
        return -1;
    x.g.memo[1].clear();
    if (!walk(x,cuts,forward,false,approach))
        return -1;
    *out = cuts.longest;
    return cuts.best;
}
