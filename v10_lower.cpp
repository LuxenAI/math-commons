// Bidirectional cut for the implicit Hanzi branch. See V10_LOWER.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;
using Word = uint64_t;
using Mask = uint32_t;

static Word mix(Word h) {
    h ^= h >> 30;
    h *= 0xbf58476d1ce4e5b9ULL;
    h ^= h >> 27;
    h *= 0x94d049bb133111ebULL;
    return h ^ (h >> 31);
}

// This is a conservative membership test. A collision keeps the union of
// both sets of possibilities, so it can only prevent a successful proof.
struct Ends {
    static constexpr Word marked = Word(1) << 63;
    vector<Word> slots;
    size_t count = 0;

    explicit Ends(int power) : slots(Word(1) << power) {}
    static Word code(const string& q) {
        return (hash<string>{}(q) & ~marked) | 1;
    }
    size_t find(Word h) const {
        size_t mask = slots.size() - 1;
        size_t i = mix(h) & mask;
        while (slots[i] && (slots[i] & ~marked) != h)
            i = (i + 1) & mask;
        return i;
    }
    void add(const string& q, bool bad) {
        Word h = code(q);
        Word& entry = slots[find(h)];
        if (!entry) {
            if (6 * ++count > 5 * slots.size())
                throw runtime_error("Resize suffix table");
            entry = h;
        }
        if (bad) entry |= marked;
    }
    bool possible(string& r, bool bad) const {
        reverse(r.begin(), r.end());
        Word entry = slots[find(code(r))];
        return entry && (bad || (entry & marked));
    }
};

struct Edge {
    string x, y;
    int mode, charge;
    bool bad;
    Mask mask;
};

struct Step {
    string tail;
    int mode, charge;
    bool bad;
    Mask mask;
};

struct Key {
    string q;
    Mask mask;
    int mode;
    bool bad;
    bool operator==(const Key&) const = default;
};

struct Entry {
    Key key{};
    int cost = numeric_limits<int>::max();
};

struct Side {
    bool backwards;
    int cap;
    vector<Entry> cache;
    Ends& ends;
    array<vector<Step>, 256> single;
    vector<vector<Step>> pairs;
    unordered_map<string, vector<Step>> triple, overlap;
    Word visited = 0, probes = 0;

    static int pair_id(const string& s) {
        return uint8_t(s[0]) * 256 + uint8_t(s[1]);
    }

    Side(const vector<Edge>& all, bool backwards, int cap, Ends& ends)
        : backwards(backwards), cap(cap), cache(1 << 21), ends(ends), pairs(65536) {
        for (const auto& t : all) {
            string p = t.y, s = t.x;
            if (backwards) {
                swap(p, s);
                reverse(p.begin(), p.end());
                reverse(s.begin(), s.end());
            }
            auto& row = s.size() == 1 ? single[uint8_t(s[0])]
                      : s.size() == 2 ? pairs[pair_id(s)] : triple[s];
            row.push_back({p, t.mode, t.charge, t.bad, t.mask});
            for (size_t i = 0; i < s.size(); ++i) {
                if (p.starts_with(s.substr(i))) {
                    string tail = p.substr(s.size() - i);
                    overlap[s.substr(0, i)].push_back({tail, t.mode, t.charge, t.bad, t.mask});
                }
            }
        }
    }

    // q+p = s+r. Supply r as q.substr(n) + t.tail. In the overlap
    // case q is a proper prefix of s and p must supply the rest of s.
    template<class F> void edges(const string& q, F visit) const {
        if (q.size() < 3) {
            auto it = overlap.find(q);
            if (it != overlap.end())
                for (const auto& t : it->second) visit(q.size(), t);
        }
        if (!q.empty())
            for (const auto& t : single[uint8_t(q[0])]) visit(1, t);
        if (q.size() >= 2)
            for (const auto& t : pairs[pair_id(q)]) visit(2, t);
        if (q.size() >= 3 && !triple.empty()) {
            auto it = triple.find(q.substr(0, 3));
            if (it != triple.end())
                for (const auto& t : it->second) visit(3, t);
        }
    }

#ifdef QR_IMPLICIT_SPLIT
    static constexpr int scale=8;
    int potential(int mode, bool marked) const {
        if (mode==13) return 0;
        if (marked==backwards) return 512;
        return mode==8 ? -144:-384;
    }
#else
    static constexpr int scale=1;
    int potential(int, bool) const {return 0;}
#endif
    void visit(Key k, int cost) {
        string& q = k.q;
        Word h = mix(hash<string>{}(q) ^ (k.mask + (Word(k.mode + 16*k.bad) << 32)));
        Entry& entry = cache[h & (cache.size() - 1)];
        // The cache discards a path only after checking exact key equality.
        if (entry.cost <= cost && entry.key == k) return;
        if (cost <= entry.cost) entry = {k, cost};
        ++visited;
        for (size_t i = 0; i < max(q.size(), size_t(1)); ++i) {
            if (backwards) ends.add(q, k.bad);
            edges(q, [&](size_t n, const Step& t) {
                bool bad = k.bad || t.bad;
                Mask common = k.mask & t.mask;
                int next = cost + t.charge + scale * 24 * bool(common);
                if (k.mode && k.mode != t.mode) {
                    int entered = backwards ? k.mode : t.mode;
                    next += scale * (entered == 13 ? 64 : 48);
                }
                int price = next + (backwards ? -1 : 1) * potential(t.mode, bad);
                if (backwards && price > cap) return;
                string r = q.substr(n) + t.tail;
                if (!backwards && price > cap) {
                    ++probes;
                    if (ends.possible(r, bad))
                        throw runtime_error("Possible join across cost threshold");
                } else if (!r.empty()) {
                    visit({move(r), common ? common : t.mask, t.mode, bad}, next);
                } else if (!backwards && bad) {
                    throw runtime_error("Possible early alignment");
                }
            });
            if (q.empty() || uint8_t(q.front()) >= 128) break;
            rotate(q.begin(), q.begin() + 1, q.end());
        }
    }

    void run() {
        visit({"", 0, 0, false}, 0);
        cout << (backwards ? "Reverse" : "Forward") << " cap " << cap
             << " visited " << visited;
        if (backwards) cout << " residual signatures " << ends.count;
        else cout << " bridge tests " << probes;
        cout << endl;
    }
};

static string decode(const string& h) {
    if (h.empty() || h.size() > 6 || h.size() % 2)
        throw invalid_argument("Expected one to three bytes");
    string bytes;
    for (size_t i = 0; i < h.size(); i += 2)
        bytes.push_back(char(stoi(h.substr(i, 2), nullptr, 16)));
    return bytes;
}

int main(int argc, char** argv) {
    if (argc != 5) return 2;
    int left = stoi(argv[1]), right = stoi(argv[2]), power = stoi(argv[3]);
    size_t rows = stoul(argv[4]);
    if (left < 0 || right < 0 || power < 1 || power > 27 || rows < 40000)
        return 3;
    vector<Edge> all;
    string x, y;
    int m, d;
    bool bad;
    Mask mask;
    while (cin >> x >> y >> m >> bad >> d >> mask) {
        if (d < 0 || !mask || (m != 4 && m != 8 && m != 13)) return 4;
        all.push_back({decode(x), decode(y), m, d, bad, mask});
    }
    if (!cin.eof() || all.size() != rows) return 5;
    Ends ends(power);
    Side(all, true, right, ends).run();
    Side(all, false, left, ends).run();
    cout << "No join" << endl;
}
