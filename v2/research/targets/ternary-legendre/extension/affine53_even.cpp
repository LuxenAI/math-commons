// Generate possible order-four profiles at 53 when the energy is even.
// Input: the 13-by-13 signed integer cosine grid from affine53_norm.matrix().
// Output: one lexicographic Galois representative per surviving profile.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>

namespace {
constexpr int n = 13;
std::array<int, n> a;
int w[n][n];
long long raw = 0, canonical = 0, survivors = 0;

bool representative() {
    // Rotation of the full 26-entry list (a,-a) is the Galois action.
    for (int shift = 1; shift < 2*n; ++shift) {
        for (int i = 0; i < n; ++i) {
            const int j = (i+shift) % (2*n);
            const int other = j < n ? a[j] : -a[j-n];
            if (other > a[i]) return false;
            if (other < a[i]) break;
        }
    }
    return true;
}

void visit(int i, int remaining, int l1) {
    if (i == n) {
        ++raw;
        if (!representative()) return;
        ++canonical;
        for (const auto& row : w) {
            int dot = 0;
            for (int j = 0; j < n; ++j) dot += a[j]*row[j];
            // Each rounded difference has error < 1 at scale 256.
            if (std::abs(dot)-l1 >= 9*256) return;
        }
        ++survivors;
        for (int j = 0; j < n; ++j) std::printf("%d%c", a[j], j+1<n?' ':'\n');
        return;
    }
    for (int x = -a[0]; x <= a[0]; ++x) {
        if (x*x > remaining) continue;
        a[i] = x;
        visit(i+1, remaining-x*x, l1+std::abs(x));
    }
}
}

int main() {
    for (auto& row : w)
        for (int& x : row)
            if (std::scanf("%d", &x) != 1 || std::abs(x) > 1024) return 2;
    // A canonical representative begins with its maximum absolute entry.
    for (a[0] = 0; a[0]*a[0] <= 19; ++a[0])
        visit(1, 19-a[0]*a[0], a[0]);
    std::fprintf(stderr,"leaves=%lld canonical=%lld profiles=%lld\n", raw, canonical, survivors);
    return 0;
}
