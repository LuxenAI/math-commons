// Search centered deficient masks for several first rows sharing their second moment.
// Packet rows and the first-prime tables are produced by fixed-row-batch.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

using U=std::uint64_t;
static void require(bool ok,const char* msg){if(!ok)throw std::runtime_error(msg);}
static int mod(int a,int p){int v=a%p;return v<0?v+p:v;}
template<int q> static int powq(int a,int e){
    int z=1;while(e){if(e&1)z=z*a%q;a=a*a%q;e>>=1;}return z;
}

template<int p,int q,int prefix>
class Search {
    using Word=std::conditional_t<q<=256,std::uint8_t,std::uint16_t>;
    static constexpr int half=p/2,k=(p+1)/3-1,chunks=(p+7)/8;
    using Table=std::array<std::array<Word,256>,chunks>;
    struct Part {U bits;std::array<Word,2*prefix> spec;int fourth;};
    std::array<Table,2*half> lookup{};
    std::array<std::array<U,q>,half> allowed{};
    std::array<U,p> fourth{};
    std::array<int,p> sq{},sq4{};
    std::vector<std::vector<Part>> buckets;
    std::vector<std::string> rows;
    std::vector<U> hits,checksums;
    int variance;
    U tested=0,stored=0,queried=0;
    int freq(U b,int t) const {
        int v=0;
        for(int i=0;i<chunks;++i){v+=lookup[t][i][b&255];b>>=8;}
        return v%q;
    }
    Part make(U bits,int fourth)const{
        Part a{bits,{},fourth};
        for(int i=0;i<2*prefix;++i)a.spec[i]=freq(bits,i);
        return a;
    }
    template<class Visitor> void subsets(int at,int end,int count,U bits,int sum,int square,int power,Visitor& visit) {
        if(!count){visit(bits,sum,square,power);return;}
        for(int i=at;i<=end-count;++i)
            subsets(i+1,end,count-1,bits|(U(1)<<i),(sum+i)%p,(square+sq[i])%p,(power+sq4[i])%p,visit);
    }
    static U negative(U radius){
        U out=0;
        while(radius){int j=__builtin_ctzll(radius);out|=U(1)<<(p-j);radius&=radius-1;}
        return out;
    }
    U sieve(const Part& a,const Part& b,int center,U& mask)const{
        U live=fourth[(a.fourth+b.fourth)%p];
        for(int i=0;i<prefix;++i) {
            if(!live)return 0;
            int f=(center+a.spec[2*i]+b.spec[2*i+1])*(center+a.spec[2*i+1]+b.spec[2*i])%q;
            live&=allowed[i][f];
        }
        if(!live)return 0;
        mask=a.bits|negative(b.bits)|U(center);
        for(int i=prefix;i<half;++i){
            live&=allowed[i][freq(mask,2*i)*freq(mask,2*i+1)%q];
            if(!live)return 0;
        }
        return live;
    }
public:
    Search(int target,int count,int root):buckets(p*p),variance(target) {
        require(count>0 && count<=64 && root>1 && powq<q>(root,p)==1,"packet dimensions or root");
        for(int i=0;i<p;++i){sq[i]=i*i%p;sq4[i]=sq[i]*sq[i]%p;}
        for(int r=0;r<count;++r){
            std::string s;std::cin>>s;require(s.size()==p,"word length");
            rows.push_back(s);
            for(int v=0;v<p;++v){int a;std::cin>>a;require(a==0||a==1,"fourth bit");fourth[v]|=U(a)<<r;}
            for(int t=0;t<half;++t)
                for(int v=0;v<q;++v){int a;std::cin>>a;require(a==0||a==1,"prime bit");allowed[t][v]|=U(a)<<r;}
        }
        require(bool(std::cin),"truncated packet");
        std::string extra;require(!(std::cin>>extra),"unexpected packet trailer");
        for(int i=0;i<half;++i)for(int j=0;j<p;++j){
            int e=(i+1)*j%p;
            lookup[2*i][j/8][1<<(j%8)]=powq<q>(root,e);
            lookup[2*i+1][j/8][1<<(j%8)]=powq<q>(root,(p-e)%p);
        }
        for(auto& f:lookup)for(auto& chunk:f)
            for(int b=1;b<256;++b)if(b&(b-1))chunk[b]=(chunk[b&(b-1)]+chunk[b&-b])%q;
        hits.resize(count);checksums.resize(count);
        std::cout<<"packet "<<p<<' '<<q<<' '<<variance;
        for(const auto& s:rows)std::cout<<' '<<s;
        std::cout<<std::endl;
    }
    void run(int split,int slice,int slices) {
        int center=split%2,left=split/2,other=k-center-left;
        require(left<=other,"invalid reflection representative");
        for(auto& b:buckets)b.clear();
        std::fill(hits.begin(),hits.end(),0);std::fill(checksums.begin(),checksums.end(),0);
        tested=stored=queried=0;
        auto save=[&](U bits,int sum,int square,int power) {
            if(sum%slices!=slice)return;
            ++stored;buckets[sum*p+square].push_back(make(bits,power));
        };
        auto test=[&](U bits,int sum,int square,int power) {
            int complement=sum;
            if(complement%slices!=slice)return;
            ++queried;
            const auto& bucket=buckets[complement*p+mod(variance-square,p)];
            if(bucket.empty())return;
            auto v=make(bits,power);
            if(left!=other)tested+=bucket.size();
            for(const auto& u:bucket) {
                if(left==other){if(u.bits>bits)continue;++tested;}
                U out=0;
                U live=sieve(u,v,center,out);
                if(!live)continue;
                do{
                    int row=__builtin_ctzll(live);
                    ++hits[row];checksums[row]^=out;
                    std::cout<<"mask "<<split<<' '<<slice<<' '<<row<<' '<<out<<'\n';
                    live&=live-1;
                }while(live);
            }
        };
        subsets(1,half+1,left,0,0,0,0,save);
        subsets(1,half+1,other,0,0,0,0,test);
        std::cout<<"cut "<<split<<' '<<slice<<' '<<slices<<' '<<stored<<' '<<queried<<' '<<tested;
        for(std::size_t j=0;j<rows.size();++j)std::cout<<' '<<hits[j]<<' '<<checksums[j];
        std::cout<<std::endl;
    }
};

template<int p,int q,int prefix> void work(int v,int n,int root,int first,int last,int slice,int slices) {
    require(first>=0 && first<=last && last<=(p+1)/3-1 && slice>=0 && slice<slices && slices<=p,"invalid cut");
    Search<p,q,prefix> search(v,n,root);
    for(int j=first;j<=last;++j)search.run(j,slice,slices);
}
int main(int argc,char**argv){
    try{
        require(argc==5,"use FIRST_SPLIT LAST_SPLIT SLICE SLICES, packet on standard input");
        int p=0,q=0,root=0,v=0,n=0;std::string tag;
        std::cin>>tag>>p>>q>>root>>v>>n;
        require(tag=="fixed-row-v1" && v>=0 && v<p,"invalid packet");
        int first=std::stoi(argv[1]),last=std::stoi(argv[2]),slice=std::stoi(argv[3]),slices=std::stoi(argv[4]);
        if(p==11 && q==23)work<11,23,5>(v,n,root,first,last,slice,slices);
        else if(p==17 && q==103)work<17,103,8>(v,n,root,first,last,slice,slices);
        else if(p==53 && q==107)work<53,107,10>(v,n,root,first,last,slice,slices);
        else if(p==59 && q==709)work<59,709,10>(v,n,root,first,last,slice,slices);
        else throw std::runtime_error("unsupported period or prime");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
