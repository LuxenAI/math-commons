// Complete centered conjugate-reciprocal census at length 59, with dual replay.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using U=std::uint64_t;
constexpr int p=59,m=29;
constexpr U low=(U{1}<<m)-1,full=(U{1}<<p)-1;
void need(bool ok,const char* name){if(!ok)throw std::runtime_error(name);}
int pc(U w){return __builtin_popcountll(w);}
U reduce(U v){return (v>>(p-1)) ? v^full:v;}
U rot(U x,int j){return reduce(((x<<j)&full)|(x>>(p-j)));}
struct Eval{
    std::array<U,59> col{};
    Eval(){
        U w=0;for(int i=1;i<p;i++)w|=U{1}<<(i*i%p);w=reduce(w);
        U w2=0;for(int j=0;j<p;j++)if((w>>j)&1)w2^=U{1}<<(2*j%p);
        need(reduce(w2)==(w^1) && w>1,"quadratic period");
        for(int j=1;j<=m;j++){
            col[j-1]=rot(1,j)^rot(1,p-j);
            col[m+j-1]=rot(w,j)^rot(w^1,p-j);
        }
        col[2*m]=1;
    }
    U operator()(U w)const{U r=0;for(;w;w&=w-1)r^=col[__builtin_ctzll(w)];return r;}
    std::vector<U> kernel(){
        std::array<U,59> basis{},coeff{};
        std::vector<U> out;
        for(int i=0;i<p;i++){
            U z=col[i],v=U{1}<<i;
            while(z){
                int j=__builtin_ctzll(z);
                if(!basis[j]){basis[j]=z;coeff[j]=v;break;}
                z^=basis[j];v^=coeff[j];
            }
            if(!z){need((*this)(v)==0,"nonkernel vector");out.push_back(v);}
        }
        need(out.size()==30,"rank");
        return out;
    }
};
U action(U w){
    U out=w&(U{1}<<58);
    for(int j=1;j<=m;j++){
        int x=(w>>(j-1))&1,y=(w>>(m+j-1))&1,t=4*j%p;
        if(t>m){t=p-t;x^=y;}
        out|=U(x)<<(t-1);out|=U(y)<<(m+t-1);
    }
    return out;
}
U canonical(U w){
    U v=w,best=w;for(int j=1;j<=m;j++){v=action(v);best=std::min(best,v);}
    need(v==w,"group order");return best;
}
using Counts=std::array<std::array<U,30>,2>;
void report(const char* tag,const Counts& h){
    for(int c=0;c<=1;c++)for(int k=0;k<=m;k++)std::cout<<tag<<" "<<c<<" "<<k<<" "<<h[c][k]<<"\n";
}
void sweep(const std::vector<U>&basis,int cap,bool dual){
    Counts h{};
    std::set<U> reps;
    U w=0,to=U{1}<<basis.size();
    for(U i=0;i<to;i++){
        if(i)w^=basis[__builtin_ctzll(i)];
        int c=w>>58, k=pc((w|(w>>m))&low);
        h[c][k]++;
        if(!dual && w && 2*k+c<=cap)reps.insert(canonical(w));
    }
    report(dual?"dual":"count",h);
    if(!dual){
        Eval ev;Counts rebuilt{};
        for(U v:reps){
            int c=v>>58,k=pc((v|(v>>m))&low);U a=v&low,b=(v>>m)&low;
            need(!ev(v),"residual");
            int orbit=action(v)==v ? 1:m;
            rebuilt[c][k]+=orbit;
            std::cout<<"rep "<<2*k+c<<" "<<c<<" "<<a<<" "<<b<<" "<<orbit<<"\n";
        }
        for(int c=0;c<=1;c++)for(int k=0;k<=m;k++)
            if(2*k+c>0 && 2*k+c<=cap)need(h[c][k]==rebuilt[c][k],"orbit coverage");
    }
}
int main(int argc,char**argv){
    try{
        if(argc==3 && std::string(argv[1])=="--dual"){
            std::ifstream f(argv[2]);std::vector<U> rows;U x;
            while(f>>x){need((x&~full)==0,"row exceeds 59 bits");rows.push_back(x);}
            need(f.eof() && rows.size()==29,"29 dual rows required");
            sweep(rows,0,true);
        }else{
            need(argc==1||argc==2,"use a listing cap or --dual CHECKS");
            int cap=argc==2?std::stoi(argv[1]):21;
            need(cap>=0 && cap<=59,"cap outside code length");
            Eval ev;sweep(ev.kernel(),cap,false);
        }
    }catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
}
