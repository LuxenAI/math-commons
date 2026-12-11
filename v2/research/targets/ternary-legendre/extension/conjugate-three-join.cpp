// Meet in the middle on the first four agreement equations and all winding equations.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint64_t;
using Masks = std::array<Word, 3>;

static int count(Word a) { return __builtin_popcountll(a); }
static void require(bool ok, const char *message) {
    if (!ok) throw std::runtime_error(message);
}

struct Entry {
    Word zero, one, key;
    unsigned prev;
};

struct Options {
    int size = 0;
    int value[9]{};
    void add(int t) { value[size++] = t; }
};

struct Join {
    int p, m, h, id, cut, shard, parts;
    Word full;
    int target[3]{}, goal[31]{};
    Masks edits{}, after{}, mask_xor{}, pair_bits[31][9]{};
    int constant[31]{}, term[31][31][9]{};
    Options to_left[31][9][9]{}, to_right[31][9][9]{};
    bool start[9][9]{}, end[9][9]{};
    Word bridges = 0, considered = 0, prefix_count = 0, suffix_count = 0;
    Word winding = 0, balanced = 0, joined = 0, hits = 0;
    Word nleft = 0, nright = 0;
    std::array<std::array<Word, 64>,64> comp{};
    int needed[2]{}, agree_target[5]{};
    std::vector<Entry> entries;
    std::vector<unsigned> head;
    const unsigned hash_mask;
    bool planted = false, recovered = false;
    Masks plant{};

    Join(int prime, int kind, int split, int s, int n)
        : p(prime), m(p/2), h((p+1)/3), id(kind), cut(split),
          shard(s), parts(n), full((Word(1)<<p)-1),
          head(std::size_t(1)<<std::max(8, std::min(23,2*split-10))),
          hash_mask(unsigned(head.size()-1)) {
        static const char *pattern[] = {"001120","001210","010102","012120"};
        require(id>=0 && id<=2 && (p==11 || p==17 || p==53 || p==59),
                "unsupported orientation or length");
        require(parts>0 && shard>=0 && shard<parts && cut>=3 && cut+2<=m,
                "invalid split or shard");
        for (int i=0; i<3; ++i) {
            int d=pattern[id][i]-'0', e=pattern[id][i+3]-'0';
            edits[d] |= bit(i-1);
            after[e] |= bit(i-1);
        }
        for (int i=0; i<3; ++i) {
            mask_xor[i] = edits[i]^after[i];
            target[i] = h - (count(edits[i]) < count(after[i]));
            require(target[i]-count(edits[i])+count(after[i]) ==
                    h-(count(after[i])<count(edits[i])), "edit histogram");
        }
        for (int r=2; r<=m; ++r)
            for (int t=0; t<9; ++t) {
                pair_bits[r][t][t/3] |= bit(-r);
                pair_bits[r][t][t%3] |= bit(r);
            }
        for (int lag=1;lag<=m;++lag) goal[lag]=2*h-2;
        build_winding();
    }

    Word bit(int s) const { return Word(1) << ((s%p+p)%p); }
    Word rot(Word x,int s) const { return ((x<<s)&full) | (x>>(p-s)); }
    int agreements(const Masks& x, int s) const {
        return count(x[0]&rot(x[0],s))+count(x[1]&rot(x[1],s))+count(x[2]&rot(x[2],s));
    }
    int forward(const Masks& x, int s) const {
        return count(x[1]&rot(x[0],s))+count(x[2]&rot(x[1],s))+count(x[0]&rot(x[2],s));
    }
    Masks changed(Masks x) const {
        for (int d=0;d<3;++d) x[d]^=mask_xor[d];
        return x;
    }
    static Masks merge(Masks x, const Masks &y) {
        for (int d=0;d<3;++d) x[d]|=y[d];
        return x;
    }

