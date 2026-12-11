// Four prescribed changes. Pack all characteristic-two lag equations into two bits per lag.
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using U=std::uint64_t;
using Word=std::array<U,3>;
U bit(int i) { return U(1)<<i; }
int wt(U x) { return __builtin_popcountll(x); }
int digit(int e) { return (e%3+3)%3; }
int field(int e) { return digit(e)+1; } // phases 1, w, w+1
int number(const char* s) {
    std::string str(s); int answer;
    auto r=std::from_chars(str.data(),str.data()+str.size(),answer);
    if(r.ec!=std::errc() || r.ptr!=str.data()+str.size()) throw std::invalid_argument("invalid integer");
    return answer;
}

struct Key {
    U shared0,shared1,syndrome,counts;
    bool operator==(const Key& b) const {
        return shared0==b.shared0 && shared1==b.shared1 && syndrome==b.syndrome && counts==b.counts;
    }
    U hash() const {
        U x=shared0*0x94d049bb133111ebULL ^ shared1*0xbf58476d1ce4e5b9ULL;
        x^=syndrome*0xd6e8feb86659fd93ULL ^ counts*0x9e3779b97f4a7c15ULL;
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        return x^(x>>27);
    }
};
struct Entry { Key key;U zero,one; };
struct Basis {
    std::array<U,60> pivot{},coordinates{};
    unsigned rank=0;
    void add(U v) {
        U coeff=0;
        while(v) {
            int j=__builtin_ctzll(v);
            if(!pivot[j]) {pivot[j]=v;coordinates[j]=coeff^bit(rank++);return;}
            v^=pivot[j];coeff^=coordinates[j];
        }
    }
    U encode(U v) const {
        U coeff=0;
        while(v) {
            int j=__builtin_ctzll(v);
            if(!pivot[j]) throw std::logic_error("incomplete linear basis");
            v^=pivot[j];coeff^=coordinates[j];
        }
        return coeff;
    }
};
struct Arc {
    std::vector<std::array<int,2>> layers;
    std::vector<U> check,free_span;
    U linear_target=0;
    std::array<std::array<U,3>,60> encoded{};
    U mask=0;
    U sites=0;
    std::array<U,3> edges{};
    U leaves=0;
};
struct Solver {
    int p,h,half,seam;
    bool rank_mode;
    std::string pattern,phases;
    U ring,overlap=0,target=0,joined=0,hits=0;
    std::array<int,4> sites{},exps{};
    std::array<int,60> xfixed{},yfixed{};
    std::array<std::array<U,3>,60> contrib{};
    std::array<U,30> variables{};
    std::vector<int> deficits;
    std::array<Arc,2> arcs;
    std::vector<Entry> entries;
    std::vector<unsigned> buckets,links;

