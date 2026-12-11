// Exhaust one small positive slope, using only literal directed counts to score both lifts.
// c++ -O3 -std=c++17 ternary-lift-control.cpp -o /tmp/ternary-lift-control
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

using U = std::uint32_t;
constexpr int p = 17;
constexpr U all = (1u << p) - 1;
int weight(U x) { return __builtin_popcount(x); }
U rot(U x, int s) { return ((x << s) & all) | (x >> (p-s)); }

struct Word { U plus, minus; };
Word add(Word x, Word y) {
    U empty_x = ~(x.plus | x.minus), empty_y = ~(y.plus | y.minus);
    return {(x.plus & empty_y) | (y.plus & empty_x) | (x.minus & y.minus),
            (x.minus & empty_y) | (y.minus & empty_x) | (x.plus & y.plus)};
}
Word multiply(Word x) {
    static const std::string filter = "02212111221112122";
    Word y{0,0};
    for (int j=0; j<p; ++j) {
        if (filter[j]=='0') continue;
        Word r{rot(x.plus,j), rot(x.minus,j)};
        y=add(y,filter[j]=='1' ? r : Word{r.minus,r.plus});
    }
    return y;
}
std::array<int,3> differences(Word x, int s) {
    U z=all ^ (x.plus|x.minus), a=rot(x.plus,s), b=rot(x.minus,s), c=rot(z,s);
    int eq=weight(z&c)+weight(x.plus&a)+weight(x.minus&b);
    int next=weight(x.plus&c)+weight(x.minus&a)+weight(z&b);
    return {eq, next, p-eq-next};
}
int main() {
    std::array<int,6> totals{};
    for (U zeros=0; zeros<=all; ++zeros) {
        if (weight(zeros)!=5) continue;
        int centroid=0;
        for (U w=zeros; w; w&=w-1) centroid+=__builtin_ctz(w);
        if (centroid%p) continue;
        U support=all^zeros;
        for (U plus=support; plus; plus=(plus-1)&support) {
            if (weight(plus)!=6) continue;
            ++totals[0];
            Word x{plus,support^plus}, y=multiply(x);
            if (weight(y.plus)!=6 || weight(y.minus)!=6) continue;
            ++totals[1];
            bool skew=true, real=true, exact=true;
            for (int j=1; j<=p/2; ++j) {
                auto a=differences(x,j), b=differences(y,j);
                int agreements=a[0]+b[0], direction=a[1]+b[1]-a[2]-b[2];
                if ((agreements-10)%3) throw std::logic_error("initial norm");
                skew &= direction%9==0;
                real &= (agreements-10)%9==0;
                exact &= agreements==10 && direction==0;
            }
            totals[2]+=skew; totals[3]+=real; totals[4]+=skew&&real; totals[5]+=exact;
        }
    }
    if (totals!=std::array<int,6>{336336,134368,128,784,16,16})
        throw std::logic_error("known slope control");
    std::cout<<"centered balanced first rows, primary pairs, skew, real, both, exact";
    for (auto n:totals) std::cout<<" "<<n;
    std::cout<<"\n";
}
