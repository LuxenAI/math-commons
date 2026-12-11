// Sparse Hermitian unitary polynomials over GF(4), up to affine positional changes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Word=std::uint64_t;
static int site(Word x) { return __builtin_ctzll(x); }
static void need(bool ok,const char *why) {if (!ok) throw std::runtime_error(why);}
static Word choose(int n,int k) {
    if (k>n || k<0) return 0;
    Word a=1;
    for (int j=1;j<=k;++j) a=a*(n-j+1)/j;
    return a;
}

struct Census {
    int p,k,cut;
    Word full,anchored=0,without_unique=0,orbits=0,weighted_supports=0;
    Word label_solutions=0, labeled_words=0, successful_supports=0;
    std::array<int,64> inverse{},positions{},digits{};
    std::array<std::vector<int>,32> ending;
    std::array<std::array<int,32>,32> distance{},forward{};
    std::array<unsigned,32> checks{};
    std::vector<int> left,right;
    Word current=0, local_count=0;

    Census(int p,int k,int cut):p(p),k(k),cut(cut),full((Word(1)<<p)-1) {
        need(p>=5&&p<=61&&p%2 && k>=3&&k%2&&k<p&&k<=17 && cut>=0&&cut<k,"arguments");
        for (int d=2;d*d<=p;++d)need(p%d!=0,"period must be prime");
        for (int i=1;i<p;++i)
            for (int j=1;j<p;++j)if (i*j%p==1)inverse[i]=j;
        for (int i=0;i<p;++i)if(i!=1)(i<p/2 ? left:right).push_back(i);
    }
    Word rotate(Word a,int j) const {return ((a<<j)&full)|(a>>(p-j));}
    Word scale(Word a,int d) const {
        Word s=0;
        while(a){int j=site(a);a&=a-1;s|=Word(1)<<(j*d%p);}
        return s;
    }

    void labels(int i) {
        if(i==k) {
            if(!local_count) {
                std::cout<<"unit "<<p<<" "<<k<<" "<<current<<" ";
                for(int j=0;j<k;++j)std::cout<<digits[j];
                std::cout<<"\n";
            }
            ++local_count;
            return;
        }
        constexpr unsigned power[3]={1,2,3};
        for(int d=0;d<(i?3:1);++d) {
            digits[i]=d;
            for(int j=0;j<i;++j) {
                int change=forward[i][j] ? d-digits[j] : digits[j]-d;
                checks[distance[i][j]]^=power[(change+3)%3];
            }
            bool viable=true;
            for(int t:ending[i])if(checks[t]) {viable=false;break;}
            if(viable)labels(i+1);
            for(int j=0;j<i;++j) {
                int change=forward[i][j] ? d-digits[j] : digits[j]-d;
                checks[distance[i][j]]^=power[(change+3)%3];
            }
        }
    }

    void consider(Word a) {
        ++anchored;
        for(int i=1;i<=p/2;++i) {
            Word v=a&rotate(a,i);
            if(v && !(v&(v-1)))return;
        }
        ++without_unique;
        int stabilizer=0;
        for(Word z=a&~Word(1);z;z&=z-1) {
            Word b=scale(a,inverse[site(z)]);
            if(b<a)return;
            stabilizer+=(b==a);
        }
        need(stabilizer && (p-1)%stabilizer==0,"stabilizer");
        ++orbits;
        Word orbit_size=p*(p-1)/stabilizer;
        weighted_supports+=orbit_size;
        std::array<int,32> last;
        last.fill(-1);
        int n=0;
        for(Word z=a;z;z&=z-1)positions[n++]=site(z);
        for(int i=0;i<k;++i)ending[i].clear();
        for(int i=1;i<k;++i)for(int j=0;j<i;++j) {
            int d=positions[i]-positions[j];
            int t=std::min(d,p-d);
            distance[i][j]=t;
            forward[i][j]=(d==t);
            last[t]=i;
        }
        for(int t=1;t<=p/2;++t)if(last[t]>=0)ending[last[t]].push_back(t);
        current=a;local_count=0;
        labels(0);
        if(local_count) {
            ++successful_supports;
            label_solutions+=local_count;
            labeled_words+=3*local_count*orbit_size;
        }
    }

    using Buckets=std::array<std::vector<Word>,64>;
    void half(const std::vector<int>& sites,int end,int n,int residue,Word mask,Buckets& out) const {
        if(!n){out[residue%p].push_back(mask);return;}
        for(int i=n-1;i<end;++i)half(sites,i,n-1,residue+sites[i],mask|(Word(1)<<sites[i]),out);
    }
    void run() {
        Buckets l,r;
        half(left,int(left.size()),cut,0,0,l);
        half(right,int(right.size()),k-1-cut,0,0,r);
        Word countl=0,countr=0;
        for(int s=0;s<p;++s) {
            countl+=l[s].size();countr+=r[s].size();
            for(Word a:l[s])for(Word b:r[p-1-s])consider(a|b|2);
        }
        need(countl==choose(int(left.size()),cut)&&countr==choose(int(right.size()),k-1-cut),
             "half coverage");
        std::cout<<"cut "<<p<<" "<<k<<" "<<cut<<" "<<anchored<<" "<<without_unique<<" "<<orbits
                 <<" "<<weighted_supports<<" "<<successful_supports<<" "<<label_solutions<<" "
                 <<labeled_words<<"\n";
    }
};
int main(int argc,char **argv) {
    try {
        need(argc==4,"use prime odd-weight left-count");
        Census(std::stoi(argv[1]),std::stoi(argv[2]),std::stoi(argv[3])).run();
    } catch(const std::exception &e){std::cerr<<e.what()<<"\n";return 1;}
}