    int mod(int i) const { return (i%p+p)%p; }
    U rotate(U x,int k) const { return ((x<<k)&ring)|(x>>(p-k)); }
    Solver(int length,std::string where,std::string changes,int cut,bool ranked)
        : p(length),h((p+1)/3),half((p-1)/2),seam(cut),rank_mode(ranked),pattern(where),phases(changes) {
        if((p!=5 && p!=11 && p!=17 && p!=53 && p!=59) ||
           (pattern.empty() || pattern[0]!='0') || phases.size()!=4 ||
           seam<0 || seam>=half) throw std::invalid_argument("invalid length, pattern, phases, or seam");
        ring=bit(p)-1;
        xfixed.fill(-1);yfixed.fill(-1);
        std::array<int,3> xcount{},ycount{};
        for(int k=0;k<4;k++) {
            int i=0;
            if(pattern.find('.')==std::string::npos) {
                if(pattern.size()!=4 || pattern[k]<'0' || pattern[k]>'9') throw std::invalid_argument("invalid compact positions");
                i=pattern[k]-'0';
            } else {
                std::size_t start=0;
                for(int n=0;n<k;n++) {
                    auto stop=pattern.find('.',start);
                    if(stop==std::string::npos) throw std::invalid_argument("missing position");
                    start=stop+1;
                }
                auto stop=pattern.find('.',start);
                if((k==3)!=(stop==std::string::npos)) throw std::invalid_argument("wrong number of positions");
                i=number(pattern.substr(start,stop-start).c_str());
            }
            sites[k]=i;
            int e=exps[k]=phases[k]-'0';
            if(i<0 || i>=p || (k && i<=sites[k-1]))
                throw std::invalid_argument("positions must increase and lie below the period");
            if(e<0 || e>5) throw std::invalid_argument("phases must be digits 0 through 5");
            xfixed[i]=(e+e%2)%3;yfixed[i]=(e+1-e%2)%3;
            ++xcount[xfixed[i]];++ycount[yfixed[i]];
        }
        for(int u=0;u<3;u++) {
            std::array<int,3> yc{};bool valid=true;
            for(int d=0;d<3;d++) {
                int n=h-int(u==d)-xcount[d];if(n<0) valid=false;
                yc[d]=n+ycount[d];
            }
            std::sort(yc.begin(),yc.end());
            if(valid && yc==std::array<int,3>{h-1,h,h}) deficits.push_back(u);
        }
        for(int l=1;l<=half;l++) {
            int at=2*(l-1);
            for(int k=0;k<4;k++) {
                int i=sites[k],e=exps[k]+2;
                for(int d=0;d<3;d++) {
                    contrib[mod(i+l)][d]^=U(field(d-e))<<at;
                    contrib[mod(i-l)][d]^=U(field(e-d))<<at;
                }
                for(int j=0;j<4;j++) if(mod(i-sites[j])==l) target^=U(field(exps[k]-exps[j]))<<at;
            }
            for(int i=0;i<p;i++)
                if((contrib[i][0]|contrib[i][1]|contrib[i][2])&(U(3)<<at)) variables[l]|=bit(i);
        }
        int width=sites[3],center=mod(width*(p+1)/2);
        for(int side=0;side<2;side++) {
            Arc& arm=arcs[side];
            int start=side ? half : 0;
            int stop=side ? seam : seam+1;
            U previous=0;
            for(int k=start;;k+=side ? -1 : 1) {
                int r=width%2 ? half-k : k;
                int i=mod(center-r),j=mod(center+r);
                arm.layers.push_back({i,j});arm.mask|=bit(i)|bit(j);
                U done=0;
                for(int l=1;l<=half;l++) if(!(variables[l]&~arm.mask)) done|=U(3)<<(2*(l-1));
                arm.check.push_back(done^previous);previous=done;
                if(k==stop) break;
            }
        }
        overlap=arcs[0].mask&arcs[1].mask;
        if((arcs[0].mask|arcs[1].mask)!=ring) throw std::logic_error("uncovered positions");
        arcs[0].sites=arcs[0].mask;arcs[1].sites=ring^arcs[0].mask;
        for(int l=1;l<=2;l++) {
            arcs[0].edges[l]=arcs[0].mask&rotate(arcs[0].mask,p-l);
            arcs[1].edges[l]=ring^arcs[0].edges[l];
            if(arcs[1].edges[l]&~(arcs[1].mask&rotate(arcs[1].mask,p-l)))
                throw std::logic_error("uncovered lag edges");
        }
    }

    void prepare_linear() {
        U needed=target;
        for(int i:sites) needed^=contrib[i][xfixed[i]];
        for(auto& arm:arcs) {
            Basis basis;
            auto insert=[&](int i) {
                if(xfixed[i]<0) {basis.add(contrib[i][0]);basis.add(contrib[i][1]);}
            };
            for(int i=0;i<p;i++) if(!(arm.mask&bit(i))) insert(i);
            arm.free_span.resize(arm.layers.size());
            for(int d=int(arm.layers.size())-1;d>=0;d--) {
                arm.free_span[d]=bit(basis.rank)-1;
                auto [i,j]=arm.layers[d];insert(i);if(i!=j) insert(j);
            }
            for(int j=0;j<2*half;j++) basis.add(bit(j));
            arm.linear_target=basis.encode(needed);
            for(int i=0;i<p;i++) if(xfixed[i]<0)
                for(int d=0;d<3;d++) arm.encoded[i][d]=basis.encode(contrib[i][d]);
        }
    }

