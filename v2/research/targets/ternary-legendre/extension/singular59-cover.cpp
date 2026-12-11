// Prove or disprove a covering claim on the projective line using complete extension trees.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;
constexpr int p = 59, size = p + 1;
constexpr Mask bit(int i) { return Mask{1} << i; }
constexpr Mask full = bit(size)-1;
int first(Mask x) { return __builtin_ctzll(x); }
int weight(Mask x) { return __builtin_popcountll(x); }
void require(bool ok, const char *why) { if (!ok) throw std::runtime_error(why); }

struct Cover {
    // The first k+1 sites specify the block. The first k are the induction hypothesis.
    std::array<int, size> point{}, label{};
    std::array<int, p> inverse{};
    int choose[size+1][7]{};
    std::vector<Mask> completing;
    std::array<int, size> selected{};
    std::array<Mask, size+1> visited{};
    int target, k;
    Mask avoidance = 0;

    Cover(int width, int goal) : target(goal), k(width) {
        int i = 0;
        for (int j : {p,0,1,5,2,11}) point[i++] = j;
        for (int j = 0; j < p; ++j)
            if (std::find(point.begin(),point.begin()+6,j)==point.begin()+6) point[i++] = j;
        require(i == size, "point count");
        for (int j = 0; j < size; ++j) label[point[j]] = j;
        for (int j = 1; j < p; ++j)
            for (int l = 1; l < p; ++l)
                if (j*l % p == 1) inverse[j] = l;
        for (int n = 0; n <= size; ++n) {
            choose[n][0] = 1;
            if (n) for (int r = 1; r <= 6; ++r)
                choose[n][r] = choose[n-1][r-1]+choose[n-1][r];
        }
        completing.resize(choose[size][k]);
    }

    int index(Mask subset) const {
        int result = 0, rank = 1;
        for (; subset; subset &= subset-1) result += choose[first(subset)][rank++];
        return result;
    }

    void build() {
        // The last pole denotes an affine map, all other maps are b+a/(x-pole).
        int incidence = 0;
        for (int pole = 0; pole <= p; ++pole) {
            for (int a = 1; a < p; ++a) {
                for (int b = 0; b < p; ++b) {
                    Mask block = 0;
                    for (int i = 0; i <= k; ++i) {
                        int x = point[i], y;
                        if (pole == p) y = x == p ? p : (a*x+b)%p;
                        else if (x == pole) y = p;
                        else if (x == p) y = b;
                        else y = (b + a*inverse[(x+p-pole)%p])%p;
                        block |= bit(label[y]);
                    }
                    require(weight(block) == k+1, "map collapsed a block");
                    for (Mask w = block; w; w &= w-1) {
                        Mask omitted = w & -w;
                        Mask& out = completing[index(block ^ omitted)];
                        if (!(out & omitted)) ++incidence;
                        out |= omitted;
                    }
                }
            }
        }
        require(incidence % (k+1) == 0, "incomplete orbit");
        std::cout << "blocks " << incidence/(k+1) << '\n';
    }

    // The path is strictly increasing. Index its subsets by the combinatorial number system.
    template<int remaining>
    Mask forbidden(int end, int offset) const {
        Mask out = 0;
        for (int j = remaining-1; j < end; ++j) {
            int next = offset + choose[selected[j]][remaining];
            if constexpr (remaining == 1) out |= completing[next];
            else out |= forbidden<remaining-1>(j, next);
        }
        return out;
    }

    template<int width>
    void extend(int n, Mask available, Mask used) {
        ++visited[n];
        if (n == target) {
            avoidance = used;
            return;
        }
        while (n + weight(available) >= target && !avoidance) {
            int x = first(available);
            available &= available-1;
            selected[n] = x;
            Mask veto = forbidden<width-1>(n, choose[x][width]);
            extend<width>(n+1, available & ~veto, used | bit(x));
        }
    }

    void run() {
        build();
        Mask seed = bit(k)-1;
        for (int i = 0; i < k; ++i) selected[i] = i;
        Mask initial = (full ^ seed) & ~completing[index(seed)];
        if (k == 3) extend<3>(k,initial,seed);
        if (k == 4) extend<4>(k,initial,seed);
        if (k == 5) extend<5>(k,initial,seed);
        std::cout << "step " << k << " target " << target << " nodes";
        for (int n = k; n <= target; ++n) std::cout << ' ' << visited[n];
        std::cout << '\n';
        if (avoidance) {
            std::cout << "avoider";
            for (int j = 0; j < size; ++j)
                if (avoidance & bit(j)) std::cout << ' ' << point[j];
            std::cout << '\n';
        } else std::cout << "covered\n";
    }
};

int main(int argc, char **argv) {
    try {
        require(argc == 3, "use WIDTH TARGET");
        int k = std::stoi(argv[1]), target = std::stoi(argv[2]);
        require(k >= 3 && k <= 5 && target >= k && target <= 20, "parameter range");
        Cover(k,target).run();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
