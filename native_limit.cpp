// Complete lead-two reachability, then restrict to states that can finish.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Key = std::uint64_t;
// Queue in the low 32 bits, first scalar first (least significant).
// Prefix ID in high bits. Zero is an empty queue or prefix respectively.
constexpr Key LO = 65535;
constexpr Key BOTH = (Key(1) << 32) - 1;
using Table = std::unordered_map<Key,std::vector<Key>>;
using Set = std::unordered_set<Key>;

int main() {
    Table f, r;
    Key p, c, a, t;
    while (std::cin >> p >> c >> a >> t) {
        assert(p < 512 && c <= LO && a < 512 && t <= BOTH);
        assert(c || (p && !t));
        const Key from = (p << 32) | c, to = (a << 32) | t;
        f[from].push_back(to);
        r[to].push_back(from);
    }
    assert(std::cin.eof() && !f.count(0));
    constexpr Key start = 0xb1;
    Set seen{start};
    std::vector<Key> todo{start};
    for (size_t i = 0; i < todo.size(); ++i) {
        Key u = todo[i], tail = (u & BOTH) >> 16;
        auto pos = f.find(u & (~BOTH | LO));
        if (pos == f.end()) continue;
        for (Key to : pos->second) {
            Key out = to & BOTH;
            if (tail && out > LO) continue;
            Key v = (to & ~BOTH) | tail | (out << (tail ? 16 : 0));
            if (seen.insert(v).second) todo.push_back(v);
        }
    }
    std::cout << seen.size() << '\n';
    assert(seen.count(0));
    todo.assign(1,0);
    Set live{0};
    for (size_t i = 0; i < todo.size(); ++i) {
        Key v = todo[i], q = v & BOTH;
        // Restoring a nonempty queue adds exactly one consumed character,
        // so the unconsumed part has length zero or one.
        for (int length = 0; length <= int(q != 0); ++length) {
            Key tail = length ? q & LO : 0;
            Key suffix = q >> (16*length);
            auto pos = r.find((v & ~BOTH) | suffix);
            if (pos == r.end()) continue;
            for (Key from : pos->second) {
                if (!(from & LO) && tail) continue;
                Key u = from | (tail << 16);
                if (seen.count(u) && live.insert(u).second) todo.push_back(u);
            }
        }
    }
    assert(live.count(start));
    std::sort(todo.begin(),todo.end());
    for (Key u : todo) std::cout << u << '\n';
}