    Word mate(Word x,U mask) const {
        for(int i:sites) if(mask&bit(i)) {x[xfixed[i]]^=bit(i);x[yfixed[i]]^=bit(i);}
        return x;
    }
    std::array<int,2> counts(const Word& x,const Word& y,int lag,U starts) const {
        std::array<int,2> c{};
        for(const Word* w:{&x,&y}) for(int d=0;d<3;d++) {
            U src=rotate((*w)[d]&starts,lag);
            c[0]+=wt(src&(*w)[d]);c[1]+=wt(src&(*w)[(d+1)%3]);
        }
        return c;
    }
    bool verify(const Word& x) const {
        Word y=mate(x,ring);
        for(int l=1;l<p;l++) if(counts(x,y,l,ring)!=std::array<int,2>{2*h-2,2*h}) return false;
        return true;
    }
    static U pack(const std::array<int,6>& values) {
        U bits=0;for(int c:values) {if(c<0 || c>127) return ~U(0);bits=(bits<<7)|c;}
        return bits;
    }
    void leaf(int side,const Word& x,U syndrome,U shared) {
        Arc& arm=arcs[side];++arm.leaves;
        Key key{x[0]&overlap,x[1]&overlap,side ? target^syndrome^shared : syndrome,0};
        Word y=mate(x,arm.mask);
        std::array<int,6> v{wt(x[0]&arm.sites),wt(x[1]&arm.sites)};
        for(int l=1;l<=2;l++) {auto c=counts(x,y,l,arm.edges[l]);v[2*l]=c[0];v[2*l+1]=c[1];}
        if(!side) {
            if(entries.size()>=6000000) throw std::length_error("left cap exceeded; decrease seam");
            key.counts=pack(v);entries.push_back({key,x[0],x[1]});return;
        }
        for(int u:deficits) {
            std::array<int,6> need{h-(u==0),h-(u==1),2*h-2,2*h,2*h-2,2*h};
            for(int k=0;k<6;k++) need[k]-=v[k];
            key.counts=pack(need);if(key.counts==~U(0)) continue;
            for(unsigned ref=buckets[key.hash()&(buckets.size()-1)];ref;ref=links[ref-1]) {
                const auto& item=entries[ref-1];
                if(!(item.key==key)) continue;
                ++joined;
                Word full{x[0]|item.zero,x[1]|item.one,0};full[2]=ring^full[0]^full[1];
                if(verify(full)) {
                    ++hits;std::cout<<"pair "<<p<<' '<<pattern<<' '<<phases<<' '<<full[0]<<' '<<full[1]<<'\n';
                }
            }
        }
    }
    void extend(int side,std::size_t depth,Word& x,U syndrome,U shared,U linear) {
        const auto& arm=arcs[side];
        if(depth==arm.layers.size()) {leaf(side,x,syndrome,shared);return;}
        auto [i,j]=arm.layers[depth];
        bool share_i=overlap&bit(i),share_j=overlap&bit(j);
        for(int a=0;a<3;a++) if(xfixed[i]<0 || xfixed[i]==a) {
            x[a]|=bit(i);
            for(int b=0;b<3;b++) {
                if((i==j && a!=b) || (xfixed[j]>=0 && xfixed[j]!=b)) continue;
                U u=contrib[i][a],v=i==j ? 0 : contrib[j][b],sum=syndrome^u^v;
                U next=linear;
                if(rank_mode) {
                    next^=arm.encoded[i][a]^(i==j ? 0 : arm.encoded[j][b]);
                    if((next^arm.linear_target)&~arm.free_span[depth]) continue;
                } else if((sum^target)&arm.check[depth]) continue;
                x[b]|=bit(j);
                extend(side,depth+1,x,sum,shared^(share_i ? u : 0)^(share_j ? v : 0),next);
                if(i!=j) x[b]^=bit(j);
            }
            x[a]^=bit(i);
        }
    }
    void run() {
        if(!deficits.empty()) {
            if(rank_mode) prepare_linear();
            Word x{};
            extend(0,0,x,0,0,0);
            std::size_t capacity=1;while(capacity<2*entries.size()) capacity*=2;
            buckets.assign(capacity,0);links.resize(entries.size());
            for(unsigned i=0;i<entries.size();i++) {
                unsigned& head=buckets[entries[i].key.hash()&(capacity-1)];
                links[i]=head;head=i+1;
            }
            extend(1,0,x,0,0,0);
        }
        std::cout<<"complete "<<p<<' '<<pattern<<' '<<phases<<' '<<seam<<' '
                 <<arcs[0].leaves<<' '<<arcs[1].leaves<<' '<<joined<<' '<<hits<<'\n';
    }
};

