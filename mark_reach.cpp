// Minimum length needed to reach a B7 singleton at d = 0.
// Input is the high 29/30 union from mark_reach.py. See MARK_REACH.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
constexpr int limit = 34;
constexpr unsigned char goal = 0xb7;
struct Rule {
    int second;   // -1 for a singleton
    std::string out;
    bool emits;
};
std::array<std::vector<Rule>, 256> moves;

// Relax the first pass through the bytes already in the queue.
// dist and first are separate minima. They need not use the same parse.
bool possible(const std::string& q, int left) {
    const int n = int(q.size());
    assert(n > 0 && n <= limit);
    std::array<int, limit+1> dist, first;
    dist.fill(limit+1);
    first.fill(limit+1);
    dist[0] = 0;
    for (int i = 0; i < n; ++i) {
        if (dist[i] >= left) continue;
        const auto a = static_cast<unsigned char>(q[i]);
        if (a == goal) return true;
        for (const auto& r : moves[a]) {
            if (r.second >= 0 && i+1 < n && r.second != static_cast<unsigned char>(q[i+1]))
                continue;
            const int j = std::min(n, i+1+(r.second >= 0));
            dist[j] = std::min(dist[j], dist[i]+1);
            first[j] = std::min(first[j], first[i]);
            if (r.emits) first[j] = std::min(first[j], dist[i]);
        }
    }
    return dist[n] + std::min(dist[n], first[n]) < left;
}
}

int main() {
    int a, b, c, d;
    std::unordered_set<std::string> seen;
    while (std::cin >> a >> b >> c >> d) {
        assert(a >= 128 && a < 256 && (b == -1 || (b >= 128 && b < 256)));
        assert(c >= 128 && c < 256 && d >= 128 && d < 256);
        moves[a].push_back({b, {char(c), char(d)}, c == goal || d == goal});
        if (b == -1 && a == c) seen.insert(std::string(1, char(d)));
    }
    assert(std::cin.eof() && seen.size() == 3);
    std::vector<std::string> layer(seen.begin(), seen.end());
    for (int i = 2; i <= limit; ++i) {
        std::vector<std::string> next;
        for (const auto& q : layer) {
            const auto x = static_cast<unsigned char>(q.front());
            // Use the next cell for the dot if possible.
            if (x == goal) return 1;
            if (i == limit) continue;
            for (const auto& r : moves[x]) {
                if (r.second >= 0 && r.second != static_cast<unsigned char>(
                        q.size() > 1 ? q[1] : r.out[0])) continue;
                auto z = (q+r.out).substr(1+(r.second >= 0));
                if (possible(z, limit-i) && seen.insert(z).second)
                    next.push_back(std::move(z));
            }
        }
        layer.swap(next);
        std::cout << i << ' ' << layer.size() << ' ' << seen.size() << '\n';
    }
    return 0;
}
