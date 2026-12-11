// Complete search of an assigned zero-slack two-anchor run split. C++17.
#define WINDING_LIBRARY
#include "winding-construction.cpp"


namespace equality {
#ifdef RUN_EQUALITY_SECOND_FIELD
constexpr int prime=32003;
#else
constexpr int prime=32749;
#endif
static_assert(prime<32768,"signed modular products must fit int32");
int mod(int x) { x%=prime;return x<0?x+prime:x; }
int inverse(int x) {
    int y=1;
    for(int j=prime-2;j;j>>=1) { if(j&1)y=mod(y*x);x=mod(x*x); }
    return y;
}
struct Anchor { Mask bits;std::array<int,29> power{}; };
struct Geometry {
    Search &base;
    int size,runs;
    std::vector<int> on,off;
    std::vector<Anchor> anchors;
    Count raw=0;
    bool mirror;
    std::array<std::array<int,30>,30> cosines{};
    Geometry(Search& b,int weight,int r,bool fold=false)
        : base(b),size(weight),runs(r),on(r),off(r),mirror(fold) {
        for(int k=1;k<=base.half;++k)for(int j=1;j<=base.half;++j)cosines[k][j]=base.cosine(k*j);
    }
    bool keep_mirror(Mask a) const {
        Mask reflected=0;
        for(int j=0;j<base.p;++j)if((a>>j)&1)reflected|=Mask(1)<<((base.p-j)%base.p);
        Mask v=a,w=reflected;
        for(int j=1;j<base.p;++j){
            a=((a<<1)&base.full)|(a>>(base.p-1));
            reflected=((reflected<<1)&base.full)|(reflected>>(base.p-1));
            v=std::min(v,a);w=std::min(w,reflected);
        }
        return v<=w;
    }
    void visit() {
        // Start at the least cyclic tuple of occupied and empty run lengths.
        for(int j=1;j<runs;++j)for(int i=0;i<runs;++i) {
            auto a=std::make_pair(on[i],off[i]),b=std::make_pair(on[(i+j)%runs],off[(i+j)%runs]);
            if(a>b)return;
            if(a<b)break;
        }
        Anchor z{};int start=0;
        for(int i=0;i<runs;++i){z.bits|=((Mask(1)<<on[i])-1)<<start;start+=on[i]+off[i];}
        ++raw;std::array<int,30> ac{};
        for(int j=1;j<=base.half;++j)ac[j]=2*pop(z.bits&base.rotate(z.bits,j));
        for(int k=1;k<=base.half;++k) {
            int v=size*scale-size*(size-1);
            for(int j=1;j<=base.half;++j)v+=ac[j]*cosines[k][j];
            if(9LL*v>8LL*(base.p+1)*scale)return;
            z.power[k-1]=v;
        }
        if(!mirror||keep_mirror(z.bits))anchors.push_back(z);
    }
    void compose(int at,int remaining,bool gap) {
        auto& vec=gap?off:on;
        if(at==runs-1) {
            vec[at]=remaining;
            if(gap)visit();else compose(0,base.p-size,true);
            return;
        }
        for(int v=2;v<=remaining-2*(runs-at-1);++v){vec[at]=v;compose(at+1,remaining-v,gap);}
    }
};
struct Counts { Count joint{},systems{},binary{},physical{},solutions{};int maxfree{}; };
struct Variables {
    Mask initial{};
    std::vector<Mask> toggles;
    explicit Variables(Mask a,int p) {
        // A geometry starts at an occupied run and ends with a gap.
        for(int i=0;i<p;){
            if((a>>i)&1){++i;continue;}
            int end=i+1;while(end<p&&!((a>>end)&1))++end;
            int len=end-i;if(len<2)throw std::logic_error("singleton gap");
            if(len<=3){
                toggles.push_back(((Mask(1)<<len)-1)<<i);
                initial|=Mask(1)<<(i+1);
            } else {
                toggles.push_back(Mask(3)<<i);initial|=Mask(1)<<(i+1);
                for(int j=i+2;j<end-2;++j)toggles.push_back(Mask(1)<<j);
                toggles.push_back(Mask(3)<<(end-2));initial|=Mask(1)<<(end-1);
            }
            i=end;
        }
    }
};
struct Matrix {
    Search &s;
    const Mask a,c;
    Variables x,y;
    int wx,wy,n,m;
    std::vector<std::vector<int>> v;
    std::vector<int> piv,free;
    Counts& tally;
    Matrix(Search& base,Mask A,Mask C,int b,int f,Counts& t)
        : s(base),a(A),c(C),x(a,s.p),y(c,s.p),wx(b),wy(f),
          n(int(x.toggles.size()+y.toggles.size())),m(s.half+2),v(m,std::vector<int>(n+1)),tally(t) {
        for(int row=0;row<2;++row){
            auto& u=row?y:x;int off=row?int(x.toggles.size()):0;
            for(int i=0;i<=s.half;++i) {
                auto value=[&](Mask z){
                    if(!i)return pop(z);
                    Mask anchor=row?c:a;
                    return pop(z&s.rotate(anchor,i))-pop(z&s.rotate(anchor,-i));
                };
                int id=i?i-1:s.half+row,baseline=value(u.initial);
                v[id][n]=mod(v[id][n]-baseline+(i?0:row?wy:wx));
                for(size_t j=0;j<u.toggles.size();++j)v[id][off+j]=mod(value(u.initial^u.toggles[j])-baseline);
            }
        }
    }
    bool reduce(){
        int row=0;
        for(int col=0;col<n;++col) {
            int found=row;while(found<m&&!v[found][col])++found;
            if(found==m){free.push_back(col);continue;}
            std::swap(v[found],v[row]);int inv=inverse(v[row][col]);
            for(int j=0;j<=n;++j)v[row][j]=mod(v[row][j]*inv);
            for(int i=0;i<m;++i)if(i!=row&&v[i][col]) {
                int u=v[i][col];for(int j=0;j<=n;++j)v[i][j]=mod(v[i][j]-u*v[row][j]);
            }
            piv.push_back(col);++row;
        }
        for(int j=row;j<m;++j)if(v[j][n])return false;
        return true;
    }
    void physical(Mask f) {
        Mask b=x.initial,d=y.initial;
        for(int i=0;i<n;++i) {
            int bit;
            auto it=std::lower_bound(piv.begin(),piv.end(),i);
            if(it!=piv.end()&&*it==i) {
                int ri=int(it-piv.begin()),v0=v[ri][n];
                for(Mask u=f;u;u&=u-1)v0-=v[ri][free[low(u)]];
                bit=mod(v0);if(bit>1)return;
            }else bit=(f>>(std::lower_bound(free.begin(),free.end(),i)-free.begin()))&1;
            if(bit) {
                if(i<int(x.toggles.size()))b^=x.toggles[i];
                else d^=y.toggles[i-x.toggles.size()];
            }
        }
        ++tally.binary;
        if(pop(b)!=wx||pop(d)!=wy)throw std::logic_error("binary mass");
        for(int j=1;j<=s.half;++j){
            int skew=pop(b&s.rotate(a,j))-pop(b&s.rotate(a,-j))+pop(d&s.rotate(c,j))-pop(d&s.rotate(c,-j));
            if(skew)throw std::logic_error("binary winding");
        }
        auto triple=[&](Mask w){return w&s.rotate(w,1)&s.rotate(w,2);};
        if(triple(b)||triple(d)||triple(s.full^a^b)||triple(s.full^c^d))return;
        ++tally.physical;
        if(tally.physical<=8)std::cout<<"physical "<<s.digits(a,b)<<" "<<s.digits(c,d)<<"\n";
        for(int j=1;j<=s.half;++j)if(s.agreements(a,b,j)+s.agreements(c,d,j)!=2*s.h-2)return;
        ++tally.solutions;std::cout<<"pair "<<s.digits(a,b)<<" "<<s.digits(c,d)<<"\n";
    }
    void solve() {
        if(!reduce())return;
        int dim=int(free.size()),l=dim/2,r=dim-l;
        tally.maxfree=std::max(tally.maxfree,dim);
        if(dim>36||piv.size()<2)throw std::runtime_error("unsupported matrix shape");
        std::vector<std::pair<int,int>> dense;
        for(size_t i=0;i<piv.size();++i) {
            int left=0,right=0;
            for(int h=0;h<dim;++h)if(v[i][free[h]])(h<l?left:right)++;
            dense.emplace_back(-left*right,int(i));
        }
        std::sort(dense.begin(),dense.end());int ri=dense[0].second,rj=dense[1].second;
        auto sums=[&](int start,int span,int row){
            std::vector<int> sum(1<<span);
            for(int i=1;i<int(sum.size());++i)sum[i]=mod(sum[i&(i-1)]+v[row][free[start+low(i)]]);
            return sum;
        };
        auto li=sums(0,l,ri),lj=sums(0,l,rj),hi=sums(l,r,ri),hj=sums(l,r,rj);
        // Open-address sparse lists; every left preimage, including collisions, is retained.
        int total=1<<l,len=4*total;
        std::vector<int> head(len,-1),next(total);
        auto bucket=[&](int z,int w){return int(((uint32_t(z)*2654435761u)^(uint32_t(w)*2246822519u))&(len-1));};
        for(int h=0;h<total;h++){
            int k=bucket(li[h],lj[h]);next[h]=head[k];head[k]=h;
        }
        for(int h=0;h<1<<r;++h)for(int bi=0;bi<=1;++bi)for(int bj=0;bj<=1;++bj){
            int u=mod(v[ri][n]-hi[h]-bi),w=mod(v[rj][n]-hj[h]-bj);
            for(int t=head[bucket(u,w)];t!=-1;t=next[t])
                if(li[t]==u&&lj[t]==w)physical((Mask(h)<<l)|t);
        }
    }
};
}
int main(int argc,char**argv) {
    using namespace equality;
    if(argc!=5&&argc!=7)throw std::invalid_argument("usage: run-equality prime size first_runs second_runs [start stop]");
    int p=std::stoi(argv[1]),s=std::stoi(argv[2]),r=std::stoi(argv[3]),z=std::stoi(argv[4]);
    Search search(p,p/2);int h=search.h;
    if((s!=h&&s!=h-1)||6*(r+z)!=4*s+4||r<1||z<1||s<2*std::max(r,z))
        throw std::invalid_argument("need two equal-sized zero-slack supports");
    Geometry one(search,s,r),two(search,s,z);one.compose(0,s,false);two.compose(0,s,false);
    int start=argc==7?std::stoi(argv[5]):0,stop=argc==7?std::stoi(argv[6]):int(one.anchors.size());
    if(start<0||start>stop||stop>int(one.anchors.size()))throw std::invalid_argument("bad anchor slice");
    Counts totals;
    for(int i=start;i<stop;++i)for(const auto& c:two.anchors){
        const auto& a=one.anchors[i];bool pass=true;
        for(int k=0;k<p/2&&pass;++k)pass=9LL*(a.power[k]+c.power[k])<=8LL*(p+1)*scale;
        if(!pass)continue;
        ++totals.joint;
        for(int out=0;out<(s==h?2:1);++out){
            ++totals.systems;Matrix m(search,a.bits,c.bits,s==h?h-1:h,s==h?h-1+out:h,totals);m.solve();
        }
    }
    std::cout<<"p "<<p<<" size "<<s<<" runs "<<r<<" "<<z<<" interval "<<start<<" "<<stop
             <<" masks "<<one.raw<<" "<<one.anchors.size()<<" "<<two.raw<<" "<<two.anchors.size()
             <<" joint "<<totals.joint<<" systems "<<totals.systems<<" maxfree "<<totals.maxfree
             <<" binary "<<totals.binary<<" physical "<<totals.physical<<" pairs "<<totals.solutions<<"\n";
    return 0;
}