// Quadratic norm obstruction for all geometries. Inert primes are -1 modulo 3p.
struct Pair { U a,b; };
bool equal(Pair x,Pair y) { return x.a==y.a && x.b==y.b; }
U residue(__int128_t a,U m) {
    auto r=a%m; return r<0 ? U(r+m) : U(r);
}
Pair multiply(Pair x,Pair y,U m) {
    return {residue(__int128_t(x.a)*y.a-__int128_t(x.b)*y.b,m),
            residue(__int128_t(x.a)*y.b+__int128_t(x.b)*y.a-__int128_t(x.b)*y.b,m)};
}
Pair power(Pair x,U n,U m) {
    Pair y{1,0};
    for(;n;n>>=1) { if(n&1) y=multiply(y,x,m); x=multiply(x,x,m); }
    return y;
}
bool prime(unsigned q) {
    if(q<2) return false;
    for(unsigned d=2;d<=q/d;d++) if(q%d==0) return false;
    return true;
}
struct InertRoot {
    std::array<std::array<U,6>,60> traces{};
    InertRoot(int p,U q) {
        U m=q*q;Pair z{};
        for(U t=1;t<q;t++) {
            Pair trial=power({1,t},(m-1)/p,q);
            if(!equal(trial,{1,0}) && !equal(trial,{0,0})) {z=power(trial,m,m);break;}
        }
        if(equal({z.a%q,z.b%q},{1,0}) || !equal(power(z,p,m),{1,0}) ||
           !equal(multiply(z,{residue(__int128_t(z.a)-z.b,m),residue(-__int128_t(z.b),m)},m),{1,0}))
            throw std::logic_error("invalid lifted root");
        Pair row{1,0};
        for(int j=0;j<p;j++) {
            Pair h=row;
            for(int e=0;e<6;e++) {
                traces[j][e]=residue(__int128_t(2)*h.a-h.b,m);
                h=multiply(h,{0,m-1},m);
            }
            row=multiply(row,z,m);
        }
    }
};
struct Template {
    std::array<int,4> sites;
    std::string key;
    std::array<int,6> step{},phase{};
    bool excluded=false;
};
int inert_sieve(int p,int cap) {
    if((p!=5 && p!=11 && p!=53 && p!=59) || cap<2 || cap>10000000)
        throw std::invalid_argument("invalid sieve parameters");
    std::vector<Template> rows;
    for(;;) {
        Template r{};
        if(!(std::cin>>r.sites[0])) { if(std::cin.eof()) break; throw std::invalid_argument("malformed row"); }
        if(!(std::cin>>r.sites[1]>>r.sites[2]>>r.sites[3]>>r.key) || r.key.size()!=4)
            throw std::invalid_argument("incomplete template");
        int k=0;
        for(int i=0;i<4;i++) {
            if(r.sites[i]<0 || r.sites[i]>=p || r.key[i]<'0' || r.key[i]>'5' ||
               (i && r.sites[i]<=r.sites[i-1])) throw std::invalid_argument("invalid template");
            for(int j=0;j<i;j++) {
                r.step[k]=r.sites[i]-r.sites[j];r.phase[k]=(r.key[i]-r.key[j]+6)%6;k++;
            }
        }
        rows.push_back(r);
    }
    int nprimes=0,excluded=0;
    for(unsigned q=3*p-1;q<=unsigned(cap);q+=3*p) {
        if(!prime(q)) continue;
        nprimes++;
        InertRoot root(p,q);
        std::array<std::array<std::array<unsigned,60>,6>,60> small{};
        for(int s=1;s<p;s++) for(int e=0;e<6;e++) for(int j=1;j<p;j++)
            small[s][e][j]=root.traces[(s*j)%p][e]%q;
        int constant=4*(p+1)/3-4;
        for(auto& r:rows) if(!r.excluded) {
            std::array<const unsigned*,6> v{};
            for(int k=0;k<6;k++) v[k]=small[r.step[k]][r.phase[k]].data();
            for(int j=1;j<p;j++) {
                unsigned sum=v[0][j]+v[1][j]+v[2][j]+v[3][j]+v[4][j]+v[5][j];
                if(sum%q!=unsigned(constant)%q) continue;
                U m=U(q)*q;
                __int128_t h=constant;
                for(int k=0;k<6;k++) h-=root.traces[r.step[k]*j%p][r.phase[k]];
                U rem=residue(h,m);
                if(rem && rem%q==0) {
                    std::cout<<"witness";for(int s:r.sites) std::cout<<' '<<s;
                    std::cout<<' '<<r.key<<' '<<q<<' '<<j<<' '<<rem<<'\n';
                    r.excluded=true;excluded++;break;
                }
            }
        }
    }
    std::cout<<"sieve "<<p<<' '<<cap<<' '<<rows.size()<<' '<<nprimes<<' '<<excluded<<'\n';
    return 0;
}

#ifndef FOUR_PROGRESSIONS_LIBRARY
int main(int argc,char** argv) {
    try {
        if(argc==4 && std::string(argv[1])=="--sieve") return inert_sieve(number(argv[2]),number(argv[3]));
        if(argc!=5 && !(argc==6 && std::string(argv[5])=="--rank")) throw std::invalid_argument("usage: four-progressions P PATTERN PHASES SEAM [--rank]");
        Solver(number(argv[1]),argv[2],argv[3],number(argv[4]),argc==6).run();
    } catch(const std::exception& err) {std::cerr<<err.what()<<'\n';return 2;}
}
#endif
