// At length 53 or 59, enumerate one word with conjugating reflection X[-j] = conj(X[j]).
// Input comes from conjugate.py. All rounding errors are accounted for below.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>

using I = std::int64_t;
template<int p>
struct Engine {
    static constexpr int m = (p-1)/2, signs = (p+1)/3;
    static constexpr int left_bits = signs/2, right_bits = left_bits-1;
    static constexpr int zero_pairs = signs/2-1;
    static constexpr I error = (3*zero_pairs + signs+1)/2;
    using Values = std::array<I,m>;

    I scale, cap, cosine[p], sine[p];
    int residue[m];
    std::uint64_t zero_sets, orbits, after_zero, survivors, boundary;

    struct Row {
        std::array<int,signs> pos{};
        std::array<Values,signs> coeff{};
        Values bound{};
    };

    template <int bits>
    void fill(std::array<Values, (1<<bits)>& table, const Row &row, int start) {
        for (unsigned i = 1; i < table.size(); ++i) {
            const int col = start + __builtin_ctz(i);
            const auto &prev = table[i & (i-1)];
            for (int k=0; k<m; ++k)
                table[i][k] = prev[k] - 2*row.coeff[col][k];
        }
    }

    void emit(const Row &row, unsigned mask, const Values &a, const Values &b) {
        ++survivors;
        bool near = false;
        for (int k=0; k<m; ++k)
            if (std::abs(a[k]+b[k]) > row.bound[k]-2*error) near = true;
        if (near) ++boundary;
        std::array<char,p+1> word{};
        word.fill('0');
        for (int j=0; j<signs; ++j) {
            int x = row.pos[j];
            word[x] = (mask >> j & 1) ? '2' : '1';
            word[p-x] = (mask >> j & 1) ? '1' : '2';
        }
        word[p] = '\n';
        std::cout.write(word.data(), p+1);
    }

    void scan(unsigned code, int size) {
        ++orbits;
        zero_sets += size;
        Row row;
        int count=0;
        for (int j=0; j<m; ++j)
            if (!(code >> j & 1)) row.pos[count++] = residue[j];
        if (count != signs) std::abort();

        Values limit{};
        std::array<int,m> order{};
        for (int k=1; k<=m; ++k) {
            I c = scale;
            for (int j=0; j<m; ++j)
                if (code >> j & 1) c += cosine[residue[j]*k%p];
            // At the two frequencies +/-k the larger absolute amplitude is
            // (3|C| + |sum of signed 2 sqrt(3) sin|)/2. C includes the origin.
            limit[k-1] = cap+error-3*std::abs(c);
            if (limit[k-1] < 0) return;
            order[k-1] = k-1;
        }
        after_zero += 1u<<(signs-1);
        std::sort(order.begin(), order.end(), [&](int a,int b){return limit[a]<limit[b];});
        for (int k=0; k<m; ++k) {
            row.bound[k] = limit[order[k]];
            for (int j=0; j<signs; ++j)
                row.coeff[j][k] = sine[row.pos[j]*(order[k]+1)%p];
        }

        // Fix the last sign positive. Split the others into two subset tables.
        std::array<Values,(1<<left_bits)> left;
        std::array<Values,(1<<right_bits)> right;
        for (int k=0; k<m; ++k) {
            left[0][k] = row.coeff[signs-1][k];
            right[0][k] = 0;
            for (int j=0; j<left_bits; ++j) left[0][k] += row.coeff[j][k];
            for (int j=left_bits; j<signs-1; ++j) right[0][k] += row.coeff[j][k];
        }
        fill<left_bits>(left, row, 0);
        fill<right_bits>(right, row, left_bits);
        for (unsigned i=0; i<left.size(); ++i) {
            const auto &a = left[i];
            for (unsigned j=0; j<right.size(); ++j) {
                const auto &b = right[j];
                int k=0;
                while (k<m && std::abs(a[k]+b[k]) <= row.bound[k]) ++k;
                if (k==m) emit(row, i | (j<<left_bits), a, b);
            }
        }
    }

    int run() {
        if (!(std::cin >> scale >> cap) || scale != (I(1)<<45)
                || cap < 20*scale || cap > 24*scale) return 1;
        for (auto& x: cosine) if (!(std::cin>>x) || x < -2*scale || x > 2*scale) return 1;
        for (auto& x: sine) if (!(std::cin>>x) || x < -4*scale || x > 4*scale) return 1;
        for (int i=0,x=1; i<m; ++i,x=x*2%p) residue[i]=x;
        constexpr unsigned limit=1u<<m;
        for (unsigned code=0; code<limit; ++code) {
            if (__builtin_popcount(code)!=zero_pairs) continue;
            unsigned next=code;
            int size=0;
            do {
                next=((next<<1)&(limit-1)) | (next>>(m-1));
                ++size;
            } while (next>code);
            if (next==code) scan(code, size);
        }
        std::cout.flush();
        if (!std::cout) return 2;
        std::cerr << p << ' ' << zero_sets << ' ' << orbits << ' '
                  << (orbits<<(signs-1)) << ' ' << after_zero << ' '
                  << survivors << ' ' << boundary << '\n';
        return 0;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    int p;
    if (!(std::cin >> p)) return 1;
    if (p == 53) return Engine<53>{}.run();
    if (p == 59) return Engine<59>{}.run();
    return 1;
}
