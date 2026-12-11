// Fixed opposed-site orientation construction. Compile with C++17.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;
using Count = std::uint64_t;
const int scale = 4096;
int pop(Mask x) { return __builtin_popcountll(x); }
int low(Mask x) { return __builtin_ctzll(x); }

std::vector<int> cos_grid(int p) {
    switch (p) {
    case 5: return {4096,1266,-3314};
    case 11: return {4096,3446,1702,-583,-2682,-3930};
    case 17: return {4096,3819,3027,1826,378,-1121,-2468,-3482,-4026};
    case 53: return {4096,4067,3981,3840,3644,3397,3103,2765,2388,1978,1539,1080,605,121,-364,-844,-1312,-1762,-2187,-2581,-2939,-3256,-3527,-3748,-3917,-4031,-4089};
    case 59: return {4096,4073,4003,3889,3730,3529,3288,3010,2697,2354,1985,1593,1182,759,327,-109,-544,-972,-1390,-1791,-2173,-2529,-2857,-3153,-3413,-3635,-3815,-3952,-4044,-4090};
    default: throw std::invalid_argument("choose 5, 11, 17, 53 or 59");
    }
}

struct Filling {
    Mask anchor{}, base{};
    std::vector<int> free;
    int chosen{};
};

struct Solver {
    std::array<Mask, 32> outputs{}, choices{};
    std::vector<Mask> kernel;
    std::pair<Mask, Mask> reduce(Mask v, Mask choice) const {
        while (v) {
            int j = low(v);
            if (!outputs[j]) break;
            v ^= outputs[j]; choice ^= choices[j];
        }
        return {v, choice};
    }
    void add(Mask v, Mask bit) {
        auto [u, m] = reduce(v, bit);
        if (!u) { kernel.push_back(m); return; }
        int j = low(u);
        outputs[j] = u; choices[j] = m;
    }
};

struct Search {
    int p, half, h, cap;
    Mask full, halfmask;
    std::vector<int> grid;
    std::array<std::array<std::array<int,30>,256>,4> transform{};
    std::array<Mask,30> lagpair{};
    std::array<int,30> coeff{};
    std::array<Count,14> counts{};
    int record = 1000000;

