// Enumerate every color set with the chosen number of cyclic runs, up to translation.
#define WINDING_LIBRARY
#include "winding-construction.cpp"
#include <map>

const int fine_scale = 1<<24;
std::vector<int> fine_cos(int p) {
    switch(p) {
    case 5: return {16777216,5184445,-13573053};
    case 11: return {16777216,14113892,6969507,-2387647,-10986740,-16097621};
    case 17: return {16777216,15644288,12398512,7478249,1548006,-4591303,-10110531,-14264277,-16491552};
    case 53: return {16777216,16659458,16307838,15727292,14925969,13915118,12708930,11324336,9780773,8099909,6305341,4422259,2477098,497165,-1489748,-3455748,-5373237,-7215297,-8956070,-10571120,-12037774,-13335445,-14445915,-15353596,-16045746,-16512649,-16747751};
    case 59: return {16777216,16682170,16398108,15928249,15277916,14454479,13467267,12327465,11047988,9643333,8129415,6523387,4843447,3108629,1338589,-446618,-2226765,-3981681,-5691484,-7336799,-8898986,-10360344,-11704315,-12915671,-13980688,-14887297,-15625228,-16186119,-16563614,-16753438};
    default: throw std::invalid_argument("unsupported length");
    }
}
struct Runs {
    Search base;
    int size, runs;
    std::vector<int> on,off;
    Count anchors{},pass{},symmetric{};
    Mask first{};
    std::vector<int> fine;
    Runs(int p,int weight,int r) : base(p,r),size(weight),runs(r),on(r),off(r),fine(fine_cos(p)) {}
    void visit() {
        Mask s=0;
        int index=0;
        for(int i=0;i<runs;++i){
            s|=((Mask(1)<<on[i])-1)<<index;
            index+=on[i]+off[i];
        }
        if(index!=base.p || pop(s)!=size)throw std::logic_error("run lengths");
        ++anchors;
        // Evaluate the real Fourier polynomial for the squared amplitude.
        std::array<int,29> ac{};
        for(int j=1;j<=base.half;++j)ac[j-1]=2*pop(s&base.rotate(s,j));
        bool border=false;
        for(int k=1;k<=base.half;++k){
            int power=size*scale;
            for(int j=1;j<=base.half;++j) power+=ac[j-1]*base.cosine(k*j);
            // Sum of the off-zero autocorrelation coefficients is size*(size-1).
            if(9LL*(power-size*(size-1))>8LL*(base.p+1)*scale)return;
            border |= 9LL*(power+size*(size-1))>8LL*(base.p+1)*scale;
        }
        if(border) {
            bool uncertain=false;
            for(int k=1;k<=base.half;++k) {
                std::int64_t power=std::int64_t(size)*fine_scale;
                for(int j=1;j<=base.half;++j) {
                    int idx=k*j%base.p;
                    power+=std::int64_t(ac[j-1])*fine[std::min(idx,base.p-idx)];
                }
                if(9*(power-size*(size-1))>8LL*(base.p+1)*fine_scale)return;
                uncertain |= 9*(power+size*(size-1))>8LL*(base.p+1)*fine_scale;
            }
            if(uncertain)throw std::logic_error("unresolved exact Fourier bound");
        }
        ++pass; if(!first)first=s;
        int center=0;
        for(int j=0;j<base.p;++j)if((s>>j)&1)center+=j;
        int shift=0;while((center+shift*size)%base.p)++shift;
        Mask centered=base.rotate(s,shift);
        for(int j=1;j<=base.half;++j)if(((centered>>j)^(centered>>(base.p-j)))&1)return;
        ++symmetric;
    }
    void compose(int at,int remaining,int gap) {
        auto& list=gap?off:on;
        if(at==runs-1) {
            list[at]=remaining;
            if(gap)visit();else compose(0,base.p-size,1);
            return;
        }
        for(int n=1;n<=remaining-(runs-at-1);++n) {
            list[at]=n;compose(at+1,remaining-n,gap);
        }
    }
    void run(){
        compose(0,size,0);
        if(anchors%runs || pass%runs || symmetric%runs)throw std::logic_error("translates");
        std::cout<<"p="<<base.p<<" size="<<size<<" runs="<<runs
                 <<" translation_orbits="<<anchors/runs<<" pass="<<pass/runs
                 <<" symmetric="<<symmetric/runs<<" first="<<first<<"\n";
    }
};
int main(int argc,char**argv){
    if(argc!=3)throw std::invalid_argument("usage: winding-construction-runs PRIME MAX_RUNS");
    int p=std::stoi(argv[1]),end=std::stoi(argv[2]),h=(p+1)/3;
    if(end<1||end>h-1)throw std::invalid_argument("invalid run cap");
    for(int size:{h-1,h})for(int r=1;r<=end;++r)Runs(p,size,r).run();
}
