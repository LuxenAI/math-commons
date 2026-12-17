// Exact cut search with a stateful symbol price, on both ends of a native shift.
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
#ifndef PRICE_SCALE
#define PRICE_SCALE 4440
#endif
using namespace std;
using U = uint64_t;
using C = uint16_t;
using I = uint32_t;
using D = int64_t;
constexpr int Max=128, K=57;
constexpr I Block=1<<22;
D L[K][4],H[K][4],weight[K][K];
I update_label[K][K];
bool dual[65536];
int start_label, last_cost;
struct Rule { C x,y,p,k,cflag; int delta[4]; };
using Rules=unordered_map<U,vector<Rule>>;
Rules rules[2];
U key(int p,int c,int z=0){return U(p)<<32 | U(c)<<16 | z;}
U mix(U v){
    v ^= v>>30; v *= 0xbf58476d1ce4e5b9ULL;
    v ^= v>>27; v *= 0x94d049bb133111ebULL;
    return v^(v>>31);
}
struct Q {
    int n,p,k,i;
    C a[Max];
    int out()const{
        for(int z=n-1;z>=0;--z)if(!dual[a[z]])return a[z]==183;
        return i;
    }
    I tag()const{return (n<<16)|(p<<7)|(k<<1)|i;}
    U hash()const{
        U h=p+1024;
        for(int z=0;z<n;z++)h=h*65537+a[z];
        return mix(h);
    }
    void read(const I *t){
        I v=t[1];
        n=v>>16;p=(v>>7)&511;k=(v>>1)&63;i=v&1;
        assert(n<Max && k<K);
        memcpy(a,t+2,2*n);
    }
};
// Exact open-addressed table. Each offset identifies a stored cost, tag and queue.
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
            I z=mix(q.hash()^q.tag())&(slots.size()-1);
            while(slots[z])z=(z+1)&(slots.size()-1);
            slots[z]=id;
        }
    }
    I relax(const Q&q,D price){
        assert(q.n<Max && price>=0 && price<4294967296LL);
        I tag=q.tag();
        I z=mix(q.hash()^tag)&(slots.size()-1);
        while(I id=slots[z]){
            I* t=record(id);
            if(t[1]==tag && !memcmp(q.a,t+2,2*q.n)){
                if(t[0]<=price)return 0;
                t[0]=price;
                return id;
            }
            z=(z+1)&(slots.size()-1);
        }
        I words=2+(q.n+1)/2;
        if(end%Block+words>Block)end+=Block-end%Block;
        assert(end+words<(1ULL<<32));
        if(end/Block>=blocks.size())blocks.emplace_back(new I[Block]);
        I id=slots[z]=end;
        end+=words;
        I *t=record(id);
        t[0]=price;t[1]=tag;
        memcpy(t+2,q.a,2*q.n);
        if(++count*10>7*slots.size())grow();
        return id;
    }
};
template<class Visit>
void next(const Q& u,bool rev,Visit fun){
    int n=u.n, f=2*u.i+u.out();
    Q v;
    if(!rev){
        auto it=rules[0].find(key(u.p,n?u.a[0]:0));
        if(it==rules[0].end())return;
        int m=max(n-1,0);
        copy_n(u.a+1,m,v.a);
        for(const Rule& a:it->second){
            v.n=m;
            if(a.x)v.a[v.n++]=a.x;
            if(a.y)v.a[v.n++]=a.y;
            v.p=a.p;
            v.i=a.cflag==2?u.i:a.cflag;
            v.k=update_label[u.k][a.k];
            int g=2*v.i+v.out();
            assert(L[u.k][f]!=-999999999 && L[v.k][g]!=-999999999);
            fun(v,weight[u.k][a.k]+L[u.k][f]-L[v.k][g]-a.delta[f]);
        }
    }else{
        copy_n(u.a,n,v.a+1);
        for(int j=0;j<=min(2,n);++j){
            int m=n-j;
            auto it=rules[1].find(key(u.p,j?u.a[m]:0,j==2?u.a[m+1]:0));
            if(it==rules[1].end())continue;
            for(const Rule& a:it->second){
                if((!a.x && m) || (a.cflag!=2 && a.cflag!=u.i))continue;
                v.n=m+(a.x!=0);v.p=a.p;v.a[0]=a.x;
                v.k=update_label[u.k][a.k];
                for(int i=0;i<2;i++){
                    if(a.cflag==2 && i!=u.i)continue;
                    v.i=i;
                    int g=2*v.i+v.out();
                    fun(v,weight[u.k][a.k]+H[v.k][g]-H[u.k][f]-a.delta[g]);
                }
            }
        }
    }
}
// Test that this residual could be on a complete path. Exhaust fixed
// depth only while a UTF-8 prefix is pending, never a lead restriction.
bool possible_future(const Q& q,int left=7){
    if(!q.p || !left)return true;
    auto it=rules[0].find(key(q.p,q.n?q.a[0]:0));
    if(it==rules[0].end())return false;
    for(const Rule& a:it->second){
        if(!a.p)return true;
        Q v;
        v.p=a.p;v.n=q.n;
        if(q.n){
            assert(a.x && !a.y);
            copy_n(q.a+1,q.n-1,v.a);
            v.a[q.n-1]=a.x;
        }else assert(!a.x && !a.y);
        if(possible_future(v,left-1))return true;
    }
    return false;
}
bool possible_past(const Q& q,int left=5){
    if(!left || q.n>=Max)return true;
    if(q.p==0 && q.i==0)return true;
    int n=q.n;
    for(int j=0;j<=min(n,2);++j){
        int m=n-j;
        auto it=rules[1].find(key(q.p,j?q.a[m]:0,j==2?q.a[m+1]:0));
        if(it==rules[1].end())continue;
        for(const Rule& a:it->second){
            if(!a.x && m)continue;
            if(a.cflag!=2 && q.i!=a.cflag)continue;
            Q v;
            v.p=a.p;v.n=m+bool(a.x);v.a[0]=a.x;
            copy_n(q.a,m,v.a+1);
            for(v.i=0;v.i<2;v.i++){
                if(a.cflag==2 && q.i!=v.i)continue;
                if(possible_past(v,left-1))return true;
            }
        }
    }
    return false;
}

