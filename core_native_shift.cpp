// Check the native-only FIFO graph emitted by core_native_shift.py.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Word = uint64_t;

constexpr Word QUEUE = (Word(1) << 48) - 1;
constexpr Word MARK = Word(1) << 57;
constexpr Word PLUS_MINUS = 0xb1;
constexpr int INF = 65535;

struct Edge { Word prefix, text, mark; };
using Index = unordered_map<Word, vector<Edge>>;
Index forward_edges, reverse_edges;

int length(Word x) {
    return (x >> 32) ? 3 : (x >> 16) ? 2 : x ? 1 : 0;
}

// State = up to three nonzero BMP characters, low 16 bits first,
// followed by a nine-bit UTF-8 prefix ID and one history bit.
template<class F>
void visit(Word state, int peak, bool backwards, F emit) {
    Word q = state & QUEUE, p = state & ~(QUEUE | MARK);
    int n = length(q);
    if (!backwards) {
        // An empty queue has its own edges indexed by character zero.
        auto it = forward_edges.find(p + (q & 65535));
        if (it == forward_edges.end()) return;
        int tail = max(0,n-1);
        for (auto a : it->second) {
            if (tail + length(a.text) > peak) continue;
            emit(a.prefix + (q >> 16) + (a.text << (16*tail)), a.mark);
        }
    } else {
        // Strip every possible emitted suffix, then restore the consumed head.
        for (int k = 0; k <= min(2,n); ++k) {
            int tail = n-k;
            Word suffix = q >> (16*tail);
            auto it = reverse_edges.find(p + suffix);
            if (it == reverse_edges.end()) continue;
            Word rest = q - (suffix << (16*tail));
            for (auto a : it->second) {
                if (a.text ? tail == peak : tail != 0) continue;
                emit(a.prefix + (rest << 16) + a.text, a.mark);
            }
        }
    }
}

// Linear probing with exact key comparison, zero distance means unseen.
// Throw away the entire run if the allocated table would become too full.
struct BFS {
    vector<Word> keys, layer;
    vector<uint16_t> distance_plus_one;
    size_t count = 0;
    int depth = 0;
    bool backwards;

    BFS(int lg, bool reverse)
        : keys(1U << lg), distance_plus_one(keys.size()), backwards(reverse) {
        insert(reverse ? 0 : PLUS_MINUS, layer);
    }
    size_t slot(Word x) const {
        Word a = x;
        a ^= a >> 30;
        a *= 0xbf58476d1ce4e5b9ULL;
        a ^= a >> 27;
        a *= 0x94d049bb133111ebULL;
        a ^= a >> 31;
        Word mask = keys.size()-1, i = a & mask;
        while (distance_plus_one[i] && keys[i] != x) i = (i+1) & mask;
        return i;
    }
    int get(Word x) const {
        int d = distance_plus_one[slot(x)];
        return d ? d-1 : INF;
    }
    void insert(Word x, vector<Word>& next) {
        size_t i = slot(x);
        if (distance_plus_one[i]) return;
        ++count;
        assert(count*10 < keys.size()*8 && depth < INF);
        keys[i] = x;
        distance_plus_one[i] = depth+1;
        next.push_back(x);
    }
    void expand(int peak) {
        ++depth;
        vector<Word> next;
        for (Word u : layer) {
            visit(u,peak,backwards,[&](Word v, Word mark) {
                insert(v | mark | (u & MARK),next);
            });
        }
        layer.swap(next);
    }
};

void two() {
    BFS f(22,false);
    while (!f.layer.empty()) f.expand(2);
    assert(f.get(0) == 66 && f.get(MARK) == INF);
    cout << "Peak <= 2, reachable marked or unmarked states " << f.count
         << ", last new depth " << f.depth-1
         << ", minimum including opener " << f.get(0)+1
         << ", marked terminal unreachable\n";
}

void three() {
    BFS f(23,false), r(23,true);
    while (f.depth < 30) f.expand(3);
    while (r.depth < 36) r.expand(3);
    int best = INF, marked = INF;
    for (size_t i = 0; i < f.keys.size(); ++i) {
        if (!f.distance_plus_one[i]) continue;
        Word u = f.keys[i];
        for (Word flag : {Word(0), MARK}) {
            int n = f.distance_plus_one[i] + r.get((u & ~MARK) | flag);
            best = min(best,n);
            if ((u & MARK) || flag) marked = min(marked,n);
        }
    }
    assert(best == 67 && marked == INF);
    cout << "Peak <= 3, forward through depth 30 " << f.count
         << ", reverse through depth 36 " << r.count
         << ", minimum including opener " << best
         << ", no marked meeting through 67\n";
}

#ifndef OMIT_SHIFT_MAIN
int main() {
    Word p,c,r,t,mark;
    while (cin >> p >> c >> r >> t >> mark) {
        assert(p < 512 && r < 512 && c < 65536 && t < (Word(1) << 32) && mark <= 1);
        p <<= 48;
        r <<= 48;
        forward_edges[p+c].push_back({r,t,mark*MARK});
        reverse_edges[r+t].push_back({p,c,mark*MARK});
    }
    assert(cin.eof());
    two();
    three();
}
#endif
