// Independent check using literal point differences and all multipliers, without a norm filter.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Mask = std::uint64_t;
constexpr int p = 59;
constexpr Mask bit(int j) { return Mask{1} << j; }
void require(bool ok, const char *why) { if (!ok) throw std::runtime_error(why); }

template<int prime>
struct Compare {
    static constexpr int n = (prime-1)/2;
    static constexpr int target = (2*prime-4)/3;
    using Row = std::array<int,prime>;
    using Profile = std::array<signed char,n>;
    std::map<Profile,Mask> frequency;
    Mask rows = 0;

    static int distance(int d) {
        int r = d % prime;
        return std::min(r,prime-r);
    }

    static Profile agreements(const Row& row) {
        Profile a{};
        for (int i = 0; i < prime; ++i)
            for (int j = i+1; j < prime; ++j)
                if (row[i] == row[j]) ++a[distance(j-i)-1];
        return a;
    }

    static Profile canonical(const Profile& a) {
        Profile best = a;
        for (int d = 2; d <= n; ++d) {
            Profile b;
            for (int j = 1; j <= n; ++j) b[j-1] = a[distance(j*d)-1];
            best = std::min(best,b);
        }
        return best;
    }

    void insert(const Row& row) {
        ++frequency[canonical(agreements(row))];
        ++rows;
    }

    Mask pairs() const {
        Mask total = 0;
        for (auto& [key,count] : frequency) {
            Profile b;
            for (int j = 0; j < n; ++j) b[j] = target-key[j];
            auto it = frequency.find(canonical(b));
            if (it == frequency.end() || it->first < key) continue;
            total += it->first == key ? count*(count+1)/2 : count*it->second;
        }
        return total;
    }
};

void control() {
    const char *x = "00202111221", *y = "02201121012";
    Compare<11>::Row a{}, b{};
    for (int i = 0; i < 11; ++i) a[i] = x[i]-'0';
    Compare<11> table;
    table.insert(a);
    require(table.pairs() == 0, "bad negative control");
    for (int d = 1; d <= 10; ++d) {
        for (int t = 0; t < 11; ++t) {
            for (int i = 0; i < 11; ++i) b[(i*d+t)%11] = y[i]-'0';
            table.insert(b);
        }
    }
    require(table.frequency.size() == 2 && table.pairs() == 110, "missed positive controls");
}

struct Audit {
    std::array<bool,p> squares{};
    Compare<p> table;
    Mask previous = 0, total = 0;
    bool seen_fixture = false;

    Audit() {
        for (int i = 1; i < p; ++i) squares[i*i%p] = true;
    }

    void add(Mask mask, int stabilizer) {
        require(mask > previous && mask < bit(p), "row order");
        previous = mask;
        std::vector<int> sites;
        int sum = 0;
        for (int j = 0; j < p; ++j) {
            if (mask & bit(j)) {
                sites.push_back(j);
                sum += j;
            }
        }
        require(sites.size() == 19 && sum % p == 0, "wrong size or centroid");
        int fixed = 0;
        for (int d = 1; d < p; ++d) {
            Mask moved = 0;
            for (int i : sites) moved |= bit(i*d%p);
            require(moved >= mask, "nonminimal representative");
            if (moved == mask) ++fixed;
            if (moved == 570831255185130367ULL) seen_fixture = true;
        }
        require(fixed == stabilizer && (fixed == 1 || fixed == 2), "stabilizer");
        total += p*(p-1)/fixed;
        Compare<p>::Row row{};
        int ones = 0;
        for (int j = 0; j < p; ++j) {
            int count = 0;
            for (int i : sites) count += squares[(j+p-i)%p];
            if (mask & bit(j)) require(count % 2 == 1, "deficient overlap");
            else {
                row[j] = 1+count%2;
                if (row[j] == 1) ++ones;
            }
        }
        require(ones == 20, "unbalanced row");
        table.insert(row);
    }

    void run() {
        std::string tag;
        Mask mask;
        int stabilizer;
        while (std::cin >> tag && tag == "mask") {
            require(bool(std::cin >> mask >> stabilizer), "mask format");
            add(mask,stabilizer);
        }
        Mask raw, projective, affine, mass;
        require(tag == "complete" && bool(std::cin >> raw >> projective >> affine >> mass),
                "missing trailer");
        require(!(std::cin >> tag) && std::cin.eof(), "extra data");
        require(seen_fixture && table.rows == affine && total == mass, "fixture or totals");
        Mask result = table.pairs();
        std::cout << "affine " << table.rows << " labelled " << total
                  << " profiles " << table.frequency.size() << " complementary " << result << '\n';
    }
};
}

int main(int argc, char **argv) {
    try {
        control();
        if (argc == 2 && std::string(argv[1]) == "control") {
            std::cout << "period 11: all 110 positive controls passed\n";
        } else {
            require(argc == 1,"use control or pipe in masks");
            Audit().run();
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
