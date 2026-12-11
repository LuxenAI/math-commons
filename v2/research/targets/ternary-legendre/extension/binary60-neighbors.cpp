// Exhaust both first neighbors cut out by a weight-2 or weight-4 vector.
// At the second step, test every possible self-dual extension with distance >=12.
// Optional --fixed-six tests representatives fixed by a coordinate reflection.
// Compile with c++ -O3 -std=c++17 binary60-neighbors.cpp -o neighbors60.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using U = std::uint64_t;
using Matrix = std::array<U, 30>;
constexpr U mask = (U(1) << 30) - 1;
constexpr U block = mask >> 1;
constexpr U all = (U(1) << 60) - 1;
int wt(U x) { return __builtin_popcountll(x); }
int odd(U x) { return __builtin_parityll(x); }
int bit(U x) { return __builtin_ctzll(x); }
void need(bool ok, const char *reason) {
    if (!ok) throw std::runtime_error(reason);
}
U rot29(U x, int k) { return ((x << k) & block) | (x >> (29-k)); }
U next_subset(U x) {
    U low = x & -x, next = x + low;
    return next | ((next ^ x) / low >> 2);
}
U eval(const Matrix &rows, U x) {
    U word = 0;
    for (; x; x &= x-1) word ^= rows[bit(x)];
    return word;
}
Matrix transpose(const Matrix &r) {
    Matrix t{};
    for (int j = 0; j < 30; ++j)
        for (U x = r[j]; x; x &= x-1) t[bit(x)] |= U(1) << j;
    return t;
}
Matrix border(U even_row) {
    Matrix r;
    r[0] = block << 1;
    for (int j = 0; j < 29; ++j) r[j+1] = 1 | (rot29(even_row,j) << 1);
    return r;
}
Matrix graph(const Matrix &r) {
    Matrix g;
    for (int j = 0; j < 30; ++j) g[j] = (U(1) << j) | (r[j] << 30);
    return g;
}
// O(2 * sum_{j<=bound/2} binom(30,j)) even when no short word exists.
// Orthogonality ensures the other half is an information set with matrix R^T.
std::vector<U> short_words(const Matrix &r, int bound, bool first) {
    std::set<U> short_set;
    auto half = r;
    for (int flip = 0; flip <= 1; ++flip) {
        for (int k = 1; k <= bound/2; ++k)
            for (U s = (U(1)<<k)-1; s <= mask; s = next_subset(s)) {
                U y = eval(half,s);
                if (k+wt(y) <= bound) {
                    U w = flip ? y | (s<<30) : s | (y<<30);
                    if (first) return {w};
                    short_set.insert(w);
                }
            }
        half = transpose(r);
    }
    return {short_set.begin(),short_set.end()};
}
// An arbitrary candidate is put in systematic form by row reduction and a column permutation.
Matrix systematic(Matrix g) {
    U pivots = 0;
    int rank = 0;
    for (int j = 0; j < 60 && rank < 30; ++j) {
        U col = U(1)<<j;
        int k = rank;
        while (k < 30 && !(g[k]&col)) ++k;
        if (k == 30) continue;
        std::swap(g[k],g[rank]);
        for (k=0; k<30; ++k) if (k!=rank && (g[k]&col)) g[k] ^= g[rank];
        pivots |= col;
        ++rank;
    }
    need(rank==30,"candidate generator rank");
    Matrix r{};
    for (int i=0; i<30; ++i) {
        int dst=0;
        for (U rest=all^pivots; rest; rest &= rest-1)
            r[i] |= ((g[i]>>bit(rest))&1) << dst++;
    }
    for (int i=0; i<30; ++i)
        for (int j=0; j<=i; ++j) need(odd(r[i]&r[j])==(i==j),"candidate is self-dual");
    return r;
}
struct Linear {
    std::array<U,30> piv{}, tag{};
    std::pair<U,U> reduce(U x,U t=0) const {
        while (x && piv[bit(x)]) {
            t ^= tag[bit(x)];
            x ^= piv[bit(x)];
        }
        return {x,t};
    }
    bool add(U x,U t) {
        auto [z,u] = reduce(x,t);
        if (!z) return u==0;
        piv[bit(z)]=z;
        tag[bit(z)]=u;
        return true;
    }
    // Solve the parity equations <piv[j],f> = tag[j] for each pivot row.
    U solution(U free_bits, bool homogeneous) const {
        U f = free_bits;
        for (int j=29; j>=0; --j)
            if (piv[j] && (odd(f&piv[j]) ^ (!homogeneous && tag[j])))
                f ^= U(1)<<j;
        return f;
    }
};
struct Census {
    U labels=0, first_codes=0, consistent=0, short_free_planes=0, tested=0, extremal=0;
};
void endpoints(const Matrix &mid, const Linear &constraints, U v, int kind, Census &counts, U plant, const Matrix &base) {
    ++counts.consistent;
    std::vector<U> null;
    for (int j=0; j<30; ++j)
        if (!constraints.piv[j]) null.push_back(constraints.solution(U(1)<<j,true));
    Linear coset;
    for (int i=0; i<60; ++i) {
        U col=0;
        for (int j=0; j<30; ++j) col |= ((mid[j]>>i)&1)<<j;
        coset.add(col,U(1)<<i); // Only a particular syndrome representative is needed.
    }
    unsigned recovered = 0;
    U f=plant ? plant : constraints.solution(0,false);
    if (plant) {
        for (int j=0; j<30; ++j)
            if (constraints.piv[j]) need(U(odd(plant&constraints.piv[j]))==constraints.tag[j],
                                         "planted hyperplane fails a short-word constraint");
    }
    const U planes = plant ? 1 : U(1)<<null.size();
    for (U t=0; t<planes; ++t) {
        if (t) f ^= null[bit(t)];
        need(f && !odd(f),"proper all-ones-containing hyperplane");
        ++counts.short_free_planes;
        auto [s,z]=coset.reduce(f);
        need(!s && !odd(z),"even representative of functional");
        int p=bit(f);
        Matrix g;
        int k=0;
        for (int i=0; i<30; ++i)
            if (i!=p) g[k++]=mid[i]^((f>>i&1) ? mid[p]:0);
        for (int choice=0; choice<2; ++choice) {
            g[29]=z^(choice ? mid[p]:0);
            ++counts.tested;
            if (short_words(systematic(g),10,true).empty()) {
                ++counts.extremal;
                if (plant) {
                    bool same=true;
                    for (U row:g) for (U orig:base) same &= !odd(row&orig);
                    recovered += same;
                    continue;
                }
                std::cout<<"extremal v "<<v<<" first "<<kind<<" second "<<f<<" generator";
                for (U w:g) std::cout<<" "<<w;
                std::cout<<"\n";
            }
        }
    }
    if (plant) need(recovered==1,"planted original generator span");
}
void test(U v, const Matrix &base, const std::vector<U> &small, Census &counts, bool plant=false) {
    U h=0;
    for (int j=0; j<30; ++j) h |= U(odd(v&base[j]))<<j;
    need(h && !odd(h),"proper first hyperplane");
    int p=bit(h);
    for (int kind=0; kind<2; ++kind) {
        ++counts.first_codes;
        // kind 0 is the transvection. Kind 1 replaces the odd-coset generator by v.
        U step = kind ? v^base[p] : v;
        Matrix mid=base;
        for (int j=0; j<30; ++j) if (h>>j&1) mid[j]^=step;
        Linear constraints;
        constraints.add(mask,0);
        bool good=true;
        for (U w:small) {
            U x=w&mask;
            if (kind==0) {
                U image=w^(odd(w&v)?v:0);
                if (image && wt(image)<=10) good=constraints.add(x,1);
            } else if (!odd(w&v)) {
                if (w && wt(w)<=10) good=constraints.add(x,1);
                if (good && wt(w^v)<=10) good=constraints.add(x^(U(1)<<p),1);
            }
            if (!good) break;
        }
        if (good) endpoints(mid,constraints,v,kind,counts,plant ? h:0,base);
        else need(!plant,"lost the planted neighbor");
    }
}
std::vector<U> orbit(U v) {
    std::vector<U> ret;
    for (int flip=0; flip<2; ++flip)
        for (int offset=0; offset<29; ++offset) {
            U image=0;
            for (U u=v; u; u &= u-1) {
                int i=bit(u), side=(i/30)^flip, j=i%30;
                int k=j ? 1+((flip ? 30-j : j-1)+offset)%29 : 0;
                image |= U(1)<<(side*30+k);
            }
            ret.push_back(image);
        }
    return ret;
}
void fixed_six(const Matrix &g,const Matrix &r) {
    auto small=short_words(r,16,false);
    std::map<int,int> hist;
    for (U w:small) ++hist[wt(w)];
    need(hist==std::map<int,int>{{10,58},{12,3451},{14,23548},{16,336081}},"weight-six source shell");
    std::sort(small.begin(),small.end(),[](U a,U b){return wt(a)<wt(b);});
    small.insert(small.begin(),0);
    std::array<U,60> cols{};
    for (int i=0;i<60;++i)
        for (int j=0;j<30;++j) cols[i] |= ((g[j]>>i)&1)<<j;
    auto syndrome=[&](U v){
        U h=0;
        for (;v;v&=v-1) h^=cols[bit(v)];
        return h;
    };
    std::unordered_set<U> earlier{0},new_syndromes;
    for (int k:{2,4}) for (U s=(U(1)<<k)-1; s<=all; s=next_subset(s))
        earlier.insert(syndrome(s));
    need(earlier.size()==1+1770+487635,"unique syndromes through weight four");
    U representatives=0,old=0,repeated=0;
    Census counts;
    for (U sites=7;sites<=mask;sites=next_subset(sites)) {
        U v=0;
        for (U bits=sites;bits;bits&=bits-1){
            int j=bit(bits);
            int k=j ? 1+(30-j)%29 : 0;
            v|=(U(1)<<j)|(U(1)<<(30+k));
        }
        ++representatives;
        if (earlier.count(syndrome(v))) {++old;continue;}
        U canon=mask;
        for (U u:orbit(v)) canon=std::min(canon,syndrome(u));
        if (!new_syndromes.insert(canon).second) {++repeated;continue;}
        test(v,g,small,counts);
    }
    need(representatives==4060 && old==0 && repeated==350 && new_syndromes.size()==3710,
         "reflection triples and distinct new syndrome orbits");
    need(counts.first_codes==7420 && counts.consistent==3092 && counts.short_free_planes==3094 &&
         counts.tested==6188 && counts.extremal==0,"recorded reflection-fixed weight-six census");
    std::cout<<"fixed six reps "<<representatives<<" old "<<old<<" repeated "<<repeated
             <<" new hyperplane orbits "<<new_syndromes.size()<<" first neighbors "<<counts.first_codes
             <<" consistent "<<counts.consistent<<" planes "<<counts.short_free_planes
             <<" extensions "<<counts.tested<<" extremal "<<counts.extremal<<"\n";
}

