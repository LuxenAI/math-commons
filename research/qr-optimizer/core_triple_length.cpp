// Exact scalar distances for an ordered queue with maximum length three.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using U8 = std::uint8_t;
using U16 = std::uint16_t;
using U32 = std::uint32_t;
using U64 = std::uint64_t;
struct Move {
    U32 prefix;
    U16 first, second, label, body, empty;
};
using Supply = int (*)(U32, U32, U32, Move*);

namespace {
constexpr int INF = 500;
constexpr U64 FLAG = U64(1) << 63;
constexpr U64 QUEUE = (U64(1) << 48) - 1;

// Oldest first, three 16-bit clean BMP scalars, a 15-bit prefix ID
// and a flag recording whether this half has already touched three.
int width(U64 q) {
    return (q >> 32) ? 3 : (q >> 16) ? 2 : q ? 1 : 0;
}
U16 prefix(U64 k) { return (k >> 48) & 32767; }

struct Edge {
    U32 letters;
    U16 id;
};

struct Graph {
    Supply supply;
    std::unordered_map<U64,std::vector<Edge>> memo[2];
    std::unordered_set<U32> double_outputs;
    std::unordered_map<U32,U16> ids{{0,0}};
    std::vector<U32> codes{0};

    Graph(Supply f, const U32* pairs, int n)
        : supply(f), double_outputs(pairs,pairs+n) {}

    U16 intern(U32 value) {
        auto [pos,added] = ids.emplace(value,codes.size());
        if (added) {
            assert(codes.size()<32767);
            codes.push_back(value);
        }
        return pos->second;
    }

    const std::vector<Edge>& options(bool reverse, U16 p, U32 word) {
        U64 k = (U64(p)<<32) | word;
        auto& cache = memo[reverse];
        auto it = cache.find(k);
        if (it!=cache.end())
            return it->second;
        Move data[512];
        int n = supply(codes[p],word,reverse,data);
        assert(0<=n && n<=512);
        auto& out = cache[k];
        out.reserve(n);
        for (int i=0; i<n; ++i) {
            auto& m = data[i];
            U32 letters = m.first | (U32(m.second)<<16);
            assert(!m.second || (m.first && !reverse));
            assert(!reverse || bool(m.empty)==!letters);
            out.push_back({letters,intern(m.prefix)});
        }
        return out;
    }

    template<class F> void next(U64 state, bool reverse, F offer, bool loops=false) {
        U64 q = state & QUEUE;
        U16 p = prefix(state);
        int n = width(q);
        if (!p && (n>1 || (loops && n))) {
            int b = 16*(n-1);
            U64 r = reverse ? (q>>b) | ((q & ((U64(1)<<b)-1))<<16)
                            : (q>>16) | (U64(U16(q))<<b);
            if (loops || q!=r)
                offer(r);
        }
        if (!reverse) {
            int k = std::max(0,n-1);
            for (auto w : options(false,p,U16(q))) {
                if (k==2 && w.letters>65535)
                    continue;
                U64 v = (q>>16) | (U64(w.letters)<<(16*k)) | (U64(w.id)<<48);
                if (v)
                    offer(v);
            }
            return;
        }
        // Undo r emitted scalars. Restoring an input at length three
        // requires removing at least one. Empty-queue moves require k=0.
        for (int r=(n==3); r<=std::min(n,2); ++r) {
            int k = n-r;
            U32 t = U32(q>>(16*k));
            // Outside the explicit tables a two-output inverse can only
            // complete a UTF-8 prefix and then emit a single ASCII byte.
            if (r==2 && (p || ((t>>16)>=128 && !double_outputs.count(t))))
                continue;
            U64 keep = q & ((U64(1)<<(16*k))-1);
            for (auto w : options(true,p,t)) {
                if (!w.letters && k)
                    continue;
                U64 v = (keep<<16) | w.letters | (U64(w.id)<<48);
                if (v)
                    offer(v);
            }
        }
    }
};

struct Distances {
    std::vector<U64> keys;
    std::vector<U8> depth;
    U32 mask, count = 0;

    explicit Distances(int lg)
        : keys(U64(1)<<lg), depth(keys.size()), mask(keys.size()-1) {}

    U32 slot(U64 key) const {
        U64 z = (key^(key>>30))*0xbf58476d1ce4e5b9ULL;
        z = (z^(z>>27))*0x94d049bb133111ebULL;
        U32 i = (z^(z>>31)) & mask;
        // Compare complete keys. Zero is reserved for an unoccupied slot.
        while (keys[i] && keys[i]!=key)
            i = (i+1) & mask;
        return i;
    }

    int cost(U64 k) const {
        U32 i = slot(k);
        return keys[i] ? depth[i] : INF;
    }

    bool add(U64 k, int d) {
        assert(k && d<256);
        U32 i = slot(k);
        if (keys[i])
            return false;
        keys[i] = k;
        depth[i] = d;
        ++count;
        return true;
    }
};

struct Search {
    Distances front, back;
    Graph g;
    bool first[65536] = {};
    std::unordered_set<U32> pairs;
    int best = INF;
    std::unordered_set<U64> meetings[2];
    U64 target = 0, suffix = 0;
    // Optional collection of every compatible cut for exact-length pricing.
    std::unordered_set<U64>* contacts = nullptr;

