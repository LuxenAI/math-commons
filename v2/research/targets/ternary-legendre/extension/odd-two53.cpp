// Enumerate words with two odd winding lags and two individually reflected colors.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using Mask=std::uint64_t;
using I=std::int64_t;
constexpr I S=1<<24;
int weight(Mask x){return __builtin_popcountll(x);}
int low(Mask x){return __builtin_ctzll(x);}
int deg(Mask x){return 63-__builtin_clzll(x);}
void check(bool ok,const char* msg){if(!ok)throw std::runtime_error(msg);}
struct Point {I x=0,y=0;};
Point operator+(Point a,Point b){return {a.x+b.x,a.y+b.y};}
Point operator-(Point a,Point b){return {a.x-b.x,a.y-b.y};}
I nearest(I x){return x<0?-((-x+S/2)/S):(x+S/2)/S;}
struct Search {
    int p, h, w, start, stop;
    Mask ring;
    I upper;
    Point roots[159], ka[53][53],kb[53][53];
    bool emit, all_rows;
    unsigned long long anchors=0,trials=0,disjoint=0,balanced=0,passing=0;
    Search(int prime,int weight_a,int lo,int hi,bool show,bool all):p(prime),h((p+1)/3),w(weight_a),
            start(lo),stop(hi),ring((Mask(1)<<p)-1),emit(show),all_rows(all) {
        std::map<int,Point> first={{5,{15326749,6823909}},{11,{16474030,3175109}},
                                  {17,{16650053,2061723}},{53,{16764118,662811}}};
        check(first.count(p) && (w==h || w==h-1),"unsupported period or anchor weight");
        check(start>=0 && stop>=start,"invalid anchor range");
        auto z=first.at(p);
        roots[0]={S,0};
        for(int j=1;j<3*p;++j){
            auto r=roots[j-1];
            roots[j]={nearest(r.x*z.x-r.y*z.y), nearest(r.x*z.y+r.y*z.x)};
        }
        int a=(w==h?1:0), b=(w==h?2:1), g=3-a-b;
        for(int k=1;k<p;++k)for(int j=0;j<p;++j) {
            auto delta=[&](int v){return roots[(3*k*j+p*v)%(3*p)]-roots[(3*k*j+p*g)%(3*p)];};
            ka[k][j]=delta(a);kb[k][j]=delta(b);
        }
        // Euclidean error per approximate root is at most 3*3p grid units.
        I err=18*p*(w+h), ceiling=1;
        while(ceiling*ceiling<2*(p+1))++ceiling;
        upper=2*(p+1)*S*S+2*S*ceiling*err+err*err;
    }
    Mask rotate(Mask v,int k)const{return k==0?v:((v<<k)&ring)|(v>>(p-k));}
    Mask inverse(Mask x)const{
        Mask a=x,b=ring+2,s=1,t=0; // ring+2 = Z^p + 1
        while(a!=1){
            if(a==0)return 0;
            int d=deg(a)-deg(b);
            if(d<0){std::swap(a,b);std::swap(s,t);d=-d;}
            a^=b<<d;s^=rotate(t,d%p);
        }
        return s;
    }
    bool ceiling(Mask b,const Point* from_a)const{
        for(int r=1;r<p;++r){
            int k=(r%2?r/2+1:p-r/2);
            Point z=from_a[k];
            for(Mask v=b;v;v&=v-1)z=z+kb[k][low(v)];
            if(z.x*z.x+z.y*z.y>upper)return false;
        }
        return true;
    }
    void visit(Mask a){
        ++anchors;
        Mask q=inverse(a^rotate(a,p-1)^ring);
        if(!q)return;  // A has a primitive zero, while every two-lag syndrome is a primitive unit.
        Mask terms[27]={};
        for(int t=1;t<=p/2;++t)terms[t]=rotate(q,t)^rotate(q,p-t);
        Point sums[53]{};
        bool ready=false;
        for(int t=1;t<=p/2;++t)for(int u=t+1;u<=p/2;++u){
            ++trials;
            Mask b=terms[t]^terms[u];
            if(a&b)continue;
            ++disjoint;
            if(weight(b)!=h)continue;
            ++balanced;
            if(all_rows)std::cout<<"balanced "<<(w==h?(ring^a^b):a)<<' '<<(w==h?a:b)<<' '<<t<<' '<<u<<'\n';
            if(!ready){
                for(int k=1;k<p;++k)for(Mask v=a;v;v&=v-1)sums[k]=sums[k]+ka[k][low(v)];
                ready=true;
            }
            if(!ceiling(b,sums))continue;
            ++passing;
            if(emit)std::cout<<"word "<<(w==h?(ring^a^b):a)<<' '<<(w==h?a:b)<<' '<<t<<' '<<u<<'\n';
        }
    }
    void near(Mask a,Mask split,int t){
        check(p==53 && weight(a)==w && !(a&split) && t>=2 && t<=26,"bad near-reflection input");
        std::vector<Mask> single,whole;
        for(int j=1;j<=p/2;++j){
            Mask plus=Mask(1)<<j, minus=Mask(1)<<(p-j), pair=plus|minus;
            check((a&pair)==0 || (a&pair)==pair,"anchor lacks reflection");
            check((split&pair)==0 || (split&pair)==pair,"asymmetric split mask");
            if(a&pair)continue;
            if(split&pair)single.push_back(plus);
            else whole.push_back(pair);
        }
        int r=int(single.size()), center=r%2, choose=(h-r-center)/2;
        check((r==1 || r==2) && !(center && (a&1)) && choose>=0 && choose<=int(whole.size()),
              "infeasible split size");
        Mask verify=0;
        for(Mask v=a;v;v&=v-1)verify^=rotate(split,low(v));
        check(verify==(Mask(2)|(Mask(1)<<(p-1))|(Mask(1)<<t)|(Mask(1)<<(p-t))),
              "incorrect odd-lag signature");
        ++anchors;
        Point sums[53]{};
        for(int k=1;k<p;++k)for(Mask v=a;v;v&=v-1)sums[k]=sums[k]+ka[k][low(v)];
        std::vector<Mask> split_masks(1u<<r,Mask(center));
        for(unsigned sides=0;sides<split_masks.size();++sides)
            for(int j=0;j<r;++j)split_masks[sides]|=(sides>>j&1)?single[j]:Mask(1)<<(p-low(single[j]));
        Mask next=(Mask(1)<<choose)-1;
        while(next<(Mask(1)<<whole.size())){
            Mask together=0;
            for(Mask v=next;v;v&=v-1)together|=whole[low(v)];
            for(Mask selected:split_masks){
                Mask b=together|selected;
                ++balanced;
                if(ceiling(b,sums)){
                    ++passing;
                    std::cout<<"word "<<(w==h?(ring^a^b):a)<<' '<<(w==h?a:b)<<" 1 "<<t<<'\n';
                }
            }
            if(!next)break;
            Mask l=next&-next, y=next+l;
            next=y|(((y^next)>>2)/l);
        }
    }
    void run(){
        int m=p/2, n=w/2,rank=0;
        Mask limit=Mask(1)<<m, next=(Mask(1)<<n)-1;
        Mask total=1;
        for(int j=1;j<=n;++j)total=total*(m+1-j)/j;
        check(Mask(stop)<=total,"stop exceeds anchor population");
        for(;next<limit && rank<stop;++rank) {
            if(rank>=start){
                Mask a=w%2;
                for(Mask v=next;v;v&=v-1){
                    int j=low(v)+1;
                    a|=Mask(1)<<j|Mask(1)<<(p-j);
                }
                visit(a);
            }
            if(!next)break;
            Mask l=next&-next, y=next+l;
            next=y|(((y^next)>>2)/l);
        }
        std::cerr<<"p "<<p<<" weight "<<w<<" anchors "<<anchors<<" trials "<<trials<<" disjoint "<<disjoint
                 <<" balanced "<<balanced<<" PSD_candidates "<<passing<<'\n';
    }
};
int main(int argc,char** argv) {
    try{
        if(argc==3 && std::string(argv[1])=="--near"){
            int w=std::stoi(argv[2]); Search s(53,w,0,0,true,false);
            Mask a,split;int t;
            while(std::cin>>a>>split>>t)s.near(a,split,t);
            check(std::cin.eof(),"bad near-reflection input");
            std::cerr<<"near weight "<<w<<" anchors "<<s.anchors<<" balanced "<<s.balanced
                     <<" PSD_candidates "<<s.passing<<'\n';
            return 0;
        }
        std::string opt=argc==6?argv[5]:"";
        check(argc==5 || (argc==6 && (opt=="--show" || opt=="--balanced")),
              "usage: odd-two53 PERIOD ANCHOR_WEIGHT FIRST STOP [--show | --balanced]");
        auto now=std::chrono::steady_clock::now();
        int p=std::stoi(argv[1]), w=std::stoi(argv[2]);
        check(p==5 || p==11 || p==17 || p==53,"invalid prime");
        Search s(p,w,std::stoi(argv[3]),std::stoi(argv[4]),opt=="--show",opt=="--balanced");
        s.run();
        std::cerr<<"elapsed "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-now).count()<<'\n';
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
