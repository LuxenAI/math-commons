// Reflected deficient-mask census and one-mask exact completion for the quartic quotient.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint64_t;
constexpr int p = 53;
constexpr Word full = (Word{1} << p) - 1;
constexpr Word bit(int i) { return Word{1} << i; }
int count(Word x) { return __builtin_popcountll(x); }
int first(Word x) { return __builtin_ctzll(x); }
void require(bool ok, const char* message) { if (!ok) throw std::runtime_error(message); }

Word rotate(Word x, int n) { return ((x << n) & full) | (x >> (p - n)); }
Word dilate(Word x, int d) {
    Word y = 0;
    while (x) {
        y |= bit(d * first(x) % p);
        x &= x - 1;
    }
    return y;
}

struct Lift { Word f = 0, g = 0; };
struct Scan {
    Word h = 0;
    std::array<Word, p> columns{};
    std::array<bool, p> squares{};

    Scan() {
        for (int i = 0; i < p; ++i) {
            int s = i*i % p;
            squares[s] = true;
            if (i) h |= bit(s*s % p);
        }
        for (int i = 0; i < p; ++i) columns[i] = rotate(h, i);
    }

    bool canonical(Word a) const {
        for (Word t = h; t; t &= t-1)
            if (dilate(a, first(t)) < a) return false;
        return true;
    }

    Word image(Word f) const {
        Word g = 0;
        while (f) {
            g ^= columns[first(f)];
            f &= f-1;
        }
        return g;
    }

    int centered_moment(Word word) const {
        int sum = 0, sum2 = 0;
        while (word) {
            int j = first(word);
            sum += j;
            sum2 += j*j;
            word &= word-1;
        }
        // 17^{-1} = 25 modulo 53.
        int m = (sum2 - 25*(sum % p)*(sum % p)) % p;
        return (m+p) % p;
    }

    int target(Word a, Word b) const {
        return (2*p - centered_moment(a) - centered_moment(b)) % p;
    }

    std::vector<Lift> kernel(Word a, Word b) const {
        std::array<Word, p> pivots{}, inputs{};
        std::vector<Lift> basis;
        for (int j = 0; j < p; ++j) {
            if (a & bit(j)) continue;
            Word f = bit(j), column = columns[j] & b;
            while (column) {
                const int i = first(column);
                if (!pivots[i]) {
                    pivots[i] = column;
                    inputs[i] = f;
                    break;
                }
                column ^= pivots[i];
                f ^= inputs[i];
            }
            if (!column) {
                Word g = image(f);
                require(!(f & a) && !(g & b), "invalid lift");
                basis.push_back({f, g});
            }
        }
        return basis;
    }

    void list() const {
        std::vector<Word> allowed;
        int raw = 0, right_size = 0, canonical_size = 0;
        // Next eight-element subset in numeric order, among antipodal pairs 1..26.
        for (Word choice = 255; choice < bit(26);) {
            Word a = 1;
            for (Word t = choice; t; t &= t-1) {
                int j = first(t)+1;
                a |= bit(j) | bit(p-j);
            }
            ++raw;
            Word b = image(a);
            if (count(b) == 17) {
                ++right_size;
                if (canonical(a)) {
                    ++canonical_size;
                    if (squares[target(a,b)]) allowed.push_back(a);
                }
            }
            Word low = choice & -choice;
            Word next = choice + low;
            choice = next | (((choice ^ next) / low) >> 2);
        }
        std::sort(allowed.begin(), allowed.end());
        for (Word a : allowed) {
            Word b = image(a);
            std::cout << a << ' ' << b << ' ' << target(a,b) << ' ' << kernel(a,b).size() << '\n';
        }
        std::cerr << raw << " masks, " << right_size << " with output size 17, "
                  << canonical_size << " such orbits, " << allowed.size() << " pass the moment\n";
    }

    static bool lag(Word a, Word f, Word b, Word g, int j) {
        Word c = full ^ a ^ f, e = full ^ b ^ g;
        Word ra = rotate(a,j), rf = rotate(f,j), rc = rotate(c,j);
        Word rb = rotate(b,j), rg = rotate(g,j), re = rotate(e,j);
        int same = count(a&ra) + count(f&rf) + count(c&rc) + count(b&rb) + count(g&rg) + count(e&re);
        if (same != 34) return false;
        int ahead = count(f&ra) + count(c&rf) + count(a&rc) + count(g&rb) + count(e&rg) + count(b&re);
        return ahead == 36;
    }

    void solve(Word a) const {
        require((a & ~full) == 0 && count(a) == 17 && dilate(a,p-1) == a && canonical(a), "input orbit");
        Word b = image(a);
        int t = target(a,b);
        require(count(b) == 17 && squares[t], "inadmissible output");
        const auto basis = kernel(a,b);
        const Word limit = bit(static_cast<int>(basis.size()));
        Word f = 0, g = 0, balanced_x = 0, balanced_xy = 0;
        std::array<Word, p-1> passed{};
        for (Word i = 0; i < limit; ++i) {
            if (i) {
                const Lift& change = basis[first(i)];
                f ^= change.f;
                g ^= change.g;
            }
            if (count(f) != 18) continue;
            ++balanced_x;
            if (count(g) != 18) continue;
            ++balanced_xy;
            int j = 1;
            for (; j < p && lag(a,f,b,g,j); ++j) ++passed[j-1];
            if (j == p) std::cout << "pair " << a << ' ' << f << ' ' << b << ' ' << g << '\n';
        }
        std::cout << "complete " << a << ' ' << b << ' ' << t << ' ' << basis.size() << ' '
                  << limit << ' ' << balanced_x << ' ' << balanced_xy;
        for (Word n : passed) std::cout << ' ' << n;
        std::cout << '\n';
    }
};

int main(int argc, char** argv) {
    try {
        Scan scan;
        if (argc == 2 && std::string(argv[1]) == "list") scan.list();
        else if (argc == 3 && std::string(argv[1]) == "solve") scan.solve(std::stoull(argv[2]));
        else throw std::runtime_error("use list or solve MASK");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
