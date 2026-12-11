// One binary system for every unsigned set of mixed-edit transition radii.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#if defined(__aarch64__) && defined(__ARM_FEATURE_CRYPTO)
#include <arm_neon.h>
#endif

using Word = std::uint64_t;
using Wide = unsigned __int128;

static void require(bool condition, const char *message) {
    if (!condition) throw std::runtime_error(message);
}

static int first(Word value) { return __builtin_ctzll(value); }
static int weight(Word value) { return __builtin_popcountll(value); }
static Word choose(int n, int k) {
    if (k < 0 || k > n) return 0;
    Word result = 1;
    for (int j = 1; j <= k; ++j) result = result * (n-j+1)/j;
    return result;
}

struct Change {
    Word a = 0, b = 0;
    int area = 0;
};

struct Census {
    const int p, k, m, h, shard, parts;
    const Word full;
    Word supports = 0, feasible = 0, geometries = 0, words = 0;
    Word soluble = 0, assignments = 0, balanced = 0, exact = 0;
    int largest_kernel = 0;
    std::array<Word, 32> left{}, right{};

    Census(int period, int count, int index, int total)
        : p(period), k(count), m(p/2), h((p+1)/3), shard(index), parts(total),
          full((Word(1)<<p)-1) {
        require((p==5 || p==11 || p==17 || p==53 || p==59) && k>=0 && k<=h-1 &&
                parts>0 && shard>=0 && shard<parts, "invalid period, split count or shard");
        for (int j=1; j<m; ++j) {
            left[j] = Word(1)<<(p-j);
            right[j] = Word(1)<<(1+j);
        }
    }

    Word rotate(Word x, int n) const {
        return ((x<<n)&full) | (x>>(p-n));
    }

    Word product(Word a, Word b) const {
#if defined(__aarch64__) && defined(__ARM_FEATURE_CRYPTO)
        const Wide v = (Wide)vmull_p64((poly64_t)a,(poly64_t)b);
        return Word((v ^ (v>>p)) & full);
#else
        Word value=0;
        while (b) {
            int j=first(b);
            b &= b-1;
            value ^= rotate(a,j);
        }
        return value;
#endif
    }

    Word residual(Word a, Word b, Word q) const {
        const Word v = product(b^3,b^3);
        return product(q^rotate(q,1),a) ^ v ^ rotate(v,1) ^ b ^ rotate(b,2) ^
               product(q,6^b);
    }

    Word column(const Change &change, Word q, Word lq) const {
        Word v=product(change.b,change.b);
        return product(lq,change.a) ^ v ^ rotate(v,1) ^ change.b ^
               rotate(change.b,2) ^ product(q,change.b);
    }

    int agreements(Word a, Word b, int lag) const {
        const Word c=full^a^b;
        return weight(a & rotate(a,lag)) + weight(b & rotate(b,lag)) +
               weight(c & rotate(c,lag));
    }

    bool physical(Word exterior_a, Word exterior_b) const {
        const Word a=exterior_a|1, b=exterior_b|2;
        const Word az=exterior_a, bz=exterior_b|1;
        for (int j=1; j<=m; ++j) {
            if (agreements(a,b,j)+agreements(az,bz,j)!=2*h-2) return false;
        }
        auto forward = [&](Word d,Word e,int lag) {
            Word f=full^d^e;
            return weight(e & rotate(d,lag))+weight(f & rotate(e,lag))+weight(d & rotate(f,lag));
        };
        for (int j=1; j<p; ++j) {
            require(forward(a,b,j)+forward(az,bz,p-j)==2*h, "directed target mismatch");
        }
        return true;
    }

