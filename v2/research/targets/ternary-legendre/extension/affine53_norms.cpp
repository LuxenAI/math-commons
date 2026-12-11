// Compute exact affine-53 energy norms in the allowed range from 13 signed bytes.
// Input: raw 13-byte profiles. Output: 13 profile bytes + 16 little-endian norm bytes.
// The generator supplies the certified archimedean and orbit coverage.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include "prime.hpp"

using U=spectral::U;
using L=spectral::L;
using V=std::array<std::int8_t,13>;
static void need(bool x,const char* why){if(!x)throw std::logic_error(why);}
struct Fast {
    spectral::CRT base;
    std::int32_t w[4][13][13]{};
    Fast(){
        for(int i=0;i<4;++i) for(int k=0,h=1;k<13;++k,h=h*2%53) {
            int t=std::min(h,53-h)-1;
            for(int j=0;j<13;++j)
                w[i][k][j]=base.weights[i][t][j]-base.weights[i][t][j+13];
        }
    }
    template<int i> L residue(const V& v) const {
        constexpr L q=spectral::primes[i];
        L val=1;
        for(int k=0;k<13;++k){
            std::int64_t t=0;
            for(int j=0;j<13;++j)t+=std::int64_t(w[i][k][j])*int(v[j]);
            L x=(t%std::int64_t(q)+q)%q;
            val=(val*((324+q-x*x%q)%q))%q;
        }
        return val;
    }
    U get(const V& v) const {
        L values[]={residue<0>(v),residue<1>(v),residue<2>(v),residue<3>(v)};
        U n=0;
        for(int i=0;i<4;++i){
            L q=spectral::primes[i];
            L digit=(values[i]+q-L(n%q))*base.inverse[i]%q;
            n+=base.product[i]*digit;
        }
        return n;
    }
};
struct Pack { L product=1; std::vector<int> primes; };
static std::vector<Pack> packs(){
    std::vector<Pack> list(1);
    for (int q=317;q<50000;q+=318)if(spectral::prime(q)){
        if(list.back().product>(L(1)<<62)/q)list.emplace_back();
        list.back().product*=q;list.back().primes.push_back(q);
    }
    return list;
}
int main(){
    Fast f; auto groups=packs(); std::array<L,5> stats{};
    std::array<unsigned char,29> out{};
    V v;
    while(true){
        auto count=std::fread(v.data(),1,v.size(),stdin);
        if(!count){need(std::feof(stdin)&&!std::ferror(stdin),"input error");break;}
        need(count==13,"incomplete signed profile");
        int s=0,odd=0;
        for(int x:v){s+=x*x;odd|=x;}
        need(s<=79 && odd%2!=0,"outside odd branch");
        U n=f.get(v); ++stats[0];
        if(stats[0]%100003==1) {
            std::array<std::int8_t,29> d{};
            for(int j=0;j<13;++j){d[j]=2*v[j];d[13+j]=-2*v[j];}
            need(f.base.norm(d)==n,"full-character CRT control");
        }
        if(!n || n>f.base.bound){++stats[1];continue;}
        if(n%12!=7 || n%53!=52){++stats[2];continue;}
        bool bad=false;
        for(const auto& g:groups){
            L rem=n%g.product;
            for(int q:g.primes)if(!(rem%q)){
                U tmp=n/q; int e=1;
                while(!(tmp%q)){tmp/=q;++e;}
                if(e%2){bad=true;break;}
            }
            if(bad)break;
        }
        if(bad){++stats[3];continue;}
        std::copy(v.begin(),v.end(),out.begin());
        for(int j=0;j<16;++j)out[13+j]=static_cast<unsigned char>(n>>(8*j));
        need(std::fwrite(out.data(),1,out.size(),stdout)==29,"write error");
        ++stats[4];
    }
    need(std::fflush(stdout)==0 && stats[0]==stats[1]+stats[2]+stats[3]+stats[4],"bad totals");
    std::cerr<<"energy norms";
    for(auto x:stats)std::cerr<<' '<<x;
    std::cerr<<std::endl;
}
