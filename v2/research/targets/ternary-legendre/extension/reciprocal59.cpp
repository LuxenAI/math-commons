// Hermitian-reciprocal GF(4) differences with a primitive zero at length 59.
// Compile with c++ -O3 -std=c++17 reciprocal59.cpp.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <utility>
#include <vector>

using U=std::uint64_t;
using H=std::uint32_t;
constexpr int p=59,m=29;
constexpr U full=(U{1}<<p)-1;
void check(bool b,const char*s){if(!b)throw std::runtime_error(s);}
U can(U x){return x>>(p-1)?x^full:x;}
U rot(U x,int s){return can(((x<<s)&full)|(x>>(p-s)));}
struct Node{U key;H a,b;};
struct Search{
    U om=0;
    std::array<std::array<U,4>,m> col{};
    std::vector<Node> part;
    std::set<U> words[2][9];
    U halves[5]{};
    Search(){
        for(int j=1;j<p;j++)om|=U{1}<<(j*j%p);
        om=can(om);U q2=0;
        for(int i=0;i<p;i++)if((om>>i)&1)q2^=U{1}<<(2*i%p);
        check(can(q2)==(om^1) && om!=1 && om,"quadratic element");
        const U coeff[4]={0,1,om,om^1};const int conj[4]={0,1,3,2};
        for(int j=1;j<=m;j++)for(int c=1;c<4;c++)
            col[j-1][c]=rot(coeff[c],j)^rot(coeff[conj[c]],p-j);
    }
    void gen(int next,int n,U key,H a,H b){
        part.push_back({key,a,b});++halves[n];if(n==4)return;
        for(int j=next;j<m;j++)for(int c=1;c<4;c++)
            gen(j+1,n+1,key^col[j][c],a|((H(c)&1)<<j),b|((H(c)>>1)<<j));
    }
    U eval(H a,H b) const{
        U v=0;for(int j=0;j<m;j++)v^=col[j][((a>>j)&1)+2*((b>>j)&1)];
        return v;
    }
    void add(const Node& x,const Node& y,int center){
        if((x.a|x.b)&(y.a|y.b))return;
        H a=x.a|y.a,b=x.b|y.b;int k=__builtin_popcount(a|b);
        if(!k && !center)return;
        check(eval(a,b)==U(center),"syndrome mismatch");
        words[center][k].insert((U(a)<<m)|b);
    }
    void run(){
        part.reserve(2100000);gen(0,0,0,0,0);
        U cnt=1;
        for(int k=0;k<=4;k++){
            if(k)cnt=cnt*(m+1-k)*3/k;
            check(cnt==halves[k],"incomplete half enumeration");
            std::cout<<"half "<<k<<" "<<cnt<<"\n";
        }
        std::sort(part.begin(),part.end(),[](const Node&x,const Node&y){return x.key<y.key;});
        // XOR by one pairs consecutive even/odd possible field keys.
        for(std::size_t i=0;i<part.size();){
            std::size_t j=i+1;while(j<part.size()&&part[j].key==part[i].key)++j;
            for(auto a=i;a<j;a++)for(auto b=a+1;b<j;b++)add(part[a],part[b],0);
            if(!(part[i].key&1)&&j<part.size()&&part[j].key==(part[i].key^1)){
                auto end=j+1;while(end<part.size()&&part[end].key==part[j].key)++end;
                for(auto a=i;a<j;a++)for(auto b=j;b<end;b++)add(part[a],part[b],1);
            }
            i=j;
        }
        int best=60;
        for(int c=0;c<2;c++)for(int k=0;k<=8;k++){
            auto& w=words[c][k];std::cout<<"center "<<c<<" pairs "<<k<<" words "<<w.size()<<"\n";
            if(!w.empty())best=std::min(best,2*k+c);
        }
        std::cout<<"minimum "<<best<<"\n";
        for(int c=0;c<2;c++)for(int k=0;k<=8;k++)if(2*k+c==best){
            U w=*words[c][k].begin();std::cout<<"witness "<<c<<" "<<(w>>m)<<" "<<(w% (U{1}<<m))<<"\n";
        }
    }
};
int main(){try{Search s;s.run();}catch(std::exception const&e){std::cerr<<e.what()<<'\n';return 1;}}
