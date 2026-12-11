// Enumerate centered mate masks by their intersection with the first half.
// Usage: fixed-row-mates [11|17|53] [--row WORD] [first_split last_split], inclusive.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask=std::uint64_t;
using Count=std::uint64_t;
using Byte=std::uint8_t;
constexpr int prefix=8;
struct Values {
    Mask mask;
    std::array<Byte,2*prefix> values;
    Byte fourth;
};
Count choose(int n,int k) {
    if (k<0 || k>n) return 0;
    Count c=1;
    for (int i=1;i<=k;++i) c=c*(n-i+1)/i;
    return c;
}
int mod(int a,int n) {return (a%n+n)%n;}
int power(int a,int e,int n) {
    int b=1;
    while(e) {
        if(e&1) b=b*a%n;
        a=a*a%n;e>>=1;
    }
    return b;
}

template<int p,int q>
class Census {
    static constexpr int h=(p+1)/3, w=2*h, k=h-1, half=p/2, chunks=(p+7)/8;
    static constexpr int saved=half<prefix?half:prefix;
    // The first half is [0,half), the other is [half,p).
    using Chunk=std::array<std::array<Byte,256>,chunks>;
    std::array<Chunk,2*half> lookup{};
    std::array<std::array<bool,q>,half> permitted{};
    std::array<std::array<bool,p>,p> fourth_ok{};
    std::array<int,p> sq{},four{};
    int variance=0;
    std::vector<std::vector<Values>> buckets;
    Count pairs=0,passing_fourth=0,passing_split=0;
    Mask sum_mask=0;
    int sum_freq(Mask b,int f) const {
        int s=0;
        for(int j=0;j<chunks;++j) {s+=lookup[f][j][b&255];b>>=8;}
        return s%q;
    }
    Values data(Mask b,int quartic) const {
        Values v{b,{},static_cast<Byte>(quartic)};
        for(int i=0;i<2*saved;++i) v.values[i]=sum_freq(b,i);
        return v;
    }
    bool passes(const Values& a,const Values& b) const {
        for(int i=0;i<saved;++i) {
            int x=a.values[2*i]+b.values[2*i],y=a.values[2*i+1]+b.values[2*i+1];
            if(!permitted[i][x*y%q]) return false;
        }
        Mask combined=a.mask|b.mask;
        for(int i=saved;i<half;++i)
            if(!permitted[i][sum_freq(combined,2*i)*sum_freq(combined,2*i+1)%q]) return false;
        return true;
    }
    template<class Visit>
    void subsets(int first,int last,int need,Mask bits,int centroid,int second,int fourth,Visit& visit) {
        if(!need) {visit(bits,centroid,second,fourth);return;}
        for(int pos=first;pos<=last-need;++pos)
            subsets(pos+1,last,need-1,bits|(Mask(1)<<pos),
                    (centroid+pos)%p,(second+sq[pos])%p,(fourth+four[pos])%p,visit);
    }
public:
    explicit Census(const std::string& raw) : buckets(p*p) {
        if(raw.size()!=p || std::count(raw.begin(),raw.end(),'0')!=k ||
           std::count(raw.begin(),raw.end(),'1')!=h || std::count(raw.begin(),raw.end(),'2')!=h)
            throw std::invalid_argument("normalized row composition");
        int cent=0;
        for(int j=0;j<p;++j) {sq[j]=j*j%p;four[j]=sq[j]*sq[j]%p;if(raw[j]=='0')cent+=j;}
        cent=cent*power(k,p-2,p)%p;
        std::array<int,p>x{};
        std::array<int,5> xm{},dm{};
        for(int j=0;j<p;++j) {
            int t=raw[(j+cent)%p]-'0';
            x[j]=t==2?-1:t;
            for(int i=0;i<=4;++i) {
                int ji=power(j,i,p);
                xm[i]=mod(xm[i]+ji*x[j],p);dm[i]=(dm[i]+ji*x[j]*x[j])%p;
            }
        }
        if(xm[0] || dm[0]!=w || dm[1]) throw std::logic_error("row composition or centering");
        int u=xm[1],e2=mod(u*u-dm[2],p);
        variance=mod(-e2,p);
        int y3=mod(-xm[3]-3*u*(dm[2]-e2)*power(w,p-2,p),p);
        int c=mod(-xm[2]*xm[2]+4*u*(xm[3]-y3)*power(3,p-2,p)-w*dm[4]
                  -3*(dm[2]*dm[2]+e2*e2),p);
        std::array<bool,p> squares{};for(int j=0;j<p;++j)squares[sq[j]]=true;
        for(int a=0;a<p;++a)for(int b=0;b<p;++b)fourth_ok[a][b]=squares[(c+w*(a+b))%p];
        if((q-1)%p) throw std::logic_error("nonsplit prime");
        int root=1;
        for(int g=2;root==1 && g<q;++g)root=power(g,(q-1)/p,q);
        if(root==1 || power(root,p,q)!=1)throw std::logic_error("root order");
        std::array<bool,q> qsq{};for(int i=0;i<q;++i)qsq[i*i%q]=true;
        for(int f=0;f<half;++f) {
            int X[2]{},D[2]{};
            for(int sign=0;sign<2;++sign) {
                for(int j=0;j<p;++j) {
                    int R=power(root,mod((sign?-1:1)*(f+1)*j,p),q);
                    X[sign]=mod(X[sign]+x[j]*R,q);
                    D[sign]=mod(D[sign]+x[j]*x[j]*R,q);
                    lookup[2*f+sign][j/8][1<<(j%8)]=R;
                }
                for(auto& ch:lookup[2*f+sign])
                    for(int m=1;m<256;++m)if(m&(m-1))ch[m]=(ch[m&(m-1)]+ch[m&-m])%q;
            }
            int skew=mod(D[0]*X[1]-X[0]*D[1],q);
            int constant=mod(8*h-X[0]*X[1]-3*D[0]*D[1],q);
            for(int v=0;v<q;++v) {
                int disc=mod(skew*skew+4*v*(constant-3*v),q);
                permitted[f][v]=qsq[disc];
            }
        }
    }
    void run(int left) {
        int right=k-left;
        bool store_left=choose(half,left)<=choose(p-half,right);
        buckets.assign(p*p,{});
        pairs=passing_fourth=passing_split=sum_mask=0;
        Count stored=0,queried=0;
        auto store=[&](Mask b,int s,int v,int f) {
            buckets[s*p+v].push_back(data(b,f));++stored;
        };
        auto query=[&](Mask b,int s,int v,int f) {
            ++queried;
            const auto& records=buckets[((p-s)%p)*p+mod(variance-v,p)];
            if(records.empty()) return;
            Values y=data(b,f);pairs+=records.size();
            for(const auto& t:records) {
                if(!fourth_ok[f][t.fourth])continue;
                ++passing_fourth;
                if(!passes(y,t))continue;
                Mask mask=y.mask|t.mask;
                ++passing_split;sum_mask^=mask;
                std::cout<<"mask "<<left<<" "<<mask<<"\n";
            }
        };
        if(store_left) {
            subsets(0,half,left,0,0,0,0,store);
            subsets(half,p,right,0,0,0,0,query);
        } else {
            subsets(half,p,right,0,0,0,0,store);
            subsets(0,half,left,0,0,0,0,query);
        }
        if(stored*queried!=choose(half,left)*choose(p-half,right))throw std::logic_error("half coverage");
        std::cout<<"split "<<left<<" half_products "<<stored*queried<<" moments2 "<<pairs
                 <<" moments4 "<<passing_fourth<<" square_all "<<passing_split<<" xor "<<sum_mask<<std::endl;
    }
};
int main(int argc,char**argv) {
    const int p=argc>1?std::stoi(argv[1]):17;
    if(p!=11 && p!=17 && p!=53)throw std::invalid_argument("supported periods are 11, 17 and 53");
    std::string row=p==11?"00202111221":p==17?"01012212002122101":"00121110211122022200101020221201010021022201120121120";
    int at=std::min(argc,2);
    if(at+1<argc && std::string(argv[at])=="--row"){
        row=argv[at+1];at+=2;
        std::cout<<"first_row "<<p<<" "<<row<<"\n";
    }
    if(argc!=at && argc!=at+2)throw std::invalid_argument("use [period] [--row word] [first_split last_split]");
    int lo=at==argc?0:std::stoi(argv[at]),hi=at==argc?(p+1)/3-1:std::stoi(argv[at+1]);
    if(lo<0 || hi<lo || hi>(p+1)/3-1)throw std::invalid_argument("split bounds");
    if(p==11) {
        Census<11,23> c(row);
        for(int j=lo;j<=hi;++j)c.run(j);
    } else if(p==17) {
        Census<17,103> c(row);
        for(int j=lo;j<=hi;++j)c.run(j);
    } else {
        Census<53,107> c(row);
        for(int j=lo;j<=hi;++j)c.run(j);
    }
}
