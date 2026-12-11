// Exact search for complementary ternary words with a prescribed three-site difference.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;
using Digits = std::array<Mask,3>;
using Counts = std::array<int,6>;
using Labeled = std::array<int,60>;

int weight(Mask x) { return __builtin_popcountll(x); }
Mask bit(int j) { return Mask(1)<<j; }

struct Constraint {
    std::vector<int> sites;
    int rhs=0;
    std::array<std::array<int,3>,60> value{};
    bool accepts(const Labeled& digits) const {
        int residual=rhs;
        for(int i:sites) residual ^= value[i][digits[i]];
        return !residual;
    }
};

struct Key {
    Mask zero,one,parity,counts;
    bool operator<(const Key& b) const {
        if(zero!=b.zero) return zero<b.zero;
        if(one!=b.one) return one<b.one;
        if(parity!=b.parity) return parity<b.parity;
        return counts<b.counts;
    }
};
struct Entry { Key key; Mask zero,one; };
Mask fingerprint(Key key) {
    Mask x=key.zero*0xbf58476d1ce4e5b9ULL;
    x^=key.one*0x94d049bb133111ebULL;
    x^=key.parity*0xd6e8feb86659fd93ULL;
    x^=key.counts*0x9e3779b97f4a7c15ULL;
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    return x^(x>>27);
}
struct Membership {
    std::vector<Mask> bits=std::vector<Mask>(1<<18);
    void add(Mask h) {bits[(h>>6)&(bits.size()-1)]|=bit(h&63);}
    bool has(Mask h) const {return bits[(h>>6)&(bits.size()-1)]&bit(h&63);}
};
Mask pack(const Counts& counts) {
    Mask result=0;
    for(int x:counts) {
        if(x<0 || x>127) return ~Mask(0);
        result=(result<<7)|x;
    }
    return result;
}

struct Arm {
    std::vector<std::vector<int>> layers;
    std::vector<std::vector<const Constraint*>> tests;
    Mask mask=0, digit_sites=0;
    std::array<Mask,3> edge_starts{};
    Mask leaves=0,offset=0;
    std::array<std::array<Mask,3>,60> parity{};
};
struct Search {
    int p,t,a,b,h,half,span;
    std::array<int,3> sites{};
    int dilation=1,origin=0;
    Mask ring, defects=0, overlap=0;
    std::vector<Constraint> equations;
    std::vector<int> deficits;
    std::array<Arm,2> arms;
    std::vector<Entry> entries;
#ifdef THREE_MIXED_HASH
    std::vector<unsigned> buckets,links;
#endif
    Membership boundary,keys;
    Labeled prescribed{}, partner{}, label{};
    Mask queries=0,joined=0,hits=0;

