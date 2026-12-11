// Independent integer profile join on every word emitted by the period-53 power filter.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Mask = std::uint64_t;
using Token = std::pair<int,int>;
using Profile = std::vector<Token>;

static void require(bool ok, const char* why) {
    if (!ok) throw std::runtime_error(why);
}

static Profile count(const std::vector<int>& x) {
    const int p = int(x.size());
    Profile value(p);
    for (int lag = 1; lag < p; ++lag) {
        int delta[3]{};
        for (int i = 0; i < p; ++i)
            ++delta[(x[(i+lag)%p] - x[i] + 3)%3];
        require((delta[1]-delta[2])%3 == 0, "transition counts");
        value[lag] = {delta[0], (delta[1]-delta[2])/3};
    }
    return value;
}

static Profile dual(Profile v) {
    int target = 2*(int(v.size())+1)/3-2;
    for (std::size_t j = 1; j < v.size(); ++j)
        v[j] = {target-v[j].first, -v[j].second};
    return v;
}

// Numeric lag order. For the relaxed check, erase all orientation signs.
static Profile key(const Profile& v, bool strict) {
    const int p = int(v.size());
    Profile best, candidate(p/2);
    for (int stride = 1; stride <= (strict ? p-1 : p/2); ++stride) {
        for (int j = 1; j <= p/2; ++j) {
            auto [a,b] = v[(j*stride)%p];
            candidate[j-1] = {a,strict ? b : std::abs(b)};
        }
        if (best.empty() || candidate < best) best = candidate;
    }
    return best;
}

static void control() {
    std::vector<int> a,b;
    for (char x : std::string("01112012202")) a.push_back(x-'0');
    for (char x : std::string("02221021101")) b.push_back(x-'0');
    require(dual(count(a)) == count(b), "positive control is not a pair");
    for (int stride = 1; stride < 11; ++stride) {
        std::vector<int> transformed;
        for (int i = 0; i < 11; ++i) transformed.push_back((3-b[i*stride%11])%3);
        for (bool strict : {false,true})
            require(key(dual(count(a)),strict) == key(count(transformed),strict), "lost control");
    }
}

int main(int argc, char** argv) {
    try {
        control();
        require(argc == 9, "supply all eight even-*.words files");
        std::map<Profile,int> relaxed, oriented;
        int rows = 0, boundary = 0, possible = 0;
        std::array<int,27> histogram{};
        std::vector<Profile> duals;
        for (int i = 1; i < argc; ++i) {
            std::ifstream input(argv[i]);
            require(bool(input), "missing word shard");
            std::string label;
            Mask e, f;
            int support, certified;
            while (input >> label) {
                require(bool(input >> e >> f >> support >> certified) && label == "word", "word record");
                require(!(e&f) && !((e|f)>>53) && __builtin_popcountll(e)==17 &&
                        __builtin_popcountll(f)==18 && (certified==0 || certified==1), "physical masks");
                std::vector<int> x;
                for (int j = 0; j < 53; ++j)
                    x.push_back(e>>j&1 ? 0 : f>>j&1 ? 1 : 2);
                Profile value = count(x);
                int active = 0;
                bool viable = true;
                for (int j = 1; j <= 26; ++j) {
                    auto [m,w] = value[j];
                    require(w%2==0, "odd winding in input");
                    active += w!=0;
                    if (m>34) viable=false;
                }
                require(active==support, "support count");
                ++rows;
                ++histogram[active];
                boundary += !certified;
                if (!viable) continue;
                ++possible;
                ++relaxed[key(value,false)];
                ++oriented[key(value,true)];
                duals.push_back(dual(value));
            }
            require(input.eof(),"incomplete input");
        }
        int endpoints = 0, signed_endpoints = 0;
        for (const auto &value : duals) {
            endpoints += relaxed.count(key(value,false));
            signed_endpoints += oriented.count(key(value,true));
        }
        std::cout << "rows " << rows << " boundary " << boundary << " eligible " << possible
                  << " relaxed_keys " << relaxed.size() << " signed_keys " << oriented.size()
                  << " relaxed_endpoints " << endpoints << " signed_endpoints " << signed_endpoints << "\n";
        for (int j = 0; j <= 26; ++j)
            if (histogram[j]) std::cout << j << " " << histogram[j] << "\n";
        require(rows==280153 && boundary==14 && possible==rows, "catalog totals");
        require(relaxed.size()==std::size_t(rows) && oriented.size()==std::size_t(rows),
                "repeated profile");
        require(!endpoints && !signed_endpoints, "complementary profile");
    } catch (const std::exception &e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
