// Directed triangle under comparison with a conjugated mate.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

using Word = std::uint64_t;
using Masks = std::array<Word,3>;

static void need(bool ok, const char *message) {
    if (!ok) throw std::runtime_error(message);
}
static int pop(Word x) { return __builtin_popcountll(x); }
static int first(Word x) { return __builtin_ctzll(x); }
static Word choose(int a,int b) {
    if (b<0 || b>a) return 0;
    Word r=1;
    for (int i=1;i<=b;++i) r=r*(a-i+1)/i;
    return r;
}

struct Run {
    int start, finish;
    Masks change;
};
struct Column {
    Word delta;
    Masks change;
};

struct Triangle {
    int p, m, h, shard, parts;
    Word full, half, fixed;
    Masks edits{}, edit_delta{};
    Word shapes=0, compatible=0, words=0, solved=0, vectors=0, balanced=0, exact=0;
    int maximum=0;
    bool verify;
    std::array<int,32> free_site{};
    std::array<Run,16> block{};
    std::array<Column,60> variable{};

    Triangle(int prime,int index,int n,bool verify)
        :p(prime),m(p/2),h((p+1)/3),shard(index),parts(n),full((Word(1)<<p)-1),
         half((Word(1)<<(m+1))-2),fixed(pair(1)|1),verify(verify) {
        need((p==5 || p==11 || p==17 || p==53 || p==59) &&
             parts>0 && shard>=0 && shard<parts,"parameters");
        edits={bit(-1),1,bit(1)};
        edit_delta={bit(-1)|bit(1),bit(-1)|1,1|bit(1)};
    }
    Word bit(int i) const { return Word(1)<<((i+p)%p); }
    Word pair(int j) const { return bit(-j)|bit(j); }
    Word rot(Word a,int j) const { return ((a<<j)&full) | (a>>(p-j)); }
    Word reverse(Word z) const {
        Word a=z;
        a=((a&0x5555555555555555ULL)<<1)|((a>>1)&0x5555555555555555ULL);
        a=((a&0x3333333333333333ULL)<<2)|((a>>2)&0x3333333333333333ULL);
        a=((a&0x0f0f0f0f0f0f0f0fULL)<<4)|((a>>4)&0x0f0f0f0f0f0f0f0fULL);
        return ((__builtin_bswap64(a)>>(63-p))&full)|(z&1);
    }
    static Masks add(const Masks& x,const Masks& y) {
        return {x[0]^y[0],x[1]^y[1],x[2]^y[2]};
    }
    int agreements(const Masks &x,int s) const {
        return pop(x[0]&rot(x[0],s))+pop(x[1]&rot(x[1],s))+pop(x[2]&rot(x[2],s));
    }
    int ahead(const Masks& x,int s)const{
        return pop(x[1]&rot(x[0],s))+pop(x[2]&rot(x[1],s))+pop(x[0]&rot(x[2],s));
    }
    Word syndrome(const Masks& x) const {
        Masks y=add(x,edit_delta);
        Word g=0;
        for(int s=1;s<=m;++s){
            int a=agreements(x,s)+agreements(y,s);
            if(verify) {
                need(ahead(x,s)-ahead(x,p-s)==ahead(y,s)-ahead(y,p-s),"integer winding");
                need(a%2==0,"agreement parity");
            }
            if(a&2)g|=bit(s);
        }
        return g;
    }
    bool physical(const Masks &x) const {
        Masks y=add(x,edit_delta);
        for(int s=1;s<=m;++s)
            if(agreements(x,s)+agreements(y,s)!=2*h-2)return false;
        for(int s=1;s<p;++s)need(ahead(x,s)+ahead(y,p-s)==2*h,"directed equality");
        return true;
    }

