// Enumerate one representative per cyclic shift in the binary norm-one group.
// The two modes work respectively in F2[Z]/(Z^p-1) and F2[Z]/Phi_p.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint64_t;

void require(bool ok, const char* why) {
    if (!ok) throw std::runtime_error(why);
}

int weight(Word a) { return static_cast<int>(std::bitset<64>(a).count()); }

struct Algebra {
    int p;
    Word all;
    bool field;

    Word times_z(Word a) const {
        if (field) {
            a <<= 1;
            return (a >> (p - 1)) ? a ^ all : a;
        }
        return ((a << 1) & all) | (a >> (p - 1));
    }

    Word multiply(Word a, Word b) const {
        Word result = 0;
        while (b) {
            if (b & 1) result ^= a;
            a = times_z(a);
            b >>= 1;
        }
        return result;
    }

    Word power(Word a, Word n) const {
        Word result = 1;
        while (n) {
            if (n & 1) result = multiply(result, a);
            a = multiply(a, a);
            n >>= 1;
        }
        return result;
    }

    Word rotate(Word a, int k) const {
        return ((a << k) & all) | (a >> (p-k));
    }

    Word dilate(Word a, int k) const {
        Word result = 0;
        for (int j=0; j<p; ++j)
            if ((a >> j) & 1) result |= Word{1} << ((k*j) % p);
        return result;
    }

    Word canonical(Word a) const {
        Word least = a;
        for (int k=1; k<p; ++k) {
            Word b = dilate(a,k);
            for (int t=0; t<p; ++t) least = std::min(least,rotate(b,t));
        }
        return least;
    }
};

std::vector<Word> primes(Word n) {
    std::vector<Word> factors;
    for (Word d=2; d<=n/d; ++d) {
        if (n%d) continue;
        factors.push_back(d);
        do { n /= d; } while (n%d == 0);
    }
    if (n>1) factors.push_back(n);
    return factors;
}

bool has_order(const Algebra& a, Word g, Word order, const std::vector<Word>& factors) {
    if (a.power(g,order)!=1) return false;
    for (Word q : factors) if (a.power(g,order/q)==1) return false;
    return true;
}

Word generator(const Algebra& a, Word order) {
    const auto factors = primes(order);
    for (Word v=2; v<a.all; ++v) {
        Word g;
        if (a.field) {
            if (v >> (a.p-1)) break;
            g = a.power(v,order-2); // q-1, where the norm-one group has order q+1
        } else {
            if (weight(v)%2==0) continue;
            Word reversed = a.dilate(v,a.p-1);
            g = a.multiply(v,a.power(reversed,(Word{1} << (a.p-1))-2));
        }
        if (has_order(a,g,order,factors)) return g;
    }
    throw std::runtime_error("no generator found");
}

// Byte tables apply the binary linear map x -> step*x in the cyclic ring.
struct CyclicTable {
    std::array<std::array<Word,256>,8> part{};
    CyclicTable(const Algebra& a, Word step) {
        for (int j=0; j<a.p; ++j) {
            int bit = 1 << (j%8);
            for (int i=0; i<bit; ++i) part[j/8][i+bit] = part[j/8][i]^step;
            step = a.times_z(step);
        }
    }
    Word apply(Word x) const {
        Word y=0;
        for (int j=0; x; ++j,x>>=8) y ^= part[j][x & 255];
        return y;
    }
};

void census(int p, bool field) {
    require(p==11 || p==19 || p==59,"supported periods: 11,19,59");
    Algebra a{p,(Word{1}<<p)-1,field};
    Word order=(Word{1}<<((p-1)/2))+1, n=order/p;
    require(order%p==0 && std::gcd(n,Word(p))==1 && n%3==0,"shift complement");
    Word step = a.power(generator(a,order),p);
    require(has_order(a,step,n,primes(n)),"invalid rotation transversal");
    std::vector<Word> all(p+1), admissible(p+1), least_words;
    int minimum=p+1;
    auto scan = [&](auto advance) {
        Word v=1;
        for (Word i=0; i<n; ++i) {
            Word mask = field && weight(v)%2==0 ? v^a.all : v;
            int w=weight(mask);
            ++all[w];
            if (i%(n/3)!=0) { // omit the three powers of order dividing 3
                ++admissible[w];
                if (w<minimum) { minimum=w; least_words.clear(); }
                if (w==minimum) least_words.push_back(mask);
            }
            v = advance(v);
        }
        require(v==1,"wrong final group value");
    };
    if (field) {
        scan([&](Word x) { return a.multiply(x,step); });
    } else {
        CyclicTable table(a,step);
        scan([&](Word x) { return table.apply(x); });
    }
    std::map<Word,int> classes;
    for (Word m : least_words) ++classes[a.canonical(m)];
    std::cout << "p " << p << " rotations " << n << "\n";
    for (int w=0; w<=p; ++w)
        if (all[w]) std::cout << "weight " << w << " all " << all[w]
                              << " admissible " << admissible[w] << "\n";
    for (const auto& kv : classes)
        std::cout << "minimum " << minimum << " mask " << kv.first
                  << " rotations " << kv.second << "\n";
}

int main(int argc, char** argv) {
    try {
        require(argc==3,"usage: census PERIOD cyclic|field");
        std::string mode=argv[2];
        require(mode=="cyclic" || mode=="field","unknown mode");
        census(std::stoi(argv[1]),mode=="field");
    } catch (const std::exception& error) {
        std::cerr << error.what() << "\n";
        return 1;
    }
}
