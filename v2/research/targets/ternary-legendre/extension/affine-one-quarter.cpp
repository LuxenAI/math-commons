// A single changed digit under either square root of -1, at primes p = 5 (mod 12).
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>
using Word=std::uint64_t;
static int wt(Word w){return __builtin_popcountll(w);}
static int low(Word w){return __builtin_ctzll(w);}
static void need(bool b,const char *m){if(!b)throw std::runtime_error(m);}

struct Counts {Word parity=0, balanced=0, local=0, moment=0, winding=0, exact=0;};
struct Test {
    int p,r,h,n,a=0,shard,parts,index=0;
    Word mask, patterns=0, admitted=0, middle=0;
    std::array<std::array<int,4>,16> orbit{};
    std::array<int,16> types{};
    std::array<Counts,2> totals{};
    Test(int prime,int splits,int j,int parts):p(prime),r(splits),h((p+1)/3),n((p-1)/4),
            shard(j),parts(parts),mask((Word(1)<<p)-1) {
        need((p==5||p==17||p==53)&&r>0&&r%2==0&&r<=h/2&&parts>0&&j>=0&&j<parts,"parameters");
        for(int z=2;z<p && !a;++z)if(z*z%p==p-1)a=z;
        int gen=0;
        for(int z=2;z<p && !gen;++z){int d=1,v=z;while(v!=1){v=v*z%p;++d;}if(d==p-1)gen=z;}
        int x=1;
        for(int i=0;i<n;++i){int y=x;for(int t=0;t<4;++t){orbit[i][t]=y;y=a*y%p;}x=x*gen%p;}
    }
    Word bit(int i)const{return Word(1)<<i;}
    Word rot(Word v,int d)const{return ((v<<d)&mask)|(v>>(p-d));}
    Word rev(Word z)const {
        z=((z&0x5555555555555555ULL)<<1)|((z>>1)&0x5555555555555555ULL);
        z=((z&0x3333333333333333ULL)<<2)|((z>>2)&0x3333333333333333ULL);
        z=((z&0x0f0f0f0f0f0f0f0fULL)<<4)|((z>>4)&0x0f0f0f0f0f0f0f0fULL);
        z=__builtin_bswap64(z);
        return ((z>>(63-p))&mask)|(z>>63);
    }
    int first_moment(Word z)const{int m=0;while(z){m+=low(z);z&=z-1;}return m%p;}
    int agree(Word z,Word b,Word c,int j)const{return wt(z&rot(z,j))+wt(b&rot(b,j))+wt(c&rot(c,j));}
    int ahead(Word z,Word b,Word c,int j)const{return wt(b&rot(z,j))+wt(c&rot(b,j))+wt(z&rot(c,j));}
    void verify(Word c,Word z,int direction) {
        Counts &out=totals[direction];++out.parity;
        if(wt(z)!=h)return;
        ++out.balanced;
        const Word b=mask^z^c;
        const int slope=direction?p-a:a;
        for(int t=0;t<n;++t) {
            const auto &v=orbit[t];
            int d[4];
            for(int j=0;j<4;++j)d[j]=int((b>>v[j])&1)-int((z>>v[j])&1);
            if(d[0]+d[2]!=d[1]+d[3])return;
        }
        ++out.local;
        if(((slope-2)*first_moment(c)-(slope+1)*first_moment(z))%p)return;
        ++out.moment;
        const Word zp=z^1,bp=b^1;
        for(int j=1;j<=p/2;++j) {
            int d=slope*j%p;
            int wx=wt(z&rot(c,j))-wt(c&rot(z,j));
            int wy=wt(zp&rot(c,d))-wt(c&rot(zp,d));
            if(wx+wy)return;
        }
        ++out.winding;
        for(int j=1;j<=p/2;++j) {
            int d=slope*j%p;
            if(agree(z,b,c,j)+agree(zp,bp,c,d)!=2*h-2)return;
            need(ahead(z,b,c,j)+ahead(zp,bp,c,d)==2*h,"directed target");
        }
        ++out.exact;
        std::cout<<"pair "<<p<<" "<<r<<" "<<slope<<" "<<z<<" "<<c<<std::endl;
    }
    void solve(Word c) {
        ++middle;
        const Word cs=rev(c), half=(Word(1)<<(p/2+1))-2;
        Word fixed=1;
        std::array<Word,32> moves{};
        int vars=0;
        Word positive=c&~cs,negative=cs&~c,w[2]{};
        for(int t=0;t<n;++t) {
            int d[4]; Word cell=0;
            for(int j=0;j<4;++j){d[j]=orbit[t][j];cell|=bit(d[j]);}
            if(types[t]==3)continue;
            if(types[t]==0) {
                for(int j=1;j<4;++j)moves[vars++]=bit(d[0])|bit(d[j]);
            } else {
                Word other=cell&~c;
                moves[vars++]=other;
                if(types[t]==1)fixed|=other&-other;
                else for(int j=0;j<4;++j) {
                    Word x=bit(d[j]),y=bit(d[(j+1)%4]);
                    if(((positive&x)&&(positive&y))||((negative&x)&&(negative&y)))w[0]|=x;
                    else w[1]|=x;
                }
            }
        }
        auto skew=[&](Word z) {
            Word result=0;
            while(z){int i=low(z);z&=z-1;result^=rot(cs,i)^rot(c,(p-i)%p);}
            return result&half;
        };
        std::array<Word,64> pivots{},pre{};
        std::array<Word,32> kernel{};int d=0;
        for(int i=0;i<vars;++i) {
            Word v=skew(moves[i]),physical=moves[i];
            while(v){int j=low(v);if(!pivots[j]){pivots[j]=v;pre[j]=physical;break;}
                v^=pivots[j];physical^=pre[j];}
            if(!v)kernel[d++]=physical;
        }
        Word baseline=skew(fixed);
        for(int sign=0;sign<2;++sign) {
            Word v=baseline^(w[sign]&half),z=fixed;
            while(v){int j=low(v);if(!pivots[j])break;v^=pivots[j];z^=pre[j];}
            if(v)continue;
            for(Word n=0;n<(Word(1)<<d);++n){if(n)z^=kernel[low(n)];verify(c,z,sign);}
        }
    }
    void fill(int t,Word c,bool has_split) {
        if(t==n){solve(c);return;}
        const auto &v=orbit[t];
        if(types[t]==0){fill(t+1,c,has_split);return;}
        if(types[t]==3){fill(t+1,c|bit(v[0])|bit(v[1])|bit(v[2])|bit(v[3]),has_split);return;}
        if(types[t]==1) {
            fill(t+1,c|bit(v[0])|bit(v[2]),has_split);
            fill(t+1,c|bit(v[1])|bit(v[3]),has_split);
        } else for(int j=0;j<(has_split?4:1);++j)
            fill(t+1,c|bit(v[j])|bit(v[(j+1)%4]),true);
    }
    void pattern() {
        for(int shift=1;shift<n;++shift) {
            int k=0;while(k<n&&types[k]==types[(k+shift)%n])++k;
            need(k<n,"constant or short-period pattern");
            if(types[k]>types[(k+shift)%n])return;
        }
        if(index++%parts!=shard)return;
        ++admitted;fill(0,0,false);
    }
    void lists(int t,std::array<int,4> &need_type) {
        if(t==n){++patterns;pattern();return;}
        for(int x=0;x<4;++x)if(need_type[x]){--need_type[x];types[t]=x;lists(t+1,need_type);++need_type[x];}
    }
    void run() {
        for(int all=0;all*2<=h/2-r;++all) {
            int sym=h/2-r-2*all, empty=n-r-sym-all;
            if(empty<0)continue;
            std::array<int,4> need_type{empty,sym,r,all};lists(0,need_type);
        }
        std::cout<<"cut "<<p<<" "<<r<<" "<<shard<<" "<<parts<<" "<<patterns<<" "<<index<<" "
                 <<admitted<<" "<<middle;
        for(auto z:totals)std::cout<<" "<<z.parity<<" "<<z.balanced<<" "<<z.local<<" "<<z.moment<<" "
                                  <<z.winding<<" "<<z.exact;
        std::cout<<"\n";
    }
};
int main(int argc,char **argv){
    try{need(argc==5,"use period splits shard parts");
        Test(std::stoi(argv[1]),std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4])).run();}
    catch(const std::exception &e){std::cerr<<e.what()<<"\n";return 1;}
}
