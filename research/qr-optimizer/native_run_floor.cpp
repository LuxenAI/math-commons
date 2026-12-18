// Count maximal ECI or (ECI, native-mode) runs of a complete shift.
// The data relation is from native_limit.table and native_carry.trim.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>
#ifdef NDEBUG
#error Assertions are part of the proof
#endif
using namespace std;
using C = uint16_t;
using I = uint32_t;
using U = uint64_t;
constexpr int Max=128, Depth=1024;
constexpr I Block=1<<22;
struct Rule { C p,x,y,label; };
unordered_map<U,vector<Rule>> rules[2];
bool segments;
U key(int p,int c,int z=0){return U(p)<<32 | U(c)<<16 | z;}
U mix(U v){
    v ^= v>>30;v *= 0xbf58476d1ce4e5b9ULL;
    v ^= v>>27;v *= 0x94d049bb133111ebULL;
    return v^(v>>31);
}
struct Q {
    int n,p;
    C a[Max];
    I tag()const{return (n<<16)|p;}
    U hash()const{
        U h=p+1024;
        for(int z=0;z<n;z++)h=h*65537+a[z];
        return mix(h);
    }
    void read(const I* t){
        n=t[0]>>16;p=t[0]&65535;
        assert(n<Max && p<369);
        memcpy(a,t+1,2*n);
    }
};
// Breadth first across runs. Compare every scalar on a hash match.
// A nonzero offset also serves as a worklist entry.
struct Store {
    vector<unique_ptr<I[]>> blocks;
    vector<I> slots;
    U count=0, end=1;
    Store():slots(1<<18){blocks.emplace_back(new I[Block]);}
    I* record(I index){return blocks[index/Block].get()+index%Block;}
    void grow(){
        vector<I> old(slots.size()*2);
        slots.swap(old);
        Q q;
        for(I id:old)if(id){
            q.read(record(id));
            I z=q.hash()&(slots.size()-1);
            while(slots[z])z=(z+1)&(slots.size()-1);
            slots[z]=id;
        }
    }
    I insert(const Q&q){
        assert(q.n<Max);
        I z=q.hash()&(slots.size()-1);
        while(I id=slots[z]){
            I* t=record(id);
            if(t[0]==q.tag() && !memcmp(q.a,t+1,2*q.n))return 0;
            z=(z+1)&(slots.size()-1);
        }
        I words=1+(q.n+1)/2;
        if(end%Block+words>Block)end+=Block-end%Block;
        assert(end+words<(1ULL<<32));
        if(end/Block>=blocks.size())blocks.emplace_back(new I[Block]);
        I id=slots[z]=end;
        end+=words;
        I *t=record(id);
        t[0]=q.tag();
        memcpy(t+1,q.a,2*q.n);
        if(++count*10>7*slots.size())grow();
        return id;
    }
};
// A label of zero permits any first step. Subsequent steps must agree.
template<class Fun> void step(const Q&u,bool rev,int label,Fun fn){
    Q v;
    int n=u.n;
    if(!rev){
        auto it=rules[0].find(key(u.p,n?u.a[0]:0));
        if(it==rules[0].end())return;
        int m=max(0,n-1);
        copy_n(u.a+1,m,v.a);
        for(auto& a:it->second){
            if(label && a.label!=label)continue;
            v.n=m;v.p=a.p;
            if(a.x)v.a[v.n++]=a.x;
            if(a.y)v.a[v.n++]=a.y;
            assert(v.n<Max);
            if(fn(v,a.label))return;
        }
    }else{
        copy_n(u.a,n,v.a+1);
        for(int j=0;j<=min(n,2);++j){
            int m=n-j;
            auto it=rules[1].find(key(u.p,j?u.a[m]:0,j==2?u.a[m+1]:0));
            if(it==rules[1].end())continue;
            for(auto&a:it->second){
                if(label && a.label!=label)continue;
                if(!a.x && m)continue;
                v.n=m+bool(a.x);v.p=a.p;v.a[0]=a.x;
                assert(v.n<Max);
                if(fn(v,a.label))return;
            }
        }
    }
}
// The segment cut can lie inside a UTF-8 group. Retain every state
// that can clear the prefix OR continue for seven cells.
bool possible(const Q&u,bool rev,int depth=7){
    if(!u.p || !depth)return true;
    bool found=false;
    step(u,rev,0,[&](const Q&v,int){return found=possible(v,rev,depth-1);});
    return found;
}
// Only the disjointness proof uses fingerprints. A collision can only
// cause rejection, since no equal pair can have different fingerprints.
vector<U> cut;
vector<U> filter_bits(1<<22);
bool overlap(U h){
    return (filter_bits[(h>>6)&(filter_bits.size()-1)]&(1ULL<<(h&63))) &&
            binary_search(cut.begin(),cut.end(),h);
}
struct Flood {
    Store seen;
    vector<I> now,after;
    bool rev;
    int peak=0,depth=0,d,target;
    Q path[Depth];
    // Trace a whole run, stopping only at exact repeats on this path.
    // Every newly reached residual can also be the end of the run.
    void visit(const Q&u,int label=0,int len=0){
        assert(len<Depth);
        for(int i=len-1;i>=0;--i)
            if(path[i].tag()==u.tag()&&!memcmp(path[i].a,u.a,2*u.n))return;
        depth=max(depth,len);
        path[len].n=u.n;path[len].p=u.p;
        copy_n(u.a,u.n,path[len].a);
        step(u,rev,label,[&](const Q&v,int k){
            peak=max(peak,v.n);
            if(!rev)assert(v.n||v.p);
            if(segments&&!possible(v,rev))return false;
            // Both cells adjacent to a pending prefix are on page 26.
            if(!v.p||segments){
                if(rev)assert(!overlap(v.hash()));
                if(d==target){
                    if(!rev)cut.push_back(v.hash());
                }else if(I id=seen.insert(v))after.push_back(id);
            }
            visit(v,k,len+1);
            return false;
        });
    }
    void run(bool r,int t){
        rev=r;target=t;
        assert(t>=2 && t<100);
        Q q{};
        if(!rev){q.n=1;q.a[0]=177;}
        now.push_back(seen.insert(q));
        for(d=1+!rev;d<=target;d++){
            for(I id:now){
                q.read(seen.record(id));
                if(rev)assert(!overlap(q.hash()));
                visit(q);
            }
            vector<I>().swap(now);
            now.swap(after);
        }
        cout<<(rev?"Reverse":"Forward")<<" runs "<<target<<" stored before last "<<seen.count
            <<" peak "<<peak<<" depth "<<depth<<endl;
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==4);
    int f=stoi(argv[1]),r=stoi(argv[2]);
    segments=stoi(argv[3]);
    int p,c,t,x,y,e,m,n=0;
    while(cin>>p>>c>>t>>x>>y>>e>>m){
        assert(0<=p&&p<369&&0<=t&&t<369&&0<e&&e<=30&&(m==8||m==13));
        assert(0<=c&&c<=65535&&0<=x&&x<=65535&&0<=y&&y<=65535);
        assert((!y||x)&&(c||(!x&&!y))&&(!(p||t)||e==26));
        assert(p||c!=177||e!=15); // Opener cannot extend its ECI run.
        C k=2*e+(segments && m==13);
        rules[0][key(p,c)].push_back({C(t),C(x),C(y),k});
        rules[1][key(t,x,y)].push_back({C(p),C(c),0,k});
        ++n;
    }
    assert(cin.eof()&&n==128960);
    if(f==16)cut.reserve(72000000);
    Flood().run(false,f);
    sort(cut.begin(),cut.end());
    cut.erase(unique(cut.begin(),cut.end()),cut.end());
    cut.shrink_to_fit();
    for(U x:cut)filter_bits[(x>>6)&(filter_bits.size()-1)]|=1ULL<<(x&63);
    cout<<"Crossing fingerprints "<<cut.size()<<endl;
    Flood().run(true,r);
    cout<<(segments?"Segments":"ECI declarations")<<" at least "<<f+r+1<<endl;
}
