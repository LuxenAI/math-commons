// Centered deficient supports after the second- and fourth-moment restrictions.
// Compile as C++17 and run without arguments. The largest table is 32 MiB.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

using Count = std::uint64_t;

std::vector<Count> centered_histogram(int p) {
    const int k = (p+1)/3-1, stride = p*p*p;
    std::vector<Count> table((k+1)*stride);
    table[0] = 1;
    for (int j=0; j<p; ++j) {
        const int square = j*j%p, fourth = square*square%p;
        for (int size=std::min(k,j+1); size>0; --size) {
            auto dst = table.data()+size*stride;
            auto src = dst-stride;
            for (int sum=0; sum<p; ++sum) {
                for (int a=0; a<p; ++a) {
                    auto from = src+(sum*p+a)*p;
                    auto to = dst+(((sum+j)%p)*p+(a+square)%p)*p;
                    for (int b=0; b<p-fourth; ++b) to[b+fourth] += from[b];
                    for (int b=p-fourth; b<p; ++b) to[b+fourth-p] += from[b];
                }
            }
        }
    }
    auto start=table.begin()+k*stride;
    return {start,start+p*p};
}

void check(int p, std::array<Count,4> expected) {
    auto hist = centered_histogram(p);
    if (p==11) {
        std::vector<Count> direct(p*p);
        for (int i=0; i<p; ++i) for (int j=i+1; j<p; ++j) for (int k=j+1; k<p; ++k) {
            if ((i+j+k)%p) continue;
            const int a=(i*i+j*j+k*k)%p, b=(i*i*i*i+j*j*j*j+k*k*k*k)%p;
            ++direct[a*p+b];
        }
        if (hist!=direct) throw std::logic_error("literal triples");
    }
    std::vector<bool> square(p);
    for (int j=0; j<p; ++j) square[j*j%p]=true;
    Count total=0, peak=0, lo=std::numeric_limits<Count>::max(), hi=0;
    int w=2*((p+1)/3);
    for (int a=0; a<p; ++a) {
        Count row=0;
        for (int b=0; b<p; ++b) row+=hist[a*p+b];
        total+=row;
        peak=std::max(peak,row);
        for (int c=0; c<p; ++c) {
            Count surviving=0;
            for (int b=0; b<p; ++b) if (square[(c+w*b)%p]) surviving+=hist[a*p+b];
            lo=std::min(lo,surviving);
            hi=std::max(hi,surviving);
        }
    }
    if (std::array<Count,4>{total,peak,lo,hi}!=expected) throw std::logic_error("moment census");
    std::cout << p << " centered " << total << " second maximum " << peak
              << " second and fourth extrema " << lo << " " << hi << "\n";
}

int main() {
    check(11,{15,2,0,2});
    check(53,{609599676595,11501881027,5859357712,5859470565});
    check(59,{23682737320935,401402328023,204102531454,204102992950});
}
