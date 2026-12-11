// Check every balanced word within Hamming distance four of one of eight length-53 seeds.
// Supply the 159 certified, scaled cos/sin pairs on stdin; print the surviving
// asymmetric first rows in lexicographic order. A lower bound alone rejects.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
constexpr int p=53,scale=10000000;
using I=std::int64_t;
using Spectrum=std::array<std::array<int,2>,p-1>;
struct Swap { int i,j; Spectrum delta; };
constexpr std::array<const char*,8> seeds={
    "21112100220021100012022220121110220010022021121020111",
    "11022210001201010200101210010211212122022122001220121",
    "01221002112111221000201220010121020001212112112002022",
    "02112001121212122000201210000221020002221121211001211",
    "00121110211122102200101020220201010021022221120121120",
    "00212220122211201200101010220101010022011112210212210",
    "22101220000122010101220221102122121221002101111002001",
    "02201111120120022022210200012210020120022101112111102"
};
int main() {
    std::array<std::array<int,2>,3*p> grid{};
    for(auto& v:grid) if(!(std::cin>>v[0]>>v[1]) || std::abs(v[0])>scale || std::abs(v[1])>scale)
        throw std::invalid_argument("159 certified scaled roots required");
    std::set<std::string> winners;
    for(std::string s:seeds) {
        Spectrum baseline{};
        auto entry=[&](int k,int j,char d) {return grid[(3*k*j+p*(d-'0'))%(3*p)];};
        for(int k=1;k<p;++k) for(int j=0;j<p;++j) {
            auto r=entry(k,j,s[j]);
            for(int c=0;c<2;++c)baseline[k-1][c]+=r[c];
        }
        std::vector<Swap> changes;
        for(int i=0;i<p;++i) for(int j=i+1;j<p;++j) if(s[i]!=s[j]) {
            Swap swap{i,j,{}};
            for(int k=1;k<p;++k) {
                auto a=entry(k,i,s[j]),b=entry(k,j,s[i]),c=entry(k,i,s[i]),d=entry(k,j,s[j]);
                for(int h=0;h<2;++h)swap.delta[k-1][h]=a[h]+b[h]-c[h]-d[h];
            }
            changes.push_back(swap);
        }
        auto check=[&](const Spectrum& first,const Spectrum& delta,auto materialize) {
            for(int k=0;k<p-1;++k) {
                I x=std::max(0,std::abs(first[k][0]+delta[k][0])-27);
                I y=std::max(0,std::abs(first[k][1]+delta[k][1])-27);
                if(x*x+y*y>108LL*scale*scale)return;
            }
            const std::string value=materialize();
            for(int center=0;center<p;++center) {
                bool reflected=true;
                for(int pos=0;pos<p;++pos)
                    if((value[pos]=='0')!=(value[(center-pos+p)%p]=='0')) {reflected=false;break;}
                if(reflected)return;
            }
            winners.insert(value);
        };
        Spectrum empty{};
        check(baseline,empty,[&](){return s;});
        for(std::size_t i=0;i<changes.size();++i) {
            const auto& a=changes[i];
            Spectrum first=baseline;
            for(int k=0;k<p-1;++k) for(int j=0;j<2;++j)first[k][j]+=a.delta[k][j];
            check(first,empty,[&](){std::string v=s;std::swap(v[a.i],v[a.j]);return v;});
            for(std::size_t j=i+1;j<changes.size();++j) {
                const auto& b=changes[j];
                if(a.i==b.i || a.i==b.j || a.j==b.i || a.j==b.j) continue;
                check(first,b.delta,[&](){
                    std::string v=s;std::swap(v[a.i],v[a.j]);std::swap(v[b.i],v[b.j]);return v;
                });
            }
        }
        for(int i=0;i<p;++i) if(s[i]=='0')for(int j=0;j<p;++j)if(s[j]=='1')
            for(int l=0;l<p;++l)if(s[l]=='2')for(int direction:{1,2}) {
                std::array<int,3> sites{i,j,l};
                Spectrum delta{};
                for(int k=1;k<p;++k)for(int d=0;d<3;++d) {
                    auto a=entry(k,sites[d],'0'+(d+direction)%3),b=entry(k,sites[d],'0'+d);
                    for(int t=0;t<2;++t)delta[k-1][t]+=a[t]-b[t];
                }
                check(baseline,delta,[&](){
                    std::string v=s;
                    for(int d=0;d<3;++d)v[sites[d]]='0'+(d+direction)%3;
                    return v;
                });
            }
    }
    for(const auto& s:winners)std::cout<<s<<"\n";
}
