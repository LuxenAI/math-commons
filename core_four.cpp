// Finite ordered queues represented by unions of Cartesian products.
// Reuse the exact move supplier and prefix IDs from the peak-three proof.
#include "core_triple_length.cpp"
#include <array>
#include <functional>
#include <map>
#include <deque>
#include <vector>
#include <limits>

namespace {
using Letters=std::vector<U16>;

// One index per coordinate, oldest first in the forward direction.
using Queue=std::array<U32,4>;
using Rows=std::map<U32,std::vector<Queue>>;
struct MoveSet {
    U32 p,first,last;
};
struct Cubes{
    std::function<void(U32,Queue,U32,Queue)> on_contact;
    Graph g;
    std::deque<Letters> sets;
    std::unordered_map<U64,U32> ids;
    std::unordered_map<U64,std::vector<MoveSet>> singles[2],doubles;
    std::vector<U32> index;

    int cap;  // Flag both forward and backward products on first reaching this length.
    Cubes(Supply f,const U32* data,int size,int cap):g(f,data,size),index(65536),cap(cap){sets.emplace_back();}
    // Identify letters by exact equality of their sorted vectors.
    U32 mark(Letters v){
        assert(!v.empty() && sets.size()<UINT32_MAX);
        std::sort(v.begin(),v.end());
        v.erase(std::unique(v.begin(),v.end()),v.end());
        if(v.size()==1 && index[v[0]])return index[v[0]];
        U64 key=0x123456789abcdef0;
        for(U16 x:v)key=(key^x)*0x9e3779b97f4a7c15ULL;
        for(;;key++){
            auto [it,created]=ids.emplace(key,sets.size());
            if(created){
                if(v.size()==1)index[v[0]]=it->second;
                sets.push_back(std::move(v));
                return it->second;
            }
            if(sets[it->second]==v)return it->second;
        }
    }
    U32 one(U16 x){return index[x]?index[x]:mark({x});}
    // Union the legal appended words across all consumed letters. Keep
    // two-letter outputs correlated by grouping them on the first letter.
    const std::vector<MoveSet>& go(bool back,U16 p,U32 a,U32 b=0){
        auto& tab=b?doubles:singles[back];
        U64 key=(U64(b?b:p)<<32)|a;
        auto [it,created]=tab.try_emplace(key);
        auto& res=it->second;
        if(!created)return res;
        std::map<U64,Letters> opts;
        auto act=[&](U32 w){
            for(auto t:g.options(back,p,w)){
                U32 x=t.letters;
                U64 id=(U64(t.id)<<32);
                if(!x)opts[id|65536];
                else if(x>>16)opts[id|U16(x)].push_back(U16(x>>16));
                else opts[id].push_back(U16(x));
            }
        };
        if(!a)act(0);
        else if(!b){
            if(!p)opts[0]=sets[a];
            for(auto x:sets[a])act(x);
        }
        else{
            assert(!p && back);
            for(U16 x:sets[a])for(U16 y:sets[b]){
                U32 word=(U32(x)<<16)+y;
                if(x<128 || g.double_outputs.count(word))act(word);
            }
        }
        for(auto& [k,v]:opts){
            U32 root=k>>32;
            U32 first=U32(k);
            if(first==65536)res.push_back({root,0,0});
            else if(!first)res.push_back({root,mark(std::move(v)),0});
            else res.push_back({root,one(first),mark(std::move(v))});
        }
        return res;
    }
    // Products that agree everywhere except axis j have an exact
    // product union. Sorting all other coordinates brings them together.
    void axis(std::vector<Queue>& row, int n,int j){
        if(row.size()<=1)return;
        for(auto& v:row)std::swap(v[n-1],v[j]);
        std::sort(row.begin(),row.end());
        size_t head=0;
        Letters buf;
        for(size_t i=0;i<row.size();){
            size_t b=i+1;while(b<row.size() && std::equal(row[i].begin(),row[i].begin()+n-1,row[b].begin()))++b;
            Queue c=row[i];
            if(b>i+1 && row[b-1][n-1]!=row[i][n-1]){
                buf.clear();
                U32 prev=0;
                for(size_t k=i;k<b;k++)if(prev!=row[k][n-1]){
                    prev=row[k][n-1];
                    auto& v=sets[prev];
                    buf.insert(buf.end(),v.begin(),v.end());
                }
                c[n-1]=mark(buf);
            }
            std::swap(c[n-1],c[j]);
            row[head++]=c;i=b;
        }
        row.resize(head);
    }
    // Key bits from low to high: 3 for queue length, 1 for whether
    // this half has reached cap, the rest for the unfinished prefix.
    Rows step(Rows& cur,bool back){
        // A forward step takes the front letter, or zero if only a prefix
        // remains. A reverse step takes 0 to 2 letters from the other end.
        Rows nxt;
        for(auto& [z,row]:cur){
            U16 p=z>>4; int n=z&7;bool flag=z&8;
            for(auto q:row){
                auto use=[&](int r,const std::vector<MoveSet>& m){
                    int k=n-r;
                    for(auto w:m){
                        int a=k+bool(w.first)+bool(w.last);
                        if(a>cap || (!a&&!w.p) || (back&&!w.first&&k))continue;
                        Queue t{};
                        for(int i=0;i<k;i++)t[i]=q[i+r];
                        if(w.first)t[k]=w.first;
                        if(w.last)t[k+1]=w.last;
                        nxt[(w.p<<4)+a+8*(flag||a==cap)].push_back(t);
                    }
                };
                if((back&&n<cap)||!n)use(0,go(back,p,0));
                if(n)use(1,go(back,p,q[0]));
                if(back && n>=2 &&!p)use(2,go(true,p,q[0],q[1]));
            }
            std::vector<Queue>().swap(row);
        }
        for(auto& [z,row]:nxt){
            int n=z&7;
            if(!n)row.resize(1);
            for(int j=0;j<n;j++)axis(row,n,j);
            if(row.capacity()>row.size()*2+64)row.shrink_to_fit();
        }
        return nxt;
    }
    Rows explore(bool back,int depth,bool approach,const Rows* previous=nullptr,
                 std::vector<Rows>* history=nullptr){
        Rows cur;
        // At a singleton endpoint, a UTF-8 copy is a legal self-loop.
        // Layer i therefore includes all paths of length at most i.
        cur[1].push_back({approach?one(back?0x2225:0xb1):back?mark({0x8c48,0x59e3}):one(0x2016)});
        for(int i=1;i<=depth;++i){
            if(history)history->push_back(cur);
            cur=step(cur,back);
            U64 count=0, groups=0;
            for(auto& [z,row]:cur){
                groups+=row.size();
                for(auto q:row){
                    U64 k=1;
                    for(auto a:q)if(a)k*=sets[a].size();
                    assert(count<=UINT64_MAX-k);
                    count+=k;
                }
            }
            if(i==depth || i%5==0 || (previous && i==depth-1))
                std::printf("%s %d layers, %llu products, volume %llu, %zu letter sets\n",
                            back?"Reverse":"Forward",i,(unsigned long long)groups,
                            (unsigned long long)count,sets.size());
            if(previous && i>=depth-1){
                std::printf("Checking forward layer %d\n",i);
                if(join(cur,*previous)){hit=i;return cur;}
            }
            std::fflush(stdout);
        }
        return cur;
    }
    int hit=0;
    U16 common(U32 x,U32 y)const {
        const auto &a=sets[x],&b=sets[y];
        if(a.back()<b.front()||b.back()<a.front())return 0;
        if(x==y)return a.front();
        if(a.size()>b.size())return common(y,x);
        if(a.size()*5<b.size()){
            for(U16 c:a)if(std::binary_search(b.begin(),b.end(),c))return c;
        }else{
            auto j=b.begin();
            for(U16 c:a){
                while(j!=b.end()&&*j<c)++j;
                if(j==b.end())return 0;
                if(*j==c)return c;
            }
        }
        return 0;
    }
    bool compatible(Queue a,Queue b,int n)const {
        for(int j=0;j<n;j++)if(!common(a[j],b[n-1-j]))return false;
        return true;
    }
    bool meet(U32 k,const std::vector<Queue>& front,U32 l,const std::vector<Queue>& back){
        int n=k&7;
        auto success=[&](Queue a,Queue b){
            if(on_contact){
                on_contact(k,a,l,b);
                return false;
            }
            printf("Witness pair p=%x flags=%d/%d n=%d",g.codes[k>>4],(k&8)!=0,(l&8)!=0,n);
            for(int j=0;j<n;j++)printf(" %04x",common(a[j],b[n-1-j]));
            printf("\n");fflush(stdout);return true;
        };
        assert(front.size()<UINT32_MAX && back.size()<UINT32_MAX);
        if(!n || front.size()*back.size()<50000){
            for(auto a:front)for(auto b:back)
                if(compatible(a,b,n) && success(a,b))return true;
            return false;
        }
        // Build postings for the smaller side. Keep the two queues in their
        // natural search orientations. Always compare against the reverse order.
        bool swapped=front.size()<back.size();
        auto& query=swapped?back:front;
        auto& posting=swapped?front:back;
        std::vector<std::vector<U32>> bins(65536*n);
        for(U32 i=0;i<posting.size();++i){
            auto& w=posting[i];
            for(int j=0;j<n;j++)for(U16 c:sets[w[n-1-j]])bins[65536*j+c].push_back(i);
        }
        std::vector<U32> seen(posting.size());
        for(U32 i=0;i<query.size();++i){
            auto q=query[i];
            int axis=0;size_t best=SIZE_MAX;
            for(int j=0;j<n;j++){
                size_t weight=0;
                for(U16 c:sets[q[j]]){
                    weight+=bins[j*65536+c].size();
                    if(weight>=best)break;
                }
                if(weight<best){axis=j;best=weight;}
                if(!best)break;
            }
            if(!best)continue;
            for(U16 c:sets[q[axis]])for(U32 j:bins[axis*65536+c]){
                if(seen[j]==i+1)continue;
                seen[j]=i+1;
                if(compatible(q,posting[j],n) &&
                   (swapped?success(posting[j],q):success(q,posting[j])))return true;
            }
        }
        return false;
    }
    bool join(const Rows& lhs,const Rows& rhs){
        size_t na=0,nb=0,m=0;
        for(auto& [k,F]:lhs){
            for(auto l:{k|8,k&~8u}){
                if(!((k|l)&8))continue;
                auto where=rhs.find(l);if(where==rhs.end())continue;
                auto& B=where->second;
                na+=F.size();nb+=B.size();++m;
                if(meet(k,F,l,B))return true;
            }
        }
        printf("%s %zu paired groups (%zu and %zu products)\n",
               on_contact?"Exhausted":"No common queue in",m,na,nb);
        fflush(stdout);return false;
    }
    void clean(){
        for(int i=0;i<2;i++){g.memo[i].clear();singles[i].clear();}
        doubles.clear();
    }
};
}
extern "C" int cube(int l,int r,int cap,int approach,Supply f,const U32* data,int count,U32*) {
    assert(2<=cap&&cap<=4 && l>=2 && r>=1);
    Cubes g(f,data,count,cap);
    auto back=g.explore(true,r,approach);
    g.clean();
    auto front=g.explore(false,l,approach,approach?nullptr:&back);
    g.clean();
    // The calling code needs a single exclusion on the approach.
    // For the bridge, distinguish the last two candidate distances.
    return approach ? int(g.join(front,back)) : g.hit;
}
