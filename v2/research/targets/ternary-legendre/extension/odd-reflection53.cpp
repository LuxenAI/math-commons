// Spectral filter for a reflection-centered color with 1--4 split pairs.
#define main odd_two_frozen_main
#include "odd-two53.cpp"
#undef main
#include <cmath>
#include <limits>

namespace separated {
constexpr int p=53;
constexpr int modes=26;
constexpr int max_sides=8;
struct Frequency {
    int index=0;
    I fixed=0;
    I limits[max_sides]{};
    I hardest=0;
    I add[18]{};
};
struct Totals {Mask anchors=0,balanced=0,orientations=0,passing=0;};
I sqrt_floor(I v) {
    if(v<0)return -1;
    I x=I(std::sqrt(double(v)));
    while((x+1)*(x+1)<=v)++x;
    while(x*x>v)--x;
    return x;
}
struct Solver {
    Search roots;
    int w,r;
    Totals stats{};
    Solver(int weight_a,int splits):roots(p,weight_a,0,0,false,false),w(weight_a),r(splits){}
    void visit(Mask a,Mask split,int t) {
        check(weight(a)==w && !(a&split) && weight(split)==2*r && t>=2 && t<=26,"bad fixed sets");
        std::vector<int> singles,whole;
        std::vector<Mask> whole_masks;
        for(int j=1;j<=26;++j){
            Mask pair=(Mask(1)<<j)|(Mask(1)<<(p-j));
            check((a&pair)==0 || (a&pair)==pair,"invalid anchor reflection");
            check((split&pair)==0 || (split&pair)==pair,"invalid split reflection");
            if(split&pair)singles.push_back(j);
            else if(!(a&pair)){whole.push_back(j);whole_masks.push_back(pair);}
        }
        int center=r%2, choose=(18-r-center)/2, n=int(whole.size());
        check(int(singles.size())==r && !(center && (a&1)) && choose>=0 && choose<=n,"invalid assignment");
        Mask sig=0;
        for(Mask v=a;v;v&=v-1)sig^=roots.rotate(split,low(v));
        check(sig==(Mask(2)|(Mask(1)<<52)|(Mask(1)<<t)|(Mask(1)<<(53-t))),"syndrome disagrees");
        ++stats.anchors;
        int nsides=1<<(r-1);
        Mask side_word[max_sides]{};
        for(int i=0;i<nsides;++i){
            side_word[i]=Mask(center)|(Mask(1)<<singles[0]);
            for(int j=1;j<r;++j)side_word[i]|=Mask(1)<<((i>>(j-1)&1)?singles[j]:p-singles[j]);
        }
        I error=9*p*(2*n+2*r+2*w);
        I cut=(12*S+error)*(12*S+error);
        std::array<Frequency,modes> tests;
        for(int k=1;k<=26;++k){
            auto& mode=tests[k-1];
            mode.index=k;
            mode.fixed=(a&1)?0:(center?S:-S);
            for(int j=0;j<n;++j){
                I cosine=roots.roots[(3*k*whole[j])%159].x;
                mode.fixed-=2*cosine;
                mode.add[j]=4*cosine;
            }
            I ac=0;
            for(Mask v=a;v;v&=v-1){
                int z=3*k*low(v);
                ac+=roots.roots[(z+53)%159].y-roots.roots[(z+106)%159].y;
            }
            mode.hardest=std::numeric_limits<I>::min();
            for(int i=0;i<nsides;++i){
                I y=0;
                for(int j=0;j<r;++j){
                    bool positive=bool(side_word[i]&(Mask(1)<<singles[j]));
                    I sine=roots.roots[(3*k*singles[j])%159].y;
                    y+=positive?2*sine:-2*sine;
                }
                I h=std::abs(ac)+std::abs(y);
                mode.limits[i]=sqrt_floor(cut-h*h);
                mode.hardest=std::max(mode.hardest,mode.limits[i]);
            }
        }
        std::sort(tests.begin(),tests.end(),[](const Frequency& a,const Frequency& b){return a.hardest<b.hardest;});
        Mask next=(Mask(1)<<choose)-1;
        for(;next<(Mask(1)<<n);){
            stats.balanced+=2*nsides;
            stats.orientations+=nsides;
            unsigned active=(1u<<nsides)-1;
            for(const auto& mode:tests){
                if(!active)break;
                I x=mode.fixed;
                for(Mask v=next;v;v&=v-1)x+=mode.add[low(v)];
                I z=std::abs(x);
                if(z>mode.hardest){active=0;break;}
                for(unsigned v=active;v;v&=v-1){
                    int i=__builtin_ctz(v);
                    if(z>mode.limits[i])active^=1u<<i;
                }
            }
            if(active){
                Mask both=0;
                for(Mask v=next;v;v&=v-1)both|=whole_masks[low(v)];
                for(unsigned v=active;v;v&=v-1){
                    int i=__builtin_ctz(v);
                    Mask b=both|side_word[i];
                    ++stats.passing;
                    std::cout<<"word "<<(w==18?(roots.ring^a^b):a)<<' '<<(w==18?a:b)<<" 1 "<<t<<'\n';
                }
            }
            if(!next)break;
            Mask l=next&-next,y=next+l;next=y|(((y^next)>>2)/l);
        }
    }
};
}
int main(int argc,char**argv){
    try{
        check(argc==3,"usage: odd-reflection53 ANCHOR_WEIGHT SPLITS < assignments");
        int w=std::stoi(argv[1]),r=std::stoi(argv[2]);
        check((w==17 || w==18) && r>=1 && r<=4,"unsupported subclass");
        separated::Solver solve(w,r);
        Mask a,split;int t;
        while(std::cin>>a>>split>>t)solve.visit(a,split,t);
        check(std::cin.eof(),"malformed assignment");
        auto s=solve.stats;
        std::cerr<<"anchors "<<s.anchors<<" balanced "<<s.balanced<<" orientation_representatives "<<s.orientations
                 <<" PSD_candidates "<<s.passing<<'\n';
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