    // The first excursion is positive. Its mirror partner accounts for the factor two.
    void solve(Word split) {
        ++supports;
        int center_b = (k%2==0);
        int doubles = (h-1-k-center_b)/2;
        int neutral=0, excursions=0, total_area=0;
        bool active=false;
        std::array<int,32> radii{};
        std::array<Change,32> changes{};
        Word q=3, a=0, b=0;
        for (int j=1; j<m; ++j) {
            Word l=left[j], r=right[j], both=l|r;
            if (split & (Word(1)<<(j-1))) {
                q |= both;
                if (!active) {
                    Change &x=changes[excursions++];
                    x.a=l; x.b=both; x.area=1;
                    b |= l;
                } else {
                    Change &x=changes[excursions-1];
                    x.a |= r; x.b |= both;
                    b |= r;
                }
                active=!active;
            } else if (active) {
                Change &x=changes[excursions-1];
                x.a |= both;
                ++x.area;
            } else {
                radii[neutral++]=j;
                a |= l;
            }
        }
        Word center=Word(1)<<(m+1);
        if (active) changes[excursions-1].a |= center;
        else b |= center;
        if (neutral<doubles) return;
        for (int i=0;i<excursions;++i) total_area+=changes[i].area;
        if (total_area%2) return;
        const int area_target=total_area/2;
        const int still_needed=area_target-(excursions?changes[0].area:0);
        if (still_needed<0) return;
        std::array<unsigned,32> ways{};
        ways[0]=1;
        for (int i=1;i<excursions;++i)
            for (int s=still_needed;s>=changes[i].area;--s) ways[s]+=ways[s-changes[i].area];
        if (!ways[still_needed]) return;
        ++feasible;
        const int symmetry=excursions?2:1;
        const Word directions=symmetry*ways[still_needed];
        geometries+=directions;
        words+=directions*choose(neutral,doubles)*(Word(1)<<(neutral-doubles));
        if (excursions) {a^=changes[0].a;b^=changes[0].b;}

        // Disjoint bit masks recover physical selections after elimination.
        std::array<Change,62> variable{};
        Word area_parity=0, middle_choices=0, swaps=0;
        int dim=0;
        for (int i=1;i<excursions;++i) {
            if (changes[i].area%2) area_parity|=Word(1)<<dim;
            variable[dim++]=changes[i];
        }
        if (doubles==neutral) {
            for (int i=0;i<neutral;++i) {
                int j=radii[i];
                a^=left[j]; b^=left[j]|right[j];
            }
        } else {
            if (doubles) for (int i=0;i<neutral;++i) {
                int j=radii[i];
                middle_choices|=Word(1)<<dim;
                variable[dim++]={left[j],left[j]|right[j],0};
            }
            for (int i=0;i<neutral;++i) {
                int j=radii[i];
                swaps|=Word(1)<<dim;
                variable[dim++]={left[j]|right[j],0,0};
            }
        }
        require(dim<62,"too many variables");
        Word rhs=residual(a,b,q);
        const Word lq=q^rotate(q,1);
        if (still_needed%2) rhs|=Word(1)<<p;
        if (doubles!=neutral && doubles%2) rhs|=Word(1)<<(p+1);
        std::array<Word,64> pivot{},preimage{},kernel{};
        int nullity=0;
        for (int i=0;i<dim;++i) {
            Word v=column(variable[i],q,lq), source=Word(1)<<i;
            if (area_parity & source) v|=Word(1)<<p;
            if (middle_choices & source) v|=Word(1)<<(p+1);
            while (v) {
                int t=first(v);
                if (!pivot[t]) {pivot[t]=v;preimage[t]=source;break;}
                v^=pivot[t]; source^=preimage[t];
            }
            if (!v) kernel[nullity++]=source;
        }
        Word selected=0;
        while (rhs) {
            int t=first(rhs);
            if (!pivot[t]) return;
            rhs^=pivot[t]; selected^=preimage[t];
        }
        ++soluble;
        largest_kernel=std::max(largest_kernel,nullity);
        assignments+=Word(1)<<nullity;
        for (Word n=0;n<(Word(1)<<nullity);++n) {
            if (n) selected^=kernel[first(n)];
            if (doubles!=neutral && weight(selected&middle_choices)!=doubles) continue;
            if (middle_choices && ((selected&middle_choices) & ((selected&swaps)>>neutral))) continue;
            Word ca=a, cb=b, changeset=selected;
            while (changeset) {
                int i=first(changeset);
                ca^=variable[i].a; cb^=variable[i].b;
                changeset&=changeset-1;
            }
            if (weight(ca)!=h-1 || weight(cb)!=h-1) continue;
            require(!(ca&cb) && !(3&(ca|cb)) && residual(ca,cb,q)==0,"invalid recovered masks");
            balanced+=symmetry;
            if (physical(ca,cb)) {
                exact+=symmetry;
                std::cout<<"pair "<<p<<" "<<k<<" "<<ca<<" "<<cb<<" "<<symmetry<<std::endl;
            }
        }
    }

    void run() {
        // Disjoint shards by the literal six smallest radii of the index interval.
        int low=std::min(6,m-1);
        for (int prefix=0;prefix<(1<<low);++prefix) {
            if (prefix%parts!=shard) continue;
            int rest=k-weight(prefix);
            if (rest<0 || rest>m-1-low) continue;
            // Enumerate the higher subset at its actual bit offsets.
            auto choices=[&](auto &&self,int n,int last,Word mask)->void {
                if (!n) {solve(mask); return;}
                for (int j=low+n-1;j<last;++j) self(self,n-1,j,mask|(Word(1)<<j));
            };
            choices(choices,rest,m-1,prefix);
        }
        std::cout<<"result "<<p<<" "<<k<<" "<<shard<<" "<<parts<<" "<<supports<<" "<<feasible
                 <<" "<<geometries<<" "<<words<<" "<<soluble<<" "<<assignments<<" "<<balanced<<" "
                 <<exact<<" "<<largest_kernel<<"\n";
    }
};

int main(int argc,char **argv) {
    try {
        require(argc==3 || argc==5,"use period split-count [shard parts]");
        Census(std::stoi(argv[1]),std::stoi(argv[2]),argc==5?std::stoi(argv[3]):0,
               argc==5?std::stoi(argv[4]):1).run();
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
