// Arbitrary fillings of two quartic-invariant deficient sets at period 53.
#define WINDING_LIBRARY
#include "winding-construction.cpp"
#include <map>
#include <set>

int prime=65521;
int residue(std::int64_t x) { int r=int(x%prime); return r<0 ? r+prime : r; }
int inverse(int x) {
    int y=1;
    for(int n=prime-2;n;n>>=1) { if(n&1)y=residue(1LL*y*x);x=residue(1LL*x*x); }
    return y;
}
Mask dilate(Mask a,int u) {
    Mask image=0;
    for(int j=0;j<53;++j) if ((a>>j)&1) image |= Mask(1)<<(j*u%53);
    return image;
}

struct Quarter {
    Search search;
    explicit Quarter(int p=53) : search(p,p/2) {}
    bool audit=false;
    Count raw{},compatible{},tables{},candidates{},exact{},usable{};
    std::vector<Mask> anchors;
    using Mat=std::vector<std::vector<int>>;
    using Slice=std::pair<Mask,Mask>; // positive and negative free-variable bits

    void orientations(Mask a,Mask c) {
        int p=search.p, half=search.half;
        std::vector<std::pair<int,int>> variables;
        for(int row=0;row<2;++row) for(int j=1;j<=half;++j)
            if (!(((row?c:a)>>j)&1)) variables.emplace_back(row,j);
        if(audit)std::reverse(variables.begin(),variables.end());
        const int n=int(variables.size());
        Mat linear(half,std::vector<int>(n));
        for(int k=1;k<=half;++k)for(int i=0;i<n;++i){
            auto [row,j]=variables[i]; Mask anchor=row ? c : a;
            linear[k-1][i]=int((anchor>>((p+k-j)%p))&1)-int((anchor>>((k+j)%p))&1);
        }
        Mat mod=linear;
        for(auto &r:mod)for(int& v:r)v=residue(v);
        std::vector<int> piv,free;
        for(int i=0;i<n;++i) {
            int h=int(piv.size()), k=h;
            while(k<half && !mod[k][i])++k;
            if(k==half) {free.push_back(i);continue;}
            std::swap(mod[k],mod[h]);
            int inv=inverse(mod[h][i]);
            for(int j=i;j<n;++j) mod[h][j]=residue(1LL*mod[h][j]*inv);
            // Earlier free columns can be nonzero in this pivot row.
            for(int j=0;j<i;++j) mod[h][j]=residue(1LL*mod[h][j]*inv);
            for(int t=0;t<half;++t)if(t!=h && mod[t][i]) {
                int factor=mod[t][i];
                for(int j=0;j<n;++j) mod[t][j]=residue(mod[t][j]-1LL*factor*mod[h][j]);
            }
            piv.push_back(i);
        }
        if(piv.size()<2 || free.size()>20) throw std::runtime_error("unsupported rank");
        auto sums=[&](auto&& self,int first,int last,int h,int k,Slice s,auto& callback)->void {
            if(first==last){callback(h,k,s);return;}
            for(int d=-1;d<=1;++d){
                int j=free[first];Slice v=s;
                if(d>0)v.first|=Mask(1)<<j;
                if(d<0)v.second|=Mask(1)<<j;
                self(self,first+1,last,residue(h+d*mod[0][j]),residue(k+d*mod[1][j]),v,callback);
            }
        };
        auto key=[](int h,int k){return (Mask(h)<<32)|k;};
        std::multimap<Mask,Slice> left;
        int mid=int(free.size()/2);
        auto store=[&](int h,int k,Slice s){left.emplace(key(h,k),s);};
        sums(sums,0,mid,0,0,{0,0},store);
        auto checked=[&](int h,int k,Slice t){
            for(int want=-1;want<=1;++want)for(int also=-1;also<=1;++also){
                auto range=left.equal_range(key(residue(want-h),residue(also-k)));
                for(auto it=range.first;it!=range.second;++it){
                    Mask plus=it->second.first|t.first,minus=it->second.second|t.second;
                    if(!(plus|minus)) continue;
                    if(((minus>>low(plus|minus))&1)) continue; // include one global sign
                    ++candidates;
                    for(int l=0;l<int(piv.size());++l) {
                        int sum=0;
                        for(int j:free) sum+=mod[l][j]*(int((plus>>j)&1)-int((minus>>j)&1));
                        sum=residue(-sum);
                        if(sum==1)plus|=Mask(1)<<piv[l];
                        else if(sum==prime-1)minus|=Mask(1)<<piv[l];
                        else if(sum) goto next;
                    }
                    for(auto& equation:linear){
                        int value=0;
                        for(int j=0;j<n;++j) value+=equation[j]*(int((plus>>j)&1)-int((minus>>j)&1));
                        if(value) goto next;
                    }
                    ++exact;
                    {
                        Filling f[2];f[0].anchor=a;f[1].anchor=c;
                        for(int i=0;i<n;++i){
                            auto [row,j]=variables[i];
                            if((plus>>i)&1)f[row].base|=Mask(1)<<j;
                            else if((minus>>i)&1)f[row].base|=Mask(1)<<(p-j);
                            else f[row].free.push_back(j);
                        }
                        for(int nx=search.h-1;nx<=search.h;++nx) {
                            if(nx==search.h-1 && pop(a)==search.h-1)continue;
                            for(int ny=search.h-1;ny<=search.h;++ny) {
                                if(ny==search.h-1 && pop(c)==search.h-1)continue;
                                Filling x=f[0],y=f[1];
                                auto establish=[](Filling& r,int target) {
                                    int remain=target-pop(r.base);
                                    if(remain<0 || ((r.anchor&1) && (remain&1)))return false;
                                    if(remain%2)r.base|=1;
                                    r.chosen=remain/2;
                                    return r.chosen<=int(r.free.size());
                                };
                                if(establish(x,nx)&&establish(y,ny)) {
                                    if(audit)std::cout << "lift " << p << ' ' << a << ' ' << x.base << ' '
                                                       << c << ' ' << y.base << ' ' << nx << ' ' << ny << '\n';
                                    ++usable;search.complete(x,y);
                                }
                            }
                        }
                    }
                next: ;
                }
            }
        };
        sums(sums,mid,int(free.size()),0,0,{0,0},checked);
    }
    void control() {
        const std::string words[2]={"00120211212","00021211221"};
        const int anchor_digit[2]={2,0};
        Mask anchor[2]={};
        for(int r=0;r<2;++r)for(int j=0;j<11;++j)
            if(words[r][(1+j)%11]-'0'==anchor_digit[r])anchor[r] |= Mask(1)<<j;
        orientations(anchor[0],anchor[1]);
        if(!search.counts[9])throw std::logic_error("missing period-11 positive control");
        std::cout<<"control 11 exact="<<search.counts[9]<<"\n";
    }
    void run(int begin=-1,int end=-1) {
        std::vector<Mask> classes;
        Mask seen=1;
        for(int i=1;i<53;++i)if(!((seen>>i)&1)){
            Mask b=dilate(search.lagpair[std::min(i,53-i)],23)|search.lagpair[std::min(i,53-i)];
            seen|=b;classes.push_back(b);
        }
        for(int bits=0;bits<1<<classes.size();++bits)if(__builtin_popcount(bits)==4){
            Mask a=1;
            for(int j=0;j<int(classes.size());++j)if((bits>>j)&1)a|=classes[j];
            anchors.push_back(a);
        }
        if(anchors.size()!=715)throw std::logic_error("quartic classes");
        int ordinal=0;
        for(Mask a:anchors){
            bool canonical=true;
            for(int u=1;u<53;++u) if(dilate(a,u)<a) canonical=false;
            if(!canonical)continue;
            int index=ordinal++;
            if(begin>=0 && (index<begin || index>=end))continue;
            std::array<int,26> budget{}, order{};
            bool possible=true;
            for(int j=0;j<26;++j){
                order[j]=j;
                auto upper=8LL*54*scale*scale/9-search.lower_squared((a>>1)&search.halfmask,17,j);
                if(upper<0){possible=false;break;}
                budget[j]=int(upper);
            }
            auto pair_test=[&](Mask c,Mask cu,int size) {
                ++raw;
                if(!possible)return;
                for(int j:order)if(search.lower_squared(cu,size,j)>budget[j])return;
                ++compatible;
                if(a==c)throw std::logic_error("equal anchors enter the search");
                ++tables;orientations(a,c);
            };
            if(possible)std::sort(order.begin(),order.end(),[&](int i,int j){return budget[i]<budget[j];});
            if(begin<0){
                for(Mask c:anchors)pair_test(c,(c>>1)&search.halfmask,17);
            }else if(possible){
                for(int size:{17,18}){
                    auto visit=[&](auto&& self,int j,int left,Mask v)->void{
                        if(left){for(int t=j;t<=26-left;++t)self(self,t+1,left-1,v|(Mask(1)<<t));return;}
                        pair_test(search.expand(v,size%2),v,size);
                    };
                    visit(visit,0,size/2,0);
                }
            }
        }
        if(ordinal!=55)throw std::logic_error("wrong quartic orbit count");
        std::cout<<"quartic centered="<<raw<<" spectral="<<compatible<<" matrix="<<tables
                 <<" partial="<<candidates<<" integer="<<exact<<" balanced="<<usable;
        for(int i=5;i<=9;++i)std::cout<<' '<<search.counts[i];
        std::cout<<'\n';
    }
};

int main(int argc,char**argv){
    if(argc==1){Quarter().run();return 0;}
    if(argc==2 && std::string(argv[1])=="--control11"){Quarter(11).control();return 0;}
    if((argc==4 || argc==5) && std::string(argv[1])=="--anchors"){
        int begin=std::stoi(argv[2]),end=std::stoi(argv[3]);
        if(begin<0 || end<=begin || end>55)throw std::invalid_argument("invalid anchor range");
        Quarter q;
        if(argc==5){
            if(std::string(argv[4])!="--audit")throw std::invalid_argument("expected --audit");
            prime=32749; q.audit=true;
        }
        q.run(begin,end);return 0;
    }
    throw std::invalid_argument("options: --control11, --anchors FIRST EXCLUSIVE_END");
}
