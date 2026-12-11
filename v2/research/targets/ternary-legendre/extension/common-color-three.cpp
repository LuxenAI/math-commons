// Three additional agreements when the two words share an entire color class.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using U=std::uint64_t;
static U bit(int i){return U(1)<<i;}
static int wt(U x){return __builtin_popcountll(x);}
static void require(bool b,const char* s){if(!b)throw std::runtime_error(s);}
struct Eq {U lhs=0;int rhs=0;};
struct Search {
    int p,h,half,t;
    U ring,c,wplus,wminus;
    std::array<int,31> ww{},target{};
    std::array<std::array<int,3>,60> directed{};
    std::array<U,30> generators{};
    U tested=0,weighted=0,integer=0,consistent=0,signs=0,balanced=0,hits=0;
    bool plant;
    Search(int n,int v,bool positive):p(n),h((n+1)/3),half(n/2),t(v),ring(bit(n)-1),
        c(bit(0)|bit(1)|bit(v)),wplus(bit(1)|bit(v)),wminus(1),plant(positive) {
        require((p==11||p==53||p==59) && t>1 && t<p,"period or relative position");
        U seen=0;int x=1;
        do {seen|=bit(x);x=2*x%p;}while(x!=1);
        require(wt(seen)==p-1,"primitive binary root");
        for(int j=1;j<=half;++j){
            generators[j-1]=rot(c,j)^rot(c,p-j);
            ww[j]=norm(c,wminus,j);
            target[j]=h-1;
        }
        if(plant){
            require(p==11 && t==p-1,"planted control requires 11 and -1");
            U e=bit(2)|bit(3)|bit(8)|bit(9);
            U s=ring^e^c, d=bit(5)|bit(6);
            for(int j=1;j<=half;++j)target[j]=3*wt(e&rot(e,j))+ww[j]+norm(s,d,j);
            for(int j=1;j<p;++j)directed[j]=profile(e,wplus|(s^d),wplus|d,j);
        }else for(int j=1;j<p;++j)directed[j]={2*h-2,2*h,2*h};
    }
    U rot(U x,int j)const{return ((x<<j)&ring)|(x>>(p-j));}
    U reverse(U m)const{
#if defined(__has_builtin)
#if __has_builtin(__builtin_bitreverse64)
        return rot(__builtin_bitreverse64(m)>>(64-p),1);
#endif
#endif
        U r=m&1;
        for(m&=~U(1);m;m&=m-1)r|=bit(p-__builtin_ctzll(m));
        return r;
    }
    int norm(U support,U neg,int j)const{
        U plus=support^neg;
        return wt(support&rot(support,j))-2*(wt(plus&rot(neg,j))+wt(neg&rot(plus,j)));
    }
    std::array<int,3> profile(U e,U a,U b,int j)const{
        std::array<int,3> out{};
        for(U y:{a,b}){
            std::array<U,3> parts={e,y,ring^e^y};
            for(int d=0;d<3;++d)for(int i=0;i<3;++i)out[d]+=wt(rot(parts[i],j)&parts[(i+d)%3]);
        }
        return out;
    }
    static bool insert(std::array<Eq,60>& basis,U lhs,int rhs){
        while(lhs){
            int i=__builtin_ctzll(lhs);
            if(!basis[i].lhs){basis[i]={lhs,rhs};return true;}
            rhs^=basis[i].rhs;lhs^=basis[i].lhs;
        }
        return rhs==0;
    }
    void orientations(U e){
        U s=ring^e^c;
        std::array<Eq,60> basis{};
        // Interchanging the two rows negates the signed changes.
        if(!insert(basis,s&-s,0)||!insert(basis,s,(h-2)%2))return;
        for(int j=1;j<=half;++j){
            int rhs=3*wt(e&rot(e,j))+ww[j]+wt(s&rot(s,j))-target[j];
            if(rhs%2)return;
            if(!insert(basis,s&(rot(s,j)^rot(s,p-j)),(rhs/2)&1))return;
        }
        ++consistent;
        U free=s;
        for(int i=0;i<p;++i)if(basis[i].lhs)free^=bit(i);
        U d=free;
        for(;;){
            U f=d;
            for(int i=p-1;i>=0;--i)if(basis[i].lhs && (__builtin_parityll(basis[i].lhs&f)^basis[i].rhs))f|=bit(i);
            ++signs;
            if(wt(f)==h-2){
                ++balanced;
                bool ok=true;
                for(int j=1;j<=half && ok;++j)ok=3*wt(e&rot(e,j))+ww[j]+norm(s,f,j)==target[j];
                if(ok){
                    U x=wplus|(s^f),y=wplus|f;
                    for(int j=1;j<p;++j)require(profile(e,x,y,j)==directed[j],"physical pair contradiction");
                    ++hits;std::cout<<"pair "<<e<<' '<<x<<' '<<y<<'\n';
                }
            }
            if(!d)break;
            d=(d-1)&free;
        }
    }
    U image(U m)const{
        U r=0;
        for(;m;m&=m-1)r^=generators[__builtin_ctzll(m)];
        return r;
    }
    void run(){
        std::array<Eq,60> support{};
        for(int i:{0,1,t}){
            U lhs=0;
            for(int j=0;j<half;++j)if(generators[j]&bit(i))lhs|=bit(j);
            require(insert(support,lhs,0),"inconsistent homogeneous support");
        }
        std::vector<U> updates;
        for(int j=0;j<half;++j)if(!support[j].lhs){
            U v=bit(j);
            for(int i=half-1;i>=0;--i)if(support[i].lhs&&__builtin_parityll(support[i].lhs&v))v|=bit(i);
            updates.push_back(image(v));
        }
        U e=0,total=bit(updates.size());
        for(U i=0;i<total;++i){
            ++tested;
            if(wt(e)==h){
                require(!(e&c),"support overlap");++weighted;
                U a=rot(e,p-1),b=rot(e,p-t);
                // E(s+1)+E(s+t)-E(s) has known symmetric parity. Its -1 and 2
                // level sets determine whether its whole integer sequence is symmetric.
                U low=e&~(a|b),high=(ring^e)&a&b;
                if(reverse(low)==low && reverse(high)==high){++integer;orientations(e);}
            }
            if(i+1<total)e^=updates[__builtin_ctzll(i+1)];
        }
        std::cout<<"complete "<<p<<' '<<t<<' '<<updates.size()<<' '<<tested<<' '<<weighted<<' '
                 <<integer<<' '<<consistent<<' '<<signs<<' '<<balanced<<' '<<hits<<'\n';
    }
};
int main(int argc,char**argv){
    try{
        require(argc==3 || (argc==4 && std::string(argv[3])=="--plant"),"use PERIOD T [--plant]");
        Search(std::stoi(argv[1]),std::stoi(argv[2]),argc==4).run();
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
