// Reuse the source-pinned quartic search without changing its original receipts.
#include <map>
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main original_reflected53_main
#include "binary-unitary-reflected53.cpp"
#undef main
#pragma GCC diagnostic pop

Scan for_support(Word support) {
    require((support & ~full) == 0 && count(support) == 13, "weight-13 quotient required");
    Scan scan;
    for (int j = 0; j < p; ++j) {
        scan.columns[j] = rotate(support, j);
        require((count(support & scan.columns[j]) & 1) == (j == 0), "binary unitarity");
    }
    // Scan::h is used by canonical() for the site-index stabilizer; the
    // actual syndrome columns used by image(), kernel() and solve() are above.
    scan.h = 0;
    for (int d = 1; d < p; ++d)
        if (dilate(support,d) == support) scan.h |= bit(d);
    require(scan.h == bit(1), "expected trivial support stabilizer");
    return scan;
}

int main(int argc, char** argv) {
    try {
        if (argc == 3 && std::string(argv[1]) == "list") {
            for_support(std::stoull(argv[2])).list();
        } else if (argc == 2 && std::string(argv[1]) == "stream") {
            std::map<Word, Scan> scans;
            Word support, a;
            while (std::cin >> support >> a) {
                if (!scans.count(support)) scans.emplace(support, for_support(support));
                scans.at(support).solve(a);
                std::cout.flush();
            }
            require(std::cin.eof(), "invalid support or input mask");
        } else {
            throw std::runtime_error("use list SUPPORT or stream on (SUPPORT MASK) lines");
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
