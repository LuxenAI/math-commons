// Exhaustive arbitrary four-position changes between the same two letters.
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using U=std::uint64_t;
U bit(int i){return U(1)<<i;}
int wt(U x){return __builtin_popcountll(x);}
int number(const char* s){
    std::string v(s);int x;auto r=std::from_chars(v.data(),v.data()+v.size(),x);
    if(r.ec!=std::errc()||r.ptr!=v.data()+v.size())throw std::invalid_argument("invalid integer");
    return x;
}
struct Row {U lhs=0;unsigned rhs=0;};
struct Orientation { std::string key;U plus=0,minus=0,consistent=0,assignments=0,hits=0;std::array<int,31> dd{};};
struct Shared {
    int p,h,half;U ring,S=0;std::array<int,4> sites;
    std::array<U,30> delta{};
    std::vector<Orientation> forms;
    Shared(int prime,std::array<int,4> s,std::vector<std::string> keys):p(prime),h((prime+1)/3),half((prime-1)/2),sites(s){
        if((p!=5 && p!=11 && p!=53 && p!=59)||keys.empty()||keys.size()>6)throw std::invalid_argument("unsupported search");
        ring=bit(p)-1;
        for(int j=0;j<4;j++){
            int i=sites[j];if(i<0||i>=p||(j&&i<=sites[j-1]))throw std::invalid_argument("invalid positions");S|=bit(i);
        }
        for(auto& key:keys){
            Orientation o;o.key=key;
            if(key.size()!=4||std::count(key.begin(),key.end(),'0')!=2||std::count(key.begin(),key.end(),'3')!=2)
                throw std::invalid_argument("expected two 0 and two 3 phases");
            for(int j=0;j<4;j++)if(key[j]=='0')o.plus|=bit(sites[j]);
            o.minus=S^o.plus;
            for(int l=1;l<=half;l++)o.dd[l]=wt(S&rot(S,l))-2*(wt(o.plus&rot(o.minus,l))+wt(o.minus&rot(o.plus,l)));
            forms.push_back(o);
        }
        for(int j=1;j<=half;j++)delta[j-1]=rot(S,j)^rot(S,p-j);
    }
    U rot(U x,int j)const{return ((x<<j)&ring)|(x>>(p-j));}
    bool verify(U e,U a,U b)const{
        U aa=ring^e^a,bb=ring^e^b;
        for(int j=1;j<p;j++){
            U er=rot(e,j),ar=rot(a,j),br=rot(b,j),as=rot(aa,j),bs=rot(bb,j);
            if(2*wt(e&er)+wt(a&ar)+wt(aa&as)+wt(b&br)+wt(bb&bs)!=2*h-2)return false;
            if(wt(a&er)+wt(aa&ar)+wt(e&as)+wt(b&er)+wt(bb&br)+wt(e&bs)!=2*h)return false;
        }
        return true;
    }
    static void insert(std::array<Row,60>& basis,unsigned& active,U lhs,unsigned rhs){
        while(lhs){
            int i=__builtin_ctzll(lhs);
            if(!basis[i].lhs){basis[i]={lhs,rhs};return;}
            auto r=basis[i];lhs^=r.lhs;rhs^=r.rhs;
        }
        active&=~rhs;
    }
    void test(U e,int n){
        U c=ring^S^e;
        unsigned whole=(1U<<forms.size())-1,active=whole;
        std::array<Row,60> basis{};
        if(n==h-1) insert(basis,active,c,((h-2)&1)?whole:0);
        for(int j=1;j<=half&&active;j++){
            U ep=rot(e,j),em=rot(e,p-j);
            int cross=wt(S&em)-wt(S&ep);
            if(cross%2)return;
            insert(basis,active,c&(ep^em),(cross/2)&1?whole:0);
            if(!active)return;
            U cp=rot(c,j),cm=rot(c,p-j);
            int common=3*wt(e&ep)+wt(c&cp)-(2*n-h-1);
            unsigned rhs=0;
            for(unsigned k=0;k<forms.size();k++){
                int residual=common+forms[k].dd[j];
                if(residual%2)active&=~(1U<<k);
                if((residual/2)&1)rhs|=1U<<k;
            }
            insert(basis,active,c&(cp^cm),rhs);
        }
        if(!active)return;
        U free=c;
        for(int i=0;i<p;i++)if(basis[i].lhs)free^=bit(i);
        for(unsigned k=0;k<forms.size();k++)if(active&(1U<<k)){
            auto& o=forms[k];++o.consistent;
            for(U d=free;;d=(d-1)&free){
                ++o.assignments;U f=d;
                for(int i=p-1;i>=0;i--)if(basis[i].lhs&&((wt(basis[i].lhs&f)^int(basis[i].rhs>>k))&1))f|=bit(i);
                int w=wt(f);
                if((w==h-2||(n==h&&w==h-3))&&verify(e,(c^f)|o.plus,(c^f)|o.minus)){
                    ++o.hits;std::cout<<"pair "<<o.key<<' '<<e<<' '<<((c^f)|o.plus)<<' '<<((c^f)|o.minus)<<'\n';
                }
                if(!d)break;
            }
        }
    }
    U image(U coefficients)const{
        U v=0;while(coefficients){v^=delta[__builtin_ctzll(coefficients)];coefficients&=coefficients-1;}return v;
    }
    void search_weight(int n){
        int b=n%2;
        std::array<Row,4> equations{};
        for(int i=0;i<4;i++){
            for(int j=0;j<half;j++)if(delta[j]&bit(sites[i]))equations[i].lhs|=bit(j);
            equations[i].rhs=b;
        }
        int rank=0;std::array<int,4> pivots{};U pivot_mask=0;
        for(int j=0;j<half&&rank<4;j++){
            int k=rank;while(k<4&&!(equations[k].lhs&bit(j)))k++;
            if(k==4)continue;
            std::swap(equations[rank],equations[k]);
            for(k=0;k<4;k++)if(k!=rank&&(equations[k].lhs&bit(j))){
                equations[k].lhs^=equations[rank].lhs;equations[k].rhs^=equations[rank].rhs;
            }
            pivots[rank++]=j;pivot_mask|=bit(j);
        }
        for(int k=rank;k<4;k++)if(equations[k].rhs){
            std::cout<<"space "<<n<<' '<<rank<<" 0 0\n";return;
        }
        U offset=0;for(int k=0;k<rank;k++)if(equations[k].rhs)offset|=bit(pivots[k]);
        U e=image(offset)^(b?ring:0);
        std::array<U,30> ranges{};int dim=0;
        for(int j=0;j<half;j++)if(!(pivot_mask&bit(j))){
            U t=bit(j);for(int k=0;k<rank;k++)if(equations[k].lhs&bit(j))t|=bit(pivots[k]);
            ranges[dim++]=image(t);
        }
        U total=bit(dim),accepted=0;
        for(U i=0;i<total;i++){
            if(wt(e)==n) {if(e&S)throw std::logic_error("non-disjoint support");++accepted;test(e,n);}
            if(i+1<total)e^=ranges[__builtin_ctzll(i+1)];
        }
        std::cout<<"space "<<n<<' '<<rank<<' '<<total<<' '<<accepted<<'\n';
    }
    void run(){
        search_weight(h-1);search_weight(h);
        for(auto& o:forms)std::cout<<"complete "<<o.key<<' '<<o.consistent<<' '<<o.assignments<<' '<<o.hits<<'\n';
    }
};
int main(int argc,char** argv){
    try{
        if(argc<7)throw std::invalid_argument("usage: shared P S0 S1 S2 S3 PHASES ...");
        std::array<int,4>s{number(argv[2]),number(argv[3]),number(argv[4]),number(argv[5])};
        Shared(number(argv[1]),s,std::vector<std::string>(argv+6,argv+argc)).run();
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
