// Optional length-53 filter. Requires the signed profile before rotations.
#include <stdexcept>

namespace spectral {
using U = __uint128_t;
using L = uint64_t;
constexpr int dim = 26;
constexpr int primes[] = {1073741311, 1073740781, 1073740463, 1073739721};

bool prime(int q) {
    for (int d = 2; d*d <= q; ++d)
        if (q % d == 0) return false;
    return q > 1;
}

L power(L a, L b, L q) {
    L x = 1;
    while (b) {
        if (b & 1) x = x*a % q;
        a = a*a % q;
        b /= 2;
    }
    return x;
}

struct CRT {
    int weights[4][dim][dim]{};
    U bound = 1, product[5] = {1};
    L inverse[4]{};
    CRT() {
        for (int i = 0; i < dim; ++i) bound *= 18;
        for (int i = 0; i < 4; ++i) {
            int q = primes[i];
            if (!prime(q) || (q-1) % 53 || product[i] % q == 0)
                throw std::logic_error("bad auxiliary prime");
            product[i+1] = product[i]*q;
            inverse[i] = power(product[i] % q, q-2, q);
            int z = 1;
            for (int g = 2; z == 1; ++g) z = power(g, (q-1)/53, q);
            for (int k = 1; k <= dim; ++k)
                for (int j = 0, s = 1; j < dim; ++j, s = s*2 % 53) {
                    int t = s*k % 53;
                    weights[i][k-1][j] = (power(z,t,q) + power(z,53-t,q)) % q;
                }
        }
        if (product[4] <= bound) throw std::logic_error("CRT range too small");
    }

    U norm(const std::array<int8_t,29>& v) const {
        int d[dim];
        for (int j = 0; j < dim; ++j) {
            if (v[j] % 2) throw std::logic_error("odd profile entry");
            d[j] = v[j]/2;
        }
        U n = 0;
        for (int i = 0; i < 4; ++i) {
            int q = primes[i];
            L value = 1;
            for (int k = 0; k < dim; ++k) {
                int64_t t = 18;
                for (int j = 0; j < dim; ++j) t -= int64_t(weights[i][k][j])*d[j];
                value = value*((t % q + q) % q) % q;
            }
            L digit = (value + q - L(n % q))*inverse[i] % q;
            n += product[i]*digit;
        }
        return n;
    }
};

std::vector<int> inert;
uint64_t total = 0, outside = 0, odd = 0;
std::vector<U> norms;

void check(const std::array<int8_t,29>& v) {
    static CRT crt;
    if (inert.empty())
        for (int q = 317; q <= 50000; q += 318)
            if (prime(q)) inert.push_back(q);
    ++total;
    U n = crt.norm(v);
    if (!n || n > crt.bound) {
        ++outside;
        return;
    }
    if (n % 53 != 52) throw std::logic_error("unexpected norm residue");
    for (int q : inert) {
        if (n % q) continue;
        U residual = n;
        int exponent = 0;
        do {
            residual /= q;
            ++exponent;
        } while (residual % q == 0);
        if (exponent % 2) {
            ++odd;
            return;
        }
    }
    norms.push_back(n);
#ifdef EMIT_MATE_PROFILES
    // One row per retained norm, in the same order, on a separate stream.
    std::string row;
    for (int j = 0; j < dim; ++j) {
        row += std::to_string(int(v[j])/2);
        row += j+1 == dim ? '\n' : ' ';
    }
    std::cerr << row;
#endif
}

void finish() {
    std::cout << total << " " << outside << " " << odd << " "
              << inert.size() << " " << norms.size() << "\n";
    for (U n : norms) std::cout << L(n >> 64) << " " << L(n) << "\n";
}
}
