// Compact ordered forward search for core_bits.py. See CORE_BITS.md.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <unordered_map>
#include <vector>

using U16 = std::uint16_t;
using U32 = std::uint32_t;
using U64 = std::uint64_t;

// Edges and exact contacts are supplied to/from Python. A nonzero prefix
// packs the assignment above its one or two unfinished bytes.
struct Move {
    U32 prefix;
    U16 first, second, label, body, missing;
};
using Supply = int (*)(U32, U32, U32, Move*);
using Report = void (*)(U32, U32, const U16*, U32, U32);

namespace {
constexpr U32 SIZE = 1u << 22;
constexpr int MAX_QUEUE = 64, INF = 20000;
constexpr int PREFIX = 1, TARGET = 2;

struct State {
    U32 offset, prefix, list;
    U16 best, low;
    std::uint8_t length, flags;
};
struct Visit {
    U32 next;
    U16 label, price;
};

class Search {
    int limit;
    const U16 *header, *pay;
    Supply supply;
    Report report;
    std::unordered_map<U64,std::vector<Move>> cache;
    std::vector<State> states;
    std::vector<U16> words;
    std::vector<Visit> visits;
    std::vector<U32> slots;
    std::vector<std::vector<U64>> buckets;

    // Hash for locating an entry only. Compare every key in full.
    U32 locate(U32 p, int n, const U16* q) const {
        U32 h = 2166136261u ^ p;
        for (int i = 0; i < n; ++i)
            h = (h ^ q[i]) * 16777619u;
        h ^= h >> 16;
        h *= 0x7feb352du;
        h ^= h >> 15;
        U32 slot = h & (SIZE-1);
        while (slots[slot]) {
            auto &z = states[slots[slot]];
            if (z.prefix == p && z.length == n &&
                !std::memcmp(words.data()+z.offset,q,n*sizeof(U16)))
                break;
            slot = (slot+1) & (SIZE-1);
        }
        return slot;
    }

    U32 intern(U32 slot, U32 p, int n, const U16* q, int low) {
        if (slots[slot])
            return slots[slot];
        assert(n < MAX_QUEUE && states.size() < SIZE*3/4);
        auto id = slots[slot] = static_cast<U32>(states.size());
        states.push_back({static_cast<U32>(words.size()),p,0,INF,
                          static_cast<U16>(low),static_cast<std::uint8_t>(n),0});
        words.insert(words.end(),q,q+n);
        return id;
    }

    int fee(int x, int y) const {
        return x == y ? 0 : header[y & 15] + 12*((x >> 4) != (y >> 4));
    }

    const std::vector<Move>& moves(U32 p, int c, bool copy) {
        U64 id = (U64(p) << 17) + (c << 1) + copy;
        auto it = cache.find(id);
        if (it != cache.end())
            return it->second;
        Move data[256];
        int n = supply(p,c,copy,data);
        assert(n >= 0 && n <= 256);
        return cache.emplace(id,std::vector<Move>(data,data+n)).first->second;
    }

    bool isPrefix(int n, const U16* q) const {
        auto id = slots[locate(0,n,q)];
        return id && (states[id].flags & PREFIX);
    }

    // Stop at the first suffix that could head a reverse queue.
    int lower(int n, const U16* q) const {
        int cost = 0;
        for (int i = 0; i < n && !isPrefix(n-i,q+i); ++i)
            cost += pay[q[i]];
        return cost;
    }

    void offer(U32 p, int n, const U16* q, int label, int price) {
        if (price > limit)
            return;
        U32 slot = locate(p,n,q);
        U32 id = slots[slot];
        if (id && (states[id].flags & TARGET))
            report(p,n,q,label,price);
        // A cheaper arrival can pay even the largest possible lost merge.
        if (id && price >= states[id].best + 12 + header[label & 15])
            return;
        U32 list = id ? states[id].list : 0;
        U32 pos = 0;
        for (U32 j = list; j; j = visits[j].next) {
            auto &a = visits[j];
            if (price >= a.price + fee(a.label,label))
                return;
            if (a.label == label)
                pos = j;
        }

        int low = id ? states[id].low : lower(n,q);
        if (price + low > limit)
            return;
        if (low && price + low + 65 > limit) {
            // Optional refinement near the budget. The first consumed
            // letter has a known starting page and mode. Outputs missing
            // from the reverse alphabet must be consumed again later.
            int first = INF;
            for (auto &v : moves(p,q[0],!p && n > 1))
                first = std::min(first,fee(label,v.label) + v.body + v.missing);
            if (price + low - pay[q[0]] + first > limit)
                return;
        }

        if (!id)
            id = intern(slot,p,n,q,low);
        auto &state = states[id];
        state.best = std::min<int>(state.best,price);
        if (pos) {
            visits[pos].price = price;
        } else {
            assert(visits.size() < UINT32_MAX);
            pos = static_cast<U32>(visits.size());
            visits.push_back({list,static_cast<U16>(label),static_cast<U16>(price)});
            state.list = pos;
        }
        buckets[price].push_back((U64(id) << 32) + pos);
    }

public:
    Search(int limit, const U16* header, const U16* pay, Supply supply, Report report)
        : limit(limit), header(header), pay(pay), supply(supply), report(report),
          states(1), words(1), visits(1), slots(SIZE), buckets(limit+1) {}

    U32 run(const U16* data, int size) {
        for (int i = 0; i < size;) {
            U32 p = data[i] + (U32(data[i+1]) << 16);
            int n = data[i+2];
            assert(i+3+n <= size);
            const U16* q = data+i+3;
            for (int j = 1; j <= n; ++j)
                states[intern(locate(0,j,q),0,j,q,0)].flags |= PREFIX;
            states[intern(locate(p,n,q),p,n,q,0)].flags |= TARGET;
            i += n+3;
        }
        U16 head = 0x2016;  // ‖ after the isolated block
        offer(0,1,&head,0,0);
        U32 expanded = 0;
        for (int d = 0; d <= limit; ++d) {
            for (U64 ticket : buckets[d]) {
                U32 i = ticket >> 32, j = static_cast<U32>(ticket);
                auto state = states[i];
                auto visit = visits[j];
                if (visit.price != d)
                    continue;
                bool dominated = false;
                for (U32 t = state.list; t; t = visits[t].next) {
                    if (t != j && d >= visits[t].price + fee(visits[t].label,visit.label)) {
                        dominated = true;
                        break;
                    }
                }
                if (dominated)
                    continue;
                ++expanded;
                U16 q[MAX_QUEUE] = {};
                assert(state.length < MAX_QUEUE-2);
                std::memcpy(q,words.data()+state.offset,state.length*sizeof(U16));
                int n = std::max(1,int(state.length));
                for (auto &v : moves(state.prefix,q[0],!state.prefix && state.length > 1)) {
                    int price = d + fee(visit.label,v.label) + v.body;
                    if (price > limit)
                        continue;
                    q[n] = v.first;
                    q[n+1] = v.second;
                    int len = n-1 + bool(v.first) + bool(v.second);
                    if (len || v.prefix)
                        offer(v.prefix,len,q+1,v.label,price);
                }
            }
            std::vector<U64>().swap(buckets[d]);
        }
        return expanded;
    }
};
} // namespace

extern "C" U32 forward(int limit, const U16* headers, const U16* scores,
                       Supply supply, Report report, const U16* data, int size) {
    return Search(limit,headers,scores,supply,report).run(data,size);
}
