// Read parameters certified by reflect.py. Build with a C++17 compiler.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <cstdlib>
#include <string>
#include <vector>

#ifdef CHECK_MATE_NORMS
#include "prime.hpp"
#elif defined(CHECK_MATE_59)
#include "prime59.hpp"
#endif

using namespace std;
using Mask = uint64_t;
constexpr int max_lags = 29, scale = 256;
using Vector = array<int16_t, max_lags>;
using Profile = array<int8_t, max_lags>;

int p, h, m, g;
int residue[max_lags], cosine[2 * max_lags + 1];
Mask pair_bits[max_lags], full;
vector<unsigned> choices;
uint64_t zero_sets, orbits, after_zero, after_bins;

struct Entry {
    Profile profile;
    Mask zeros, ones;
    int sign, offset;
};
vector<Entry> entries;

int pop(Mask x) {
    return __builtin_popcountll(x);
}

Mask rotate_bits(Mask x, int s) {
    return ((x << s) & full) | (x >> (p - s));
}

void store(Mask zeros, Mask ones) {
    ++after_bins;
    Profile diff{};
    for (int k = 0; k < m; ++k) {
        int s = residue[k];
        Mask unequal = (zeros ^ rotate_bits(zeros, s)) | (ones ^ rotate_bits(ones, s));
        diff[k] = p - pop(unequal) - (h - 1);
    }
#ifdef CHECK_MATE_NORMS
    spectral::check(diff);
    return;
#elif defined(CHECK_MATE_59)
    spectral59::check(diff);
    return;
#endif
    // Store the smallest rotation of each sign separately, including ties.
    for (int sign : {1, -1}) {
        int best = 0;
        for (int k = 1; k < m; ++k) {
            for (int j = 0; j < m; ++j) {
                int a = diff[(k + j) % m], b = diff[(best + j) % m];
                if (a == b) continue;
                if (sign * a < sign * b) best = k;
                break;
            }
        }
        Profile key{};
        for (int j = 0; j < m; ++j) key[j] = sign * diff[(best + j) % m];
        entries.push_back({key, zeros, ones, sign, best});
    }
}

struct Partial {
    Vector coeff{};
    Mask ones = 0;
};

// All subset sums for a contiguous range of the nonzero-colored positions.
void fill_table(vector<Partial>& table, const vector<int>& free, int start) {
    for (unsigned i = 1; i < table.size(); ++i) {
        const auto& prev = table[i & (i - 1)];
        int j = free[start + __builtin_ctz(i)];
        table[i].ones = prev.ones | pair_bits[j];
        for (int k = 0; k < m; ++k)
            table[i].coeff[k] = prev.coeff[k] + 2 * cosine[residue[j] * (k + 1) % p];
    }
}

int ceil_sqrt(int r) {
    int lo = 0, hi = 8192;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (mid * mid < r) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}

void scan(unsigned code, int orbit_size) {
    ++orbits;
    zero_sets += orbit_size;
    Mask zeros = 1;
    vector<int> free;
    for (int i = 0; i < m; ++i) {
        if (code >> i & 1) zeros |= pair_bits[i];
        else free.push_back(i);
    }
    int half = h / 2;
    // Color the last available pair 1 to quotient the interchange of 1 and 2.
    int last = free.back();
    Vector bound{}, base{};
    for (int k = 0; k < m; ++k) {
        int c = scale;
        for (int j = 0; j < m; ++j)
            if (code >> j & 1) c += cosine[residue[j] * (k + 1) % p];
        int d = max(0, abs(c) - half / 2);
        int radicand = 8 * (p + 1) / 3 * scale * scale - 3 * d * d;
        if (radicand < 0) return;
        bound[k] = ceil_sqrt(radicand) + (3 * half) / 2;
        base[k] = c + 2 * cosine[residue[last] * (k + 1) % p];
    }

    after_zero += choices.size();
    vector<Partial> left(1 << half), right(1 << (half - 1));
    left[0] = {base, pair_bits[last]};
    fill_table(left, free, 0);
    fill_table(right, free, half);
    for (unsigned choice : choices) {
        const auto& a = left[choice & (left.size() - 1)];
        const auto& b = right[choice >> half];
        int k = 0;
        while (k < m && abs(a.coeff[k] + b.coeff[k]) <= bound[k]) ++k;
        if (k == m) store(zeros, a.ones | b.ones);
    }
}

string decode(const Entry& e) {
    string w;
    for (int j = 0; j < p; ++j) {
        int i = j * residue[e.offset] % p;
        w += (e.zeros >> i & 1) ? '0' : (e.ones >> i & 1) ? '1' : '2';
    }
    return w;
}

int main() {
    static_assert(sizeof(int) >= 4, "requires 32-bit or wider int");
    if (!(cin >> p >> g) || p < 5 || p > 59 || p % 6 != 5) return 1;
    for (int j = 0; j < p; ++j)
        if (!(cin >> cosine[j]) || abs(cosine[j]) > 512) return 1;
    m = (p - 1) / 2;
    h = (p + 1) / 3;
#ifdef CHECK_MATE_NORMS
    if (p != 53 || g != 2) return 1;
#elif defined(CHECK_MATE_59)
    if (p != 59 || g != 2) return 1;
#endif
    full = (Mask(1) << p) - 1;
    for (int i = 0, j = 1; i < m; ++i, j = j * g % p) {
        residue[i] = j;
        pair_bits[i] = (Mask(1) << j) | (Mask(1) << (p - j));
    }
    for (unsigned x = 0; x < (1u << (h - 1)); ++x)
        if (pop(x) == h / 2 - 1) choices.push_back(x);

    // The multiplicative action is cyclic in these coordinates. Keep one
    // minimum for each orbit of zero sets, counting the actual orbit size.
    unsigned limit = 1u << m;
    for (unsigned code = 0; code < limit; ++code) {
        if (pop(code) != h / 2 - 1) continue;
        unsigned c = code;
        int size = 0;
        do {
            c = ((c << 1) & (limit - 1)) | (c >> (m - 1));
            ++size;
        } while (c > code);
        if (c == code) scan(code, size);
    }
#ifdef CHECK_MATE_59
    spectral59::finish();
    cout << "# grid ";
#endif
    cout << p << " " << zero_sets << " " << orbits << " " << orbits * choices.size()
         << " " << after_zero << " " << after_bins << endl;
#ifdef CHECK_MATE_NORMS
    spectral::finish();
    return 0;
#elif defined(CHECK_MATE_59)
    return !cout;
#endif
    sort(entries.begin(), entries.end(), [](const auto& a, const auto& b) {
        return a.profile < b.profile;
    });
    for (size_t i = 1; i < entries.size(); ++i) {
        const auto &a = entries[i - 1], &b = entries[i];
        if (a.profile == b.profile && a.sign != b.sign) {
            cout << decode(a) << " " << decode(b) << endl;
            return 0;
        }
    }
    cout << "none" << endl;
}