    // A prefix and suffix only interact through the two outermost radii of each.
    // For a winding equation, edges avoiding all edits cancel before summation.
    void build_winding() {
        static const int value[3]={0,1,-1};
        for (int s=1;s<=m;++s) {
            auto digit=[&](const Masks &x,int i) {
                for (int d=0;d<3;++d) if (x[d]&bit(i)) return d;
                return -1;
            };
            for (int i=0;i<p;++i) {
                int j=(i+s)%p;
                int a=digit(edits,i), b=digit(edits,j);
                if (a<0 && b<0) continue;
                if (a>=0 && b>=0) {
                    int c=digit(after,i), d=digit(after,j);
                    constant[s]+=value[(d-c+3)%3]-value[(b-a+3)%3];
                    continue;
                }
                int k=a>=0?i:j, e=a>=0?j:i, r=std::min(e,p-e);
                require(r>=2 && std::abs(s-r)<=1,"unexpected winding radius");
                for (int t=0;t<9;++t) {
                    int z=e==r?t%3:t/3;
                    int delta=value[(z-digit(after,k)+3)%3]-value[(z-digit(edits,k)+3)%3];
                    term[s][r][t]+=a>=0?delta:-delta;
                }
            }
        }
        for (int a=0;a<9;++a) for (int b=0;b<9;++b) {
            start[a][b]=wind(1,0,0,a) && wind(2,0,a,b);
            end[a][b]=wind(m,a,b,0);
            for (int j=2;j<=m;++j)
                for (int t=0;t<9;++t) {
                    if (j+1<m && wind(j+1,t,a,b)) to_left[j][a][b].add(t);
                    if (j-1>=2 && wind(j-1,a,b,t)) to_right[j][a][b].add(t);
                }
        }
    }
    bool wind(int s,int a,int b,int c) const {
        return constant[s]+term[s][s-1][a]+term[s][s][b]+(s==m?0:term[s][s+1][c])==0;
    }
    void seed(const std::string &word) {
        require(int(word.size())==p,"plant length");
        for (int i=0;i<p;++i) {
            int d=word[i]-'0';
            require(d>=0&&d<3,"plant digits");
            plant[d]|=bit(i);
        }
        for (int d=0;d<3;++d)
            require((edits[d]&plant[d])==edits[d] && count(plant[d])==target[d],"plant edits");
        Masks y=changed(plant);
        for (int s=1;s<=m;++s) {
            goal[s]=agreements(plant,s)+agreements(y,s);
            require(forward(plant,s)-forward(plant,p-s)==forward(y,s)-forward(y,p-s),"plant winding");
        }
        planted=true;
    }
    unsigned bucket(Word v) const {
        return unsigned((v*0x9e3779b97f4a7c15ULL)>>32) & hash_mask;
    }
    void save(const Masks &x) {
        ++nleft;
        int a=count(x[0]), b=count(x[1]);
        ++comp[a][b];
        if (a>target[0] || b>target[1] || count(x[2])>target[2]) return;
        Masks y=changed(x);
        Word key=(a<<6)|b;
        for (int s=1;s<=4;++s) {
            int t=agreements(x,s)+agreements(y,s);
            if (t>agree_target[s] || (t&1)) return;
            key=(key<<6)|Word(t/2);
        }
        const unsigned idx=bucket(key);
        entries.push_back({x[0],x[1],key,head[idx]});
        head[idx]=unsigned(entries.size());
    }
    void check(const Entry &v,const Masks &right) {
        ++joined;
        Masks x{v.zero|right[0],v.one|right[1],0};
        x[2]=full^x[0]^x[1];
        Masks y=changed(x);
        for (int s=5;s<=m;++s)
            if (agreements(x,s)+agreements(y,s)!=goal[s]) return;
        for (int d=0;d<3;++d) require(count(x[d])==target[d],"composition");
        for (int s=1;s<p;++s) {
            int g=goal[std::min(s,p-s)];
            require(agreements(x,s)+agreements(y,s)==g &&
                forward(x,s)+forward(y,p-s)==p-g/2,"directed count");
        }
        ++hits;
        recovered |= x==plant;
        std::cout<<"hit "<<p<<" "<<id<<" "<<x[0]<<" "<<x[1]<<" "<<y[0]<<" "<<y[1]<<"\n";
    }
    void query(const Masks &right) {
        ++nright;
        int a=needed[0]-count(right[0]),b=needed[1]-count(right[1]);
        if (a<0 || b<0 || !comp[a][b]) return;
        balanced+=comp[a][b];
        Word key=(a<<6)|b;
        for (int s=1;s<=4;++s) {
            int t=agree_target[s]/2-agreements(right,s);
            if (t<0) return;
            key=(key<<6)|Word(t);
        }
        for (unsigned idx=head[bucket(key)];idx;idx=entries[idx-1].prev) {
            const Entry &v=entries[idx-1];
            if (key==v.key)check(v,right);
        }
    }
    void left(int j,int b,int c,const Masks &x) {
        if (j==1) {if (start[b][c])save(x);return;}
        const Options &opts=to_left[j][b][c];
        for (int i=0;i<opts.size;++i) {
            int a=opts.value[i];
            left(j-1,a,b,merge(x,pair_bits[j][a]));
        }
    }
    void right(int j,int a,int b,const Masks &x) {
        if (j>m) {if (end[a][b])query(x);return;}
        const Options &opts=to_right[j][a][b];
        for (int i=0;i<opts.size;++i) {
            int c=opts.value[i];
            right(j+1,b,c,merge(x,pair_bits[j][c]));
        }
    }
    void run() {
        for (int a=0;a<9;++a) for (int b=0;b<9;++b)
        for (int c=0;c<9;++c) for (int d=0;d<9;++d) {
            if (!wind(cut,a,b,c) || !wind(cut+1,b,c,d)) continue;
            Word index=bridges++;
            if (int(index%parts)!=shard) continue;
            ++considered;
            Masks shared=merge(merge(pair_bits[cut-1][a],pair_bits[cut][b]),
                               merge(pair_bits[cut+1][c],pair_bits[cut+2][d]));
            for (int s=1;s<=4;++s) agree_target[s]=goal[s]+2*agreements(shared,s);
            for (int i=0;i<2;++i) needed[i]=target[i]+count(shared[i]);
            nleft=nright=0;
            entries.clear();
            std::fill(head.begin(),head.end(),0);
            comp={};
            left(cut-2,a,b,merge(shared,edits));
            right(cut+3,c,d,shared);
            prefix_count+=nleft; suffix_count+=nright;
            winding+=nleft*nright;
        }
        require(!planted || recovered,"lost plant");
        std::cout<<"cut "<<p<<" "<<id<<" "<<cut<<" "<<shard<<" "<<parts<<" "<<bridges
                 <<" "<<considered<<" "<<prefix_count<<" "<<suffix_count<<" "<<winding
                 <<" "<<balanced<<" "<<joined<<" "<<hits<<std::endl;
    }
};

int main(int argc,char **argv) {
    try {
        require(argc==6||argc==7,"period orientation cut shard parts [plant]");
        auto p=std::stoi(argv[1]);
        require(p==11 || p==17 || p==53 || p==59, "unsupported length");
        Join search(p,std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4]),std::stoi(argv[5]));
        if (argc==7) search.seed(argv[6]);
        search.run();
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