    int mod(int i) const { i%=p; return i<0 ? i+p : i; }
    Mask shift(Mask x,int j) const { return ((x<<j)&ring)|(x>>(p-j)); }
    static int phase(int exponent) {
        return std::array<int,3>{1,2,3}[(exponent%3+3)%3];
    }
    Search(int length,int site,int first,int second,int seam) : p(length),t(site),a(first),b(second) {
        if((p!=5 && p!=11 && p!=17 && p!=53 && p!=59) || t<2 || t>=p || a<0 || a>5 || b<0 || b>5)
            throw std::invalid_argument("invalid length, positions or phases");
        ring=bit(p)-1; h=(p+1)/3; half=(p-1)/2;
        prescribed.fill(-1); partner.fill(-1);
        std::array<int,3> original{0,1,t}, exps{0,a,b};
        span=p;
        for(int d=1;d<p;d++) for(int src:original) {
            std::array<int,3> candidate{};
            for(int i=0;i<3;i++) candidate[i]=mod(d*(original[i]-src));
            int width=*std::max_element(candidate.begin(),candidate.end());
            if(width<span) {span=width;sites=candidate;dilation=d;origin=src;}
        }
        std::array<int,3> left{},right{};
        for(int j=0;j<3;j++) {
            int i=sites[j],e=exps[j];
            prescribed[i]=(e+e%2)%3; partner[i]=(e+1-e%2)%3;
            ++left[prescribed[i]]; ++right[partner[i]]; defects|=bit(i);
        }
        for(int u=0;u<3;u++) {
            std::array<int,3> total{};
            bool nonnegative=true;
            for(int i=0;i<3;i++) {
                int common=h-(i==u)-left[i];
                if(common<0) nonnegative=false;
                total[i]=common+right[i];
            }
            std::sort(total.begin(),total.end());
            if(nonnegative && total==std::array<int,3>{h-1,h,h}) deficits.push_back(u);
        }
        // Binary F4 difference at a changed site has exponent e+2 (mod 3).
        for(int lag=1;lag<=half;lag++) {
            Constraint eq;
            for(int v=0;v<3;v++) {
                int i=sites[v],d=exps[v]+2;
                for(int k=0;k<3;k++) {
                    eq.value[mod(i+lag)][k]^=phase(k-d);
                    eq.value[mod(i-lag)][k]^=phase(d-k);
                }
                for(int w=0;w<3;w++) if(mod(i-sites[w])==lag) eq.rhs^=phase(exps[v]-exps[w]);
            }
            for(int i=0;i<p;i++) if(eq.value[i]!=std::array<int,3>{}) eq.sites.push_back(i);
            equations.push_back(eq);
        }
        // Layers consist of points at common cyclic distance from the center of [0,t].
        int center=span*(p+1)/2%p;
        int width=2;
        if(seam<0) seam=(half+1-width)/2;
        if(seam<0 || seam+width>half+1) throw std::invalid_argument("invalid seam index");
        for(int side=0;side<2;side++) {
            auto& arm=arms[side];
            int first_layer=side ? half : 0;
            int last_layer=side ? seam : seam+width-1;
            for(int l=first_layer;;l+=(side ? -1 : 1)) {
                int distance=(span%2 ? half-l : l);
                std::vector<int> layer{mod(center+distance)};
                if(distance) layer.push_back(mod(center-distance));
                arm.layers.push_back(layer);
                for(int i:layer) arm.mask|=bit(i);
                if(l==last_layer) break;
            }
            arm.tests.resize(arm.layers.size());
        }
        overlap=arms[0].mask&arms[1].mask;
        arms[0].digit_sites=arms[0].mask;
        arms[1].digit_sites=ring^arms[0].mask;
        for(int lag=1;lag<=2;lag++) {
            auto& first_arm=arms[0];auto& second_arm=arms[1];
            first_arm.edge_starts[lag]=first_arm.mask&shift(first_arm.mask,p-lag);
            second_arm.edge_starts[lag]=ring^first_arm.edge_starts[lag];
            if(second_arm.edge_starts[lag]&~(second_arm.mask&shift(second_arm.mask,p-lag)))
                throw std::logic_error("edge uncovered by seam");
        }
        int crossed=0;
        for(const auto& eq:equations) {
            bool covered=false;
            for(auto& arm:arms) {
                Mask missing=0;
                for(int x:eq.sites) missing|=bit(x);
                if(missing&~arm.mask) continue;
                covered=true;
                for(std::size_t layer=0;layer<arm.layers.size();layer++) {
                    for(int x:arm.layers[layer]) missing&=~bit(x);
                    if(!missing) { arm.tests[layer].push_back(&eq);break; }
                }
            }
            if(!covered) {
                if(crossed>=32) throw std::logic_error("too many boundary equations");
                int at=2*crossed++;
                arms[1].offset^=Mask(eq.rhs)<<at;
                for(int x:eq.sites) {
                    auto& arm=arms[(arms[0].mask&bit(x)) ? 0 : 1];
                    for(int j=0;j<3;j++) arm.parity[x][j]^=Mask(eq.value[x][j])<<at;
                }
            }
        }
    }

    Digits mate(const Digits& x,Mask region) const {
        Digits y=x;
        for(int i:sites) if(region&bit(i)) {
            y[prescribed[i]]^=bit(i);y[partner[i]]^=bit(i);
        }
        return y;
    }