    Search(int prime, int limit) : p(prime), half(p/2), h((p+1)/3), cap(limit),
        full((Mask(1)<<p)-1), halfmask((Mask(1)<<half)-1), grid(cos_grid(p)) {
        if (cap < 0 || cap > half) throw std::invalid_argument("invalid run cap");
        for (int j=1; j<=half; ++j) {
            lagpair[j] = (Mask(1)<<j)|(Mask(1)<<(p-j));
            coeff[j-1] = 5*scale - 2*cosine(2*j) - 2;
        }
        for (int b=0; b<4; ++b) for (int x=1; x<256; ++x)
            for (int j=1; j<=half; ++j)
                transform[b][x][j-1] = transform[b][x&(x-1)][j-1] + 2*cosine((8*b+low(x)+1)*j);
    }
    int cosine(int t) const { t %= p; return grid[std::min(t,p-t)]; }
    Mask rotate(Mask x, int t) const {
        t = (p+t)%p;
        return ((x<<t)&full)|(x>>(p-t));
    }
    Mask expand(Mask v, int center) const {
        Mask answer = center;
        while (v) { answer |= lagpair[low(v)+1]; v &= v-1; }
        return answer;
    }
    int approx(Mask v, int center, int j) const {
        return center*scale + transform[0][v&255][j]+transform[1][(v>>8)&255][j]
               +transform[2][(v>>16)&255][j]+transform[3][(v>>24)&255][j];
    }
    std::int64_t lower_squared(Mask v,int size,int j) const {
        std::int64_t t = std::max(0,std::abs(approx(v,size%2,j))-(size-size%2));
        return t*t;
    }
    Filling filling(Mask a, Mask c,int sign,int weight) const {
        Filling f; f.anchor=a;
        for (int j=1; j<=half; ++j) {
            if ((a>>j)&1) continue;
            int delta=sign*(int((c>>(j-1))&1)-int((c>>(j+1))&1));
            if (delta) f.base |= Mask(1)<<(delta>0 ? j : p-j);
            else f.free.push_back(j);
        }
        int n = weight - pop(f.base);
        if (n < 0 || ((n&1) && (a&1))) { f.chosen=-1; return f; }
        if (n&1) f.base |= 1;
        f.chosen=n/2;
        if (f.chosen>static_cast<int>(f.free.size())) f.chosen=-1;
        return f;
    }
    int agreements(Mask a,Mask b,int j) const {
        return p-pop((a^rotate(a,j))|(b^rotate(b,j)));
    }
    std::string digits(Mask a,Mask b) const {
        std::string word;
        for (int j=0;j<p;++j) word += (a>>j)&1 ? '0' : (b>>j)&1 ? '1' : '2';
        return word;
    }
    void compositions(Mask a,Mask c,int nx,int ny) {
        Filling x=filling(a,c,1,nx), y=filling(c,a,-1,ny);
        complete(x,y);
    }
    void complete(const Filling& x, const Filling& y) {
        Mask a=x.anchor,c=y.anchor;
        if (x.chosen<0 || y.chosen<0) return;
        ++counts[5]; Solver sys;
        Mask baseline=0; int n=0;
        for (int j=1;j<=half;++j) {
            int d=agreements(a,x.base,j)+agreements(c,y.base,j)-2*(h-1);
            if (d%2) throw std::logic_error("uncancelled winding parity");
            if ((d/2)%2) baseline |= Mask(1)<<(j-1);
        }
        for (const Filling* r : {&x,&y}) {
            Mask split=0;
            for (int j=1;j<=half;++j)
                if (((r->base>>j) ^ (r->base>>(p-j)))&1) split |= lagpair[j];
            Mask shape=r->anchor^split;
            for (int j:r->free) {
                Mask effect = rotate(lagpair[j],j)^rotate(lagpair[j],-j)^rotate(shape,j)^rotate(shape,-j);
                sys.add((effect>>1)&halfmask, Mask(1)<<n++);
            }
        }
        auto [unused,choice]=sys.reduce(baseline,0);
        if (unused) return;
        ++counts[6]; Mask xbits=(Mask(1)<<x.free.size())-1;
        const Mask end=Mask(1)<<sys.kernel.size();
        for (Mask k=0;k<end;++k) {
            if(k) choice ^= sys.kernel[low(k)];
            ++counts[7];
            if (pop(choice&xbits)!=x.chosen || pop(choice&~xbits)!=y.chosen) continue;
            ++counts[8]; Mask b=x.base,d=y.base; int i=0;
            for (int j:x.free) { if ((choice>>i)&1) b |= lagpair[j]; ++i; }
            for (int j:y.free) { if ((choice>>i)&1) d |= lagpair[j]; ++i; }
            int squared=0;
            for (int j=1;j<=half;++j) {
                int diff=agreements(a,b,j)+agreements(c,d,j)-2*(h-1);
                if (diff%4) throw std::logic_error("wrong affine parity");
                squared += (diff/2)*(diff/2);
            }
            if (squared<record) {
                record=squared;
                std::cout << "candidate p=" << p << " E=" << 18*squared << " "
                          << digits(a,b) << " " << digits(c,d) << '\n';
            }
            if (!squared) {
                const std::string xword=digits(a,b), yword=digits(c,d);
                for(int j=1;j<p;++j){
                    std::array<int,3> tally{};
                    for(int i=0;i<p;++i)for(const std::string* word:{&xword,&yword})
                        ++tally[(3+(*word)[(i+j)%p]-(*word)[i])%3];
                    if(tally!=std::array<int,3>{2*h-2,2*h,2*h})throw std::logic_error("physical target");
                }
                ++counts[9];
            }
        }
    }
    void inner(Mask c, Mask cu, int cs, int as, Mask allowed) {
        int required=as/2; if (pop(allowed)<required) return;
        if ((as%2) && (c&lagpair[1])) return;
        std::array<std::int64_t,30> slack{};
        for (int j=0;j<half;++j) {
            slack[j]=8LL*(p+1)*scale*scale*scale/(3*coeff[j])-lower_squared(cu,cs,j);
            if (slack[j]<0) return;
        }
        std::array<int,30> idx{}; int m=0;
        for (Mask v=allowed;v;v&=v-1) idx[m++]=low(v);
        auto traverse=[&](auto&& self, int start,int left,Mask au)->void {
            if(left) {
                for(int j=start;j<=m-left;++j) self(self,j+1,left-1,au|(Mask(1)<<idx[j]));
                return;
            }
            ++counts[3];
            for (int j=0;j<half;++j) if(lower_squared(au,as,j)>slack[j]) return;
            ++counts[4];
            Mask a=expand(au,as%2);
            for (int nx=h-1;nx<=h;++nx) if (!(nx==h-1 && as==h-1))
                for(int ny=h-1;ny<=h;++ny) if (!(ny==h-1 && cs==h-1)) compositions(a,c,nx,ny);
        };
        traverse(traverse,0,required,0);
    }
    void run() {
        for(int cs=h-1;cs<=h;++cs){
            auto visit=[&](auto&& self,int first,int left,Mask v)->void {
                if(left){
                    for(int j=first;j<=half-left;++j) self(self,j+1,left-1,v|(Mask(1)<<j));
                    return;
                }
                ++counts[0];
                Mask c=expand(v,cs%2);
                if (pop(c&~rotate(c,2))>cap) return;
                ++counts[1];
                for (int j=0;j<half;++j)
                    if (3*std::int64_t(coeff[j])*lower_squared(v,cs,j)>8LL*(p+1)*scale*scale*scale) return;
                ++counts[2];
                Mask allowed=halfmask&~((rotate(c,1)|rotate(c,-1))>>1);
                for(int as=h-1;as<=h;++as) if (!(as==h-1 && cs==h-1)) inner(c,v,cs,as,allowed);
            };
            visit(visit,0,cs/2,0);
        }
        std::cout << "total p=" << p << " cap=" << cap;
        for(int i=0;i<10;++i) std::cout << ' ' << counts[i];
        std::cout << '\n';
    }
};

#ifndef WINDING_LIBRARY
int main(int argc,char**argv) {
    if(argc!=3) throw std::invalid_argument("usage: winding-construction PRIME MAX_SPLITS_IN_FIRST_ROW");
    Search(std::stoi(argv[1]),std::stoi(argv[2])).run();
}
#endif