vector<U> cut;
vector<U> possible(1<<22);
bool overlap(U h){
    return (possible[(h>>6)&(possible.size()-1)]&(1ULL<<(h&63))) && binary_search(cut.begin(),cut.end(),h);
}
void reach(bool rev,D threshold){
    Store store;
    D limit=threshold-(rev?last_cost:0);
    assert(limit>0 && limit<(1LL<<32));
    vector<vector<I>> bucket(limit+1);
    Q q{};
    if(!rev){q.n=1;q.a[0]=177;q.k=start_label;}
    bucket[0].push_back(store.relax(q,0));
    int peak=0;
    U processed=0;
    for(I z=0;z<bucket.size();++z){
        auto& row=bucket[z];
        for(size_t j=0;j<row.size();j++){
            auto t=store.record(row[j]);
            I price=t[0];
            if(price<z)continue;
            assert(price==z);
            q.read(t);
            peak=max(peak,q.n);
            ++processed;
            if(rev)assert(!overlap(q.hash()));
            else assert(q.n || q.p);
            next(q,rev,[&](const Q&v,D w){
                assert(w>=0);
                D cost=price+w;
                if(rev){
                    if(cost>=limit || !possible_past(v))return;
                }else if(!possible_future(v))return;
                if(cost<limit){
                    I id=store.relax(v,cost);
                    if(id)bucket[cost].push_back(id);
                }else if(!rev)cut.push_back(v.hash());
            });
        }
        vector<I>().swap(row);
    }
    assert(processed==store.count);
    cout<<(rev?"Reverse ":"Forward ")<<threshold<<" labels "<<store.count<<" visits "<<processed<<" maximum lead "<<peak<<endl;
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==3);
    int count;
    cin>>start_label>>last_cost>>count;
    assert(count==113 && start_label>0 && start_label<K);
    while(count--){int n;cin>>n;dual[n]=true;}
    for(int k=0;k<K;k++){
        for(int t=0;t<4;t++)cin>>L[k][t]>>H[k][t];
        for(int j=1;j<K;j++)cin>>update_label[k][j]>>weight[k][j];
    }
    Rule a; C p,c,r,x,y;
    count=0;
    while(cin>>p>>c>>r>>x>>y>>a.k>>a.cflag){
        ++count;
        for(int&d:a.delta)cin>>d;
        assert(cin && p<369 && r<369 && a.k>0 && a.k<K && a.cflag<=2);
        a.p=r;a.x=x;a.y=y;rules[0][key(p,c)].push_back(a);
        a.p=p;a.x=c;a.y=0;rules[1][key(r,x,y)].push_back(a);
    }
    assert(cin.eof() && count==128960);
    reach(false,stoll(argv[1])*PRICE_SCALE);
    sort(cut.begin(),cut.end());
    cut.erase(unique(cut.begin(),cut.end()),cut.end());
    for(U x:cut)possible[(x>>6)&(possible.size()-1)]|=1ULL<<(x&63);
    cout<<"Crossing fingerprints "<<cut.size()<<endl;
    reach(true,stoll(argv[2])*PRICE_SCALE);
}