    // Each set bit is a link from radius j to j+1. A component has one sign.
    void solve(Word links) {
        ++shapes;
        const int nblock=pop(links & ~(links<<1)), nf=m-1-pop(links)-nblock;
        const int zeros=h/2-1-nblock;
        if (zeros<0 || zeros>nf) return;
        ++compatible;
        const int copies=nblock?2:1;
        words+=choose(nf,zeros)<<(nf-zeros+nblock);
        Masks x=edits, sym{};
        int f=0,u=0;
        for(int r=2;r<=m;++r) {
            if(!(links & bit(r-2))) {
                free_site[f++]=r;
                if(nf==zeros)x[0]|=pair(r);
                else { x[1]|=bit(-r); x[2]|=bit(r); }
                continue;
            }
            int a=r;
            while(r<m && (links & bit(r-2)))++r;
            Masks d{};
            auto assign=[&](int j,int l,int right,int missing) {
                x[l]|=bit(-j);
                x[right]|=bit(j);
                for(int i=0;i<3;++i) {
                    if(i!=missing)d[i]|=bit(-j);
                    if(i!=(3-missing)%3)d[i]|=bit(j);
                }
            };
            assign(a,0,2,2);
            for(int j=a+1;j<r;++j) {
                int t=(j-a)%2?1:2;
                assign(j,t,t,0);
            }
            if((r-a)%2) assign(r,0,1,1);
            else assign(r,2,0,1);
            sym=add(sym,d);
            block[u++]={a,r,d};
        }
        need(u==nblock && f==nf,"block count");
        int n=0;
        Word zero_bits=0,swap_bits=0;
        // The first sign is fixed by exchanging the two words and reflecting.
        for(int i=1;i<nblock;++i) {
            const Run &r=block[i];
            Masks outside=add(sym,r.change);
            Word v=rot(outside[2],r.start)^rot(outside[1],r.finish);
            for(int j=r.start+1;j<r.finish;++j)v^=rot(outside[0],j);
            variable[n++]={(v^reverse(v))&half,r.change};
        }
        Masks effective=add(sym,edit_delta);
        if(zeros && zeros<nf) for(int i=0;i<nf;++i) {
            int j=free_site[i];
            Word v=rot(effective[2],j);
            zero_bits|=Word(1)<<n;
            variable[n++]={((v^reverse(v)^pair(2*j))&half)|1,{pair(j),bit(-j),bit(j)}};
        }
        if(zeros<nf) for(int i=0;i<nf;++i) {
            int j=free_site[i];
            Word v=rot(effective[0],j);
            swap_bits|=Word(1)<<n;
            variable[n++]={(v^reverse(v))&half,{0,pair(j),pair(j)}};
        }
        Word base=syndrome(x);
        Word rhs=base^half;
        if(zeros<nf && zeros%2)rhs|=1;
        Word pivot[32]{}, source[32]{}, kernel[60]{};
        int nullity=0;
        for(int i=0;i<n;++i) {
            Word t=variable[i].delta,z=Word(1)<<i;
            if(verify)need((t&half)==(base^syndrome(add(x,variable[i].change))),"direct column");
            while(t) {
                int j=first(t);
                if(!pivot[j]) {pivot[j]=t;source[j]=z;break;}
                t^=pivot[j];z^=source[j];
            }
            if(!t)kernel[nullity++]=z;
        }
        Word selected=0;
        while(rhs) {
            int j=first(rhs);
            if(!pivot[j])return;
            rhs^=pivot[j];selected^=source[j];
        }
        ++solved;
        maximum=std::max(maximum,nullity);
        vectors+=Word(1)<<nullity;
        for(Word i=0;i<(Word(1)<<nullity);++i) {
            if(i)selected^=kernel[first(i)];
            if(zeros<nf && pop(selected&zero_bits)!=zeros)continue;
            if((selected&zero_bits)&((selected&swap_bits)>>nf))continue;
            Masks a=x;
            for(Word z=selected;z;z&=z-1)a=add(a,variable[first(z)].change);
            need(pop(a[0])==h-1 && pop(a[1])==h && pop(a[2])==h,"physical balance");
            if(verify)need(syndrome(a)==half,"binary residual");
            balanced+=copies;
            if(physical(a)) {
                exact+=copies;
                std::cout<<"hit "<<p<<" "<<links<<" "<<a[0]<<" "<<a[1]<<" "<<copies<<"\n";
            }
        }
    }

    void run() {
        Word bound=Word(1)<<(m-2);
        for(Word links=shard;links<bound;links+=parts)solve(links);
        std::cout<<"triangle "<<p<<" "<<shard<<" "<<parts<<" "<<shapes<<" "<<compatible
                 <<" "<<words<<" "<<solved<<" "<<vectors<<" "<<maximum<<" "<<balanced<<" "<<exact<<"\n";
    }
};

int main(int argc,char **argv) {
    try {
        need(argc==4||argc==5,"period shard parts [--verify]");
        int p=std::stoi(argv[1]);
        need(p==5||p==11||p==17||p==53||p==59,"length");
        if(argc==5)need(std::string(argv[4])=="--verify","flag");
        Triangle(p,std::stoi(argv[2]),std::stoi(argv[3]),argc==5).run();
    } catch(const std::exception &e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
