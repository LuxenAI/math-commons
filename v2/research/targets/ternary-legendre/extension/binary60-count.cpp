// Optional full binary weight enumerator for the basis from binary60.py.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

int main() {
    using U=std::uint64_t;
    std::vector<U> gen;
    U v;
    while(std::cin>>v) {
        if(v>>60) return 1;
        gen.push_back(v);
    }
    if(!std::cin.eof() || gen.size()!=30) return 1;
    std::array<U,61> counts{};
    v=0;
    for(U i=0;i<(U{1}<<30);i++) {
        if(i) v^=gen[__builtin_ctzll(i)];
        ++counts[__builtin_popcountll(v)];
    }
    for(int k=0;k<=60;k++) if(counts[k]) std::cout<<k<<" "<<counts[k]<<"\n";
}
