// No degree-13 prime can divide the transform of a 17-subset of Z/53.
// Each stored key contains all 13 field coordinates, with no hash truncation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>

using Field = std::array<unsigned char, 13>;
using Key = unsigned __int128;
constexpr int p = 53;
constexpr Field zero{};
constexpr Field one{1};
struct Test { int q; Field polynomial; }; // monic coefficient implicit
constexpr Test tests[] = {
    {13, {12,11,12,10,10,3,7,10,3,9,6,8,12}},
    {47, {46,28,1,45,26,46,6,18,39,25,21,8,0}},
    {89, {88,54,84,74,49,21,25,18,55,48,53,18,86}},
    {97, {96,96,76,95,92,32,19,77,89,91,14,94,86}}
};

void check(bool ok, const char *msg) {
    if (!ok) { std::cerr << msg << '\n'; std::exit(1); }
}

Field add(const Field &x, const Field &y, int q) {
    Field out{};
    for (int i=0; i<13; ++i) {
        int t = x[i]+y[i];
        out[i] = t>=q ? t-q : t;
    }
    return out;
}

Key key(const Field &a, int q, bool negative=false) {
    Key k = 0;
    for (int x : a) k = (k<<7) | (negative && x ? q-x : x);
    return k;
}

using Powers = std::array<Field, p>;
Powers powers(Test test) {
    int q = test.q;
    check(q < 128, "field coordinate too large");
    for (int i=2; i*i<=q; ++i) check(q%i, "nonprime");
    int rem = 1;
    for (int i=1; i<=13; ++i) {
        rem = rem*q%p;
        check((rem==1)==(i==13), "wrong order");
    }
    Powers values{};
    Field x=one, sum=zero;
    for (auto &v : values) {
        v=x;
        sum=add(sum,x,q);
        const int top=x[12];
        for (int i=12; i>=0; --i) {
            int t=(i ? x[i-1] : 0)-top*test.polynomial[i];
            x[i]=(t%q+q)%q;
        }
    }
    check(x==one && sum==zero && values[1]!=one, "bad cyclotomic factor");
    return values;
}

template <typename F>
void visit(const Powers &values, int q, int i, int end, int left, Field sum, F &accept) {
    if (!left) { accept(sum); return; }
    for (; i<=end-left; ++i)
        visit(values,q,i+1,end,left-1,add(sum,values[i],q),accept);
}

int main() {
    int count = 0;
    check((17*36)*(17*36) < 139*52*52, "wrong size bound");
    for (int q=2; q<139; ++q) {
        bool prime=true;
        for (int d=2; d*d<=q; ++d) if (q%d==0) prime=false;
        if (!prime || q%p==1) continue;
        int r=1;
        for (int i=0; i<13; ++i) r=r*q%p;
        if (r==1) {
            check(count<4 && q==tests[count].q, "missing degree-13 prime");
            ++count;
        }
    }
    check(count==4, "wrong number of primes");
    for (Test test : tests) {
        int q = test.q;
        auto values = powers(test);
        std::vector<Key> table;
        table.reserve(1562275);
        auto store = [&](const Field &x) { table.push_back(key(x,q)); };
        visit(values,q,0,26,8,zero,store);
        check(table.size()==1562275, "wrong left count");
        std::sort(table.begin(),table.end());
        Field control{};
        for (int j=0; j<8; ++j) control=add(control,values[j],q);
        check(std::binary_search(table.begin(),table.end(),key(control,q)), "missing control");
        auto cut=std::unique(table.begin(),table.end());
        table.erase(cut,table.end());
        int right=0, hits=0;
        auto lookup = [&](const Field &x) {
            ++right;
            if (std::binary_search(table.begin(),table.end(),key(x,q,true))) ++hits;
        };
        visit(values,q,26,p,9,zero,lookup);
        std::cout << q << " unique left " << table.size() << " right " << right
                  << " matching right subsets " << hits << '\n' << std::flush;
        check(table.size()==1562275 && right==4686825 && !hits, "a count changed or a match survived");
    }
}