    Search(int lg, Supply f, const U32* data, int n)
        : front(lg), back(lg), g(f,data,n) {}

    void mark(U64 k) {
        if (U16(k))
            first[U16(k)] = true;
        if (U16(k>>16))
            pairs.insert(U32(k));
    }

    // Some suffix after deleting at most 'left' entries must be a
    // reverse prefix. Only check the first two entries of each suffix.
    bool possible(U64 q, int left) const {
        if (width(q)<=left)
            return true;
        for (int i=0; i<=left; ++i, q>>=16) {
            if ((q>>16) ? pairs.count(U32(q)) : first[U16(q)])
                return true;
        }
        return false;
    }

    void meet(U64 key, int d) {
        for (auto b : {key | FLAG, key & ~FLAG}) {
            if (!((key | b) & FLAG))
                continue;
            int n = back.cost(b);
            if (contacts && n<INF)
                contacts[bool(b & FLAG)].insert(key);
            if (n+d<best) {
                target = key;
                suffix = b;
                best = n+d;
                meetings[0].clear();
                meetings[1].clear();
            }
            // The last forward layer is probed directly, so deduplicate
            // equal keys reached from different parents.
            if (n<INF && n+d==best)
                meetings[bool(b & FLAG)].insert(key);
        }
    }

    bool bfs(int limit, bool reverse, bool approach) {
        auto& dist = reverse ? back : front;
        std::vector<U64> row;
        if (approach)
            row = reverse ? std::vector<U64>{0x2225} : std::vector<U64>{0x00b1};
        else
            row = reverse ? std::vector<U64>{0x8c48,0x59e3} : std::vector<U64>{0x2016};
        for (auto k : row) {
            dist.add(k,0);
            if (reverse)
                mark(k);
            else
                meet(k,0);
        }
        for (int d=1; d<=limit; ++d) {
            std::vector<U64> next;
            next.reserve(row.size()*3/2);
            int left = limit-d;
            for (U64 state : row) {
                g.next(state,reverse,[&](U64 k) {
                    if (width(k & QUEUE)==3 || (state & FLAG))
                        k |= FLAG;
                    if (!reverse) {
                        if (!left) {
                            // Last layer only needs a lookup. Traceback
                            // begins with the chosen key itself.
                            meet(k,d);
                            return;
                        }
                        if (left<3 && !possible(k & QUEUE,left))
                            return;
                    }
                    if (!dist.add(k,d))
                        return;
                    if (reverse)
                        mark(k);
                    else
                        meet(k,d);
                    if (left)
                        next.push_back(k);
                });
                // An overfull table aborts certification.
                if (4*U64(dist.count)>3*dist.keys.size())
                    return false;
            }
            row.swap(next);
        }
        std::printf("%s %d layers, %u stored states, %zu move lists\n",
                    reverse?"Reverse":"Forward",limit,dist.count,g.memo[reverse].size());
        std::fflush(stdout);
        return true;
    }

    // Walk down the stored distances, restoring every peak flag that
    // could have led to the current one. No predecessor array is needed.
    std::vector<U64> route(U64 k, int d, bool reverse) {
        std::vector<U64> seq;
        for (;;) {
            seq.push_back(k);
            if (!d)
                return seq;
            U64 chosen = 0;
            g.next(k,!reverse,[&](U64 z) {
                for (U64 h : {z,z | FLAG}) {
                    if (U16(h>>32) && !(h & FLAG))
                        continue;
                    if (bool(k & FLAG)!=bool((h & FLAG) || U16(k>>32)))
                        continue;
                    if ((reverse ? back : front).cost(h)==d-1)
                        chosen = h;
                }
            });
            assert(chosen);
            k = chosen;
            --d;
        }
    }

    int emit(U32* path) {
        std::printf("Minimum-distance flagged meetings %zu\n",
                    meetings[0].size()+meetings[1].size());
        std::fflush(stdout);
        if (!target)
            return INF;
        int t = back.cost(suffix);
        auto a = route(target,best-t,false);
        auto b = route(suffix,t,true);
        std::reverse(a.begin(),a.end());
        a.insert(a.end(),b.begin()+1,b.end());
        assert(int(a.size())==best+1);
        for (U64 k : a) {
            *path++ = g.codes[prefix(k)];
            *path++ = U32(k);
            *path++ = U16(k>>32);
        }
        return best;
    }
};
}

extern "C" int length(int forward, int reverse, int lg, int approach, Supply supply,
                      const U32* pairs, int count, U32* out) {
    assert(lg>=18 && lg<=24 && forward>0 && reverse>0 && forward+reverse<150);
    Search x(lg,supply,pairs,count);
    if (!x.bfs(reverse,true,approach))
        return -1;
    x.g.memo[1].clear();
    if (!x.bfs(forward,false,approach))
        return -1;
    return x.emit(out);
}