    std::array<int,2> edges(const Digits& word,int lag,Mask starts) const {
        std::array<int,2> count{};
        for(int color=0;color<3;color++) {
            Mask source=shift(word[color]&starts,lag);
            count[0]+=weight(source & word[color]);
            count[1]+=weight(source & word[(color+1)%3]);
        }
        return count;
    }
    Counts contribution(const Digits& x,const Arm& arm) const {
        Counts result{weight(x[0]&arm.digit_sites),weight(x[1]&arm.digit_sites)};
        const auto y=mate(x,arm.mask);
        for(int lag=1;lag<=2;lag++) {
            auto c=edges(x,lag,arm.edge_starts[lag]),d=edges(y,lag,arm.edge_starts[lag]);
            for(int i=0;i<2;i++) result[2*lag+i]=c[i]+d[i];
        }
        return result;
    }
    bool verify(const Digits& x) const {
        const auto y=mate(x,ring);
        for(int lag=1;lag<p;lag++) {
            auto c=edges(x,lag,ring),d=edges(y,lag,ring);
            if(c[0]+d[0]!=2*h-2 || c[1]+d[1]!=2*h) return false;
        }
        return true;
    }
    void add_leaf(int side,const Digits& x,Mask parity) {
        const auto& arm=arms[side];
        Key key{x[0]&overlap,x[1]&overlap,parity,0};
        Mask face=fingerprint(key);
        if(side && !boundary.has(face)) return;
        auto values=contribution(x,arm);
        key.counts=pack(values);
        if(!side) {
            if(entries.size()>=6000000) throw std::length_error("left-state cap exceeded; lower seam");
            boundary.add(face);keys.add(fingerprint(key));
            entries.push_back({key,x[0],x[1]});
            return;
        }
        for(int u:deficits) {
            Counts needed{h-(u==0),h-(u==1),2*h-2,2*h,2*h-2,2*h};
            for(int k=0;k<6;k++) needed[k]-=values[k];
            key.counts=pack(needed);
            if(key.counts==~Mask(0)) continue;
            ++queries;
            if(!keys.has(fingerprint(key))) continue;
#ifdef THREE_MIXED_HASH
            unsigned first=buckets[fingerprint(key)&(buckets.size()-1)];
            for(unsigned at=first;at;at=links[at-1]) {
                const Entry* it=&entries[at-1];
                if(key<it->key || it->key<key) continue;
#else
            auto it=std::lower_bound(entries.begin(),entries.end(),key,[](const Entry& row,const Key& target){
                return row.key<target;
            });
            for(;it!=entries.end() && !(key<it->key);++it) {
#endif
                ++joined;
                Digits word{it->zero|x[0],it->one|x[1],0};
                word[2]=ring^word[0]^word[1];
                if(verify(word)) {
                    ++hits;
                    Digits original{};
                    for(int i=0;i<p;i++) for(int d=0;d<3;d++)
                        if(word[d]&bit(mod(dilation*(i-origin)))) original[d]|=bit(i);
                    std::cout<<"pair "<<p<<' '<<t<<' '<<a<<' '<<b<<' '<<original[0]<<' '<<original[1]<<'\n';
                }
            }
        }
    }
    void next_layer(int side,std::size_t depth,Digits& x,Mask parity) {
        auto& arm=arms[side];
        if(depth==arm.layers.size()) { ++arm.leaves;add_leaf(side,x,parity);return; }
        const auto& layer=arm.layers[depth];
        int i=layer[0],j=layer.back();
        for(int u=0;u<3;u++) if(prescribed[i]<0 || u==prescribed[i]) {
            label[i]=u;x[u]|=bit(i);
            for(int v=0;v<3;v++) {
                if((j==i && v!=u) || (prescribed[j]>=0 && v!=prescribed[j])) continue;
                label[j]=v;x[v]|=bit(j);
                bool ok=true;
                for(auto eq:arm.tests[depth]) if(!eq->accepts(label)) { ok=false;break; }
                if(ok) next_layer(side,depth+1,x,parity^arm.parity[i][u]^(i==j ? 0 : arm.parity[j][v]));
                if(i!=j) x[v]^=bit(j);
            }
            x[u]^=bit(i);
        }
    }
    void run() {
        if(!deficits.empty()) {
            Digits x{};
            next_layer(0,0,x,arms[0].offset);
#ifdef THREE_MIXED_HASH
            std::size_t capacity=1;
            while(capacity<entries.size()*2) capacity*=2;
            buckets.assign(capacity,0); links.resize(entries.size());
            for(unsigned i=0;i<entries.size();i++) {
                auto& head=buckets[fingerprint(entries[i].key)&(capacity-1)];
                links[i]=head;head=i+1;
            }
#else
            std::sort(entries.begin(),entries.end(),[](const Entry& u,const Entry& v){return u.key<v.key;});
#endif
            next_layer(1,0,x,arms[1].offset);
        }
        std::cout<<"complete "<<p<<' '<<t<<' '<<a<<' '<<b<<" left "<<arms[0].leaves
                 <<" right "<<arms[1].leaves<<" queries "<<queries<<" joined "<<joined<<" hits "<<hits<<'\n';
    }
};

int main(int argc,char** argv) {
    try {
        if(argc!=5 && argc!=6) throw std::invalid_argument("usage: three-mixed P T A B [SEAM]");
        Search s(std::stoi(argv[1]),std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4]),
                 argc==6 ? std::stoi(argv[5]) : -1);
        s.run();
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n';return 2; }
}
