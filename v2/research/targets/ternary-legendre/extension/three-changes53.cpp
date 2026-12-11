// One shared symbol and exactly three changes. Enumerate a specified interval of binary masks.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

using Mask = std::uint64_t;
using Count = std::uint64_t;
constexpr Mask rhs_bit = Mask(1) << 63;
int weight(Mask x) { return __builtin_popcountll(x); }
Mask bit(int i) { return Mask(1) << i; }

struct Search {
    int p, h, half;
    Mask ring, support, positive, negative;
    Count considered = 0, supports = 0, consistent = 0, assignments = 0, hits = 0;
    std::array<Mask,30> changes{};

    Search(int length, int t, int a, int b) : p(length), h((p+1)/3), half((p-1)/2) {
        if ((p!=5 && p!=11 && p!=53 && p!=59) || t<2 || t>=p ||
            (a!=0 && a!=3) || (b!=0 && b!=3) || (a==0 && b==0))
            throw std::invalid_argument("expected p=5,11,53,59 and a balanced triple t,a,b with a,b in {0,3}");
        ring = bit(p)-1;
        support = 1 | bit(1) | bit(t);
        positive = 1 | (a==0 ? bit(1) : 0) | (b==0 ? bit(t) : 0);
        negative = support ^ positive;
        for(int j=1;j<=half;j++) changes[j-1] = rotate(support,j) ^ rotate(support,p-j);
    }

    Mask rotate(Mask m, int j) const { return ((m<<j)&ring) | (m>>(p-j)); }

    bool add_equation(std::array<Mask,60>& rows, Mask free_mask, int rhs) const {
        Mask row = free_mask | (rhs&1 ? rhs_bit : 0);
        while (row & ring) {
            int col = __builtin_ctzll(row & ring);
            if (!rows[col]) { rows[col] = row; return true; }
            row ^= rows[col];
        }
        return row == 0;
    }

    bool legendre(Mask e, Mask x1, Mask y1) const {
        // E is the 0-mask of both words. Check differences 0 and 1; the third count is the remainder.
        Mask x2 = ring ^ e ^ x1, y2 = ring ^ e ^ y1;
        for (int j=1;j<p;j++) {
            Mask er=rotate(e,j), xr=rotate(x1,j), yr=rotate(y1,j);
            Mask xs=rotate(x2,j), ys=rotate(y2,j);
            if (2*weight(e&er)+weight(x1&xr)+weight(x2&xs)+weight(y1&yr)+weight(y2&ys)!=2*h-2) return false;
            if (weight(x1&er)+weight(x2&xr)+weight(e&xs)+weight(y1&er)+weight(y2&yr)+weight(e&ys)!=2*h) return false;
        }
        return true;
    }

    Mask complete(const std::array<Mask,60>& rows, Mask x) const {
        for(int j=p-1;j>=0;j--) if(rows[j]) {
            int rhs = (rows[j]&rhs_bit) != 0;
            if ((weight(rows[j]&x)&1) != rhs) x |= bit(j);
        }
        return x;
    }

    void try_support(Mask e) {
        ++supports;
        Mask c = ring ^ support ^ e;
        std::array<Mask,60> rows{};
        if (!add_equation(rows,c,(p-h-3)/2)) return;
        for(int j=1;j<=half;j++) {
            Mask ep=rotate(e,j), em=rotate(e,p-j);
            int cross=weight(em&support)-weight(ep&support);
            if (cross%2 || !add_equation(rows,c&(ep^em),cross/2)) return;
            Mask cp=rotate(c,j), cm=rotate(c,p-j);
            int dd=weight(support&rotate(support,j))
                  -2*(weight(positive&rotate(negative,j))+weight(negative&rotate(positive,j)));
            int residual=3*weight(e&ep)+weight(c&cp)+dd-(h-1);
            if (residual%2 || !add_equation(rows,c&(cp^cm),residual/2)) return;
        }
        ++consistent;
        Mask free=c;
        for(int j=0;j<p;j++) if(rows[j]) free ^= bit(j);
        // Every solution of the modular equations appears once.
        for(Mask f=free;;f=(f-1)&free) {
            ++assignments;
            Mask minus=complete(rows,f);
            if (weight(minus)==(p-h-3)/2) {
                Mask x1=(c^minus)|positive, y1=(c^minus)|negative;
                if (legendre(e,x1,y1)) {
                    ++hits;
                    std::cout<<"pair "<<p<<' '<<e<<' '<<x1<<' '<<y1<<'\n';
                }
            }
            if (!f) break;
        }
    }

    void run(Count start, Count stop) {
        if(start>=stop || stop>bit(half)) throw std::invalid_argument("invalid Gray interval");
        Mask gray=start^(start>>1), e=0;
        while(gray) { e ^= changes[__builtin_ctzll(gray)]; gray &= gray-1; }
        for(Count i=start;i<stop;i++) {
            if (!(e&support) && weight(e)==h) try_support(e);
            ++considered;
            if(i+1<stop) e ^= changes[__builtin_ctzll(i+1)];
        }
        std::cout<<"scope "<<(start==0 && stop==bit(half) ? "complete_template" : "partial_template")
                 <<" p "<<p<<" positive "<<positive<<" negative "<<negative
                 <<" begin "<<start<<" end "<<stop<<" masks "<<considered<<" supports "<<supports
                 <<" consistent "<<consistent<<" assignments "<<assignments<<" hits "<<hits<<'\n';
    }
};

int main(int argc,char** argv) {
    try {
        if(argc!=7) throw std::invalid_argument("usage: three-changes P T A B START STOP");
        Search search(std::stoi(argv[1]),std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4]));
        search.run(std::stoull(argv[5]),std::stoull(argv[6]));
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n';return 2; }
}
