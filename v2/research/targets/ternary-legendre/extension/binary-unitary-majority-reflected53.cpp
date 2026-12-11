// Use the same physical kernel and exact integer lag checker as the reflected 17-set search.
#include <map>
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_reflected53_entry
#include "binary-unitary-reflected53.cpp"
#undef main
#pragma GCC diagnostic pop

Scan operator_for(Word s) {
    require(!(s & ~full) && count(s)==13, "weight-13 support required");
    Scan scan;
    scan.h = 0;
    for (int j=0; j<p; ++j) {
        scan.columns[j] = rotate(s,j);
        require(count(s & scan.columns[j]) % 2 == (j==0), "support is not unitary");
        if (j && dilate(s,j)==s) scan.h |= bit(j);
    }
    return scan;
}

void inventory(const Scan& scan) {
    std::array<Word,26> pair{}, transformed{};
    for (int j=0; j<26; ++j) {
        pair[j] = bit(j+1) | bit(p-1-j);
        transformed[j] = scan.columns[j+1] ^ scan.columns[p-1-j];
    }
    int right_size=0, admitted=0;
    for (Word choice=511; choice<bit(26);) {
        Word a=0, b=0;
        for (Word v=choice; v; v &= v-1) {
            a |= pair[first(v)];
            b ^= transformed[first(v)];
        }
        if (count(b)==18) {
            ++right_size;
            if (scan.canonical(a)) {
                std::cout << a << ' ' << b << '\n';
                ++admitted;
            }
        }
        Word low=choice & -choice, next=choice+low;
        choice=next | (((choice^next)/low)>>2);
    }
    std::cerr << "output weight 18 " << right_size << " canonical " << admitted << '\n';
}

void complete(const Scan& scan, Word a) {
    require(!(a & ~full) && !(a&1) && count(a)==18 && dilate(a,p-1)==a, "invalid majority mask");
    Word b=scan.image(a);
    require(count(b)==18 && scan.canonical(a), "inadmissible reflected case");
    const auto basis=scan.kernel(a,b);
    const Word size=bit(static_cast<int>(basis.size()));
    Word f=0, g=0;
    std::array<Word,55> counts{};
    counts[0]=size;
    for (Word i=0; i<size; ++i) {
        if (i) {
            const Lift& move=basis[first(i)];
            f ^= move.f;
            g ^= move.g;
        }
        if (count(f)!=17) continue;
        ++counts[1];
        if (count(g)!=17) continue;
        ++counts[2];
        int j=1;
        for (; j<p && Scan::lag(a,f,b,g,j); ++j) ++counts[j+2];
        if (j==p) std::cout << "pair " << f << ' ' << g << '\n';
    }
    std::cout << "counts " << a << ' ' << b;
    for (Word n:counts) std::cout << ' ' << n;
    std::cout << '\n' << std::flush;
}

int main(int argc,char** argv) {
    try {
        if (argc==3 && std::string(argv[1])=="list") inventory(operator_for(std::stoull(argv[2])));
        else if (argc==2 && std::string(argv[1])=="stream") {
            std::map<Word,Scan> scans;
            Word s,a;
            while (std::cin>>s>>a) {
                if (!scans.count(s)) scans.emplace(s,operator_for(s));
                complete(scans.at(s),a);
            }
            require(std::cin.eof(),"bad input");
        } else throw std::runtime_error("use list SUPPORT or stream with SUPPORT MASK lines");
        return 0;
    } catch (const std::exception& err) {
        std::cerr << err.what() << '\n';
        return 1;
    }
}