int main(int argc,char **argv) {
    auto r=border(0x2dd1d3^block), g=graph(r);
    if (argc==2 && std::string(argv[1])=="--fixed-six") {
        fixed_six(g,r);
        return 0;
    }
    need(argc==1,"expected no arguments or --fixed-six");
    auto small=short_words(r,14,false);
    std::map<int,int> hist;
    for (U w:small) ++hist[wt(w)];
    need(hist==std::map<int,int>{{10,58},{12,3451},{14,23548}},"source small-word census");
    small.insert(small.begin(),0);
    const auto known=border(0x3ef6b77);
    need(short_words(known,10,true).empty(),"positive extremal D13 control");
    // Recover D13 as a neighbor of each of the two intermediate codes at v.
    auto planted_small=short_words(known,14,false);
    planted_small.insert(planted_small.begin(),0);
    Census planted;
    test((U(1)<<39)|(U(1)<<14)|2|1,graph(known),planted_small,planted,true);
    need(planted.first_codes==2 && planted.short_free_planes==2 && planted.tested==4 &&
         planted.extremal>=2,"planted D13 recovery");
    std::cout<<"planted D13 alternatives "<<planted.tested<<" extremal "<<planted.extremal<<"\n";
    for (int k:{2,4}) {
        Census counts;
        std::unordered_set<U> seen;
        for (U s=(U(1)<<k)-1; s<=all; s=next_subset(s)) {
            if (seen.count(s)) continue;
            ++counts.labels;
            for (U u:orbit(s)) seen.insert(u);
            test(s,g,small,counts);
        }
        U expected_orbits = k==2 ? 46:8625, expected_vectors = k==2 ? 1770:487635;
        U expected_planes = k==2 ? 62:4500;
        need(counts.labels==expected_orbits && seen.size()==expected_vectors &&
             counts.first_codes==2*expected_orbits && counts.consistent==expected_planes &&
             counts.short_free_planes==expected_planes && counts.tested==2*expected_planes &&
             !counts.extremal,"recorded first-hyperplane census");
        std::cout<<"weight "<<k<<" vectors "<<seen.size()<<" orbits "<<counts.labels
                 <<" first neighbors "<<counts.first_codes<<" consistent "<<counts.consistent
                 <<" hyperplanes "<<counts.short_free_planes<<" extensions "<<counts.tested
                 <<" extremal "<<counts.extremal<<"\n";
    }
}
