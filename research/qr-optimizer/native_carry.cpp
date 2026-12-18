// Exact cut search with a stateful symbol price, on both ends of a native shift.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <fstream>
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
#ifdef COVER
    // Did the prefix or suffix ever visit a residual outside the candidate set?
    bool outside=false;
    I tag()const{return (I(outside)<<31)|(n<<16)|(p<<7)|(k<<1)|i;}
#else
    I tag()const{return (n<<16)|(p<<7)|(k<<1)|i;}
#endif
    U hash()const{
        U h=p+1024;
        for(int z=0;z<n;z++)h=h*65537+a[z];
        return mix(h);
    }
    void read(const I *t){
        I v=t[1];
#ifdef COVER
        outside=v>>31;
        v&=0x7fffffff;
#endif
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

#ifdef FLAG_PRICE
D divisor=1, radius=0, costbias[1476+2*65536];
void load_bias(const char *path){
    ifstream in(path);
    assert(in>>divisor && divisor>0 && divisor<=1000000000);
    radius=255*PRICE_SCALE;
    int id;
    D value;
    while(in>>id){
        assert(in>>value && id>=0 && id<1476+2*65536);
        assert(-1000000000000000LL<value && value<1000000000000000LL);
        costbias[id]=value;
    }
    assert(in.eof());
}
D bias(const Q& q){
    if(!radius)return 0;
    int i=q.i;
    D z=0, cap=radius*divisor;
    for(int j=0;j<q.n;j++){
        int c=q.a[j];
        z+=costbias[1476+2*c+i];
        if(!dual[c])i=c==183;
    }
    z+=costbias[4*q.p+2*q.i+i];
    return (clamp(z,-cap,cap)+cap)/divisor-radius;
}

#else
// Optional variation of the cut, in the same integer units as each score.
// Signed indices <0 are UTF-8 prefixes. Positive indices are queued scalars.
D divisor=1, radius=0, scalar[65536], prefix[369];
void load_bias(const char *path){
    ifstream in(path);
    assert(in>>divisor && divisor>0 && divisor<=1000000000);
#ifdef CUT_RADIUS
    static_assert(CUT_RADIUS>0 && CUT_RADIUS<=4096);
    radius=CUT_RADIUS*PRICE_SCALE;
#else
    radius=100*PRICE_SCALE;
#endif
    int id;
    D value;
    while(in>>id){
        assert(in>>value && id && -369<id && id<65536);
        assert(-1000000000000000LL<value && value<1000000000000000LL);
        (id<0?prefix[-id]:scalar[id])=value;
    }
    assert(in.eof());
}
D bias(const Q& q){
    if(!radius)return 0;
    D z=prefix[q.p], cap=radius*divisor;
    for(int j=0;j<q.n;j++)z+=scalar[q.a[j]];
    // Floor the entire potential once. The dividend is nonnegative.
    return (clamp(z,-cap,cap)+cap)/divisor-radius;
}

#endif
// At short crossings, keep exact scalar and prefix fields plus the
// two flags. Nonempty scalar entries are nonzero, so length is implicit.
struct Contact {
    U key;
    I label,price;
    bool operator<(const Contact& v)const{
        if(key!=v.key)return key<v.key;
        return label!=v.label?label<v.label:price<v.price;
    }
};
bool joins=false;
D target, smallest=1LL<<60;
U comparisons;
vector<Contact> contact;
U short_key(const Q& q){
    assert(q.p>=0 && q.p<369 && q.n<=3);
    U k=q.p;
    for(int i=0;i<3;i++)k=(k<<16)|(i<q.n?q.a[i]:0);
    return (k<<2)|(2*q.i+q.out());
}
#ifdef COVER
// Candidate residuals use the same packing as native_cut.cpp. This set
// can be proposed by any method. The proof neither limits the lead nor
// discards any transition based on membership.
vector<U> candidate;
U member_filter[256], covered;
void load_candidate(const char* path){
    ifstream in(path);
    U x;
    while(in>>x){
        assert((x>>48)<369);
        candidate.push_back(x);
        U h=mix(x);
        member_filter[(h>>6)&255]|=U(1)<<(h&63);
    }
    assert(in.eof() && !candidate.empty());
    sort(candidate.begin(),candidate.end());
    assert(adjacent_find(candidate.begin(),candidate.end())==candidate.end());
    cout<<"Candidate residuals "<<candidate.size()<<endl;
}
bool contained(const Q& q){
#ifdef GAIN_COVER
    return q.n<=3;
#else
    if(q.n>3)return false;
    U x=U(q.p)<<48;
    for(int j=0;j<q.n;j++){
        assert(q.a[j]);
        x|=U(q.a[j])<<(j*16);
    }
    U h=mix(x);
    return (member_filter[(h>>6)&255]&(U(1)<<(h&63))) &&
           binary_search(candidate.begin(),candidate.end(),x);
#endif
}
#endif
void check_contact(const Q& q,D suffix){
    U k=short_key(q);
    auto next=lower_bound(contact.begin(),contact.end(),Contact{k,0,0});
    int f=k&3;
    for(;next!=contact.end() && next->key==k;++next){
#ifdef COVER
        I j=next->label&63;
#else
        I j=next->label;
#endif
        D rebate=q.k? weight[0][q.k]-weight[j][q.k]:0;
        D correction=L[j][f]-rebate-H[q.k][f];
        assert(correction>=0);
        D score=next->price+suffix+correction;
        ++comparisons;
        smallest=min(smallest,score);
#ifdef COVER
        if(score<target){
            if(q.outside || next->label>>6){
                cerr<<"Uncovered join "<<score<<" prefix "<<(next->label>>6)
                    <<" suffix "<<q.outside<<endl;
                abort();
            }
            ++covered;
        }
#else
        assert(score>=target);
#endif
    }
}
vector<U> cut;
#ifdef COMPACT_CUT
// Optional memory saving. Removing duplicate fingerprints early leaves
// the sorted set built after the forward search unchanged.
void push_cut(U h){
    if(cut.empty())cut.reserve(1<<26);
    if(cut.size()==cut.capacity()){
        sort(cut.begin(),cut.end());
        cut.erase(unique(cut.begin(),cut.end()),cut.end());
        if(cut.size()*10>cut.capacity()*7)cut.reserve(cut.capacity()/2*3);
    }
    cut.push_back(h);
}
#else
void push_cut(U h){cut.push_back(h);}
#endif
#ifdef INDEX_CUT
vector<U> possible(1<<24);
// The bit filter can only reject missing hashes. Check hits exactly
// in the sorted interval with the same high bits.
constexpr int Bits=22;
vector<I> offsets;
void index_cut(){
    assert(cut.size()<(1ULL<<32));
    offsets.resize((1U<<Bits)+1);
    I pos=0;
    for(I j=0;j<(1U<<Bits);++j){
        offsets[j]=pos;
        while(pos<cut.size() && cut[pos]>>(64-Bits)==j)++pos;
    }
    offsets.back()=pos;
    assert(pos==cut.size());
}
bool overlap(U h){
    if(!(possible[(h>>6)&(possible.size()-1)]&(1ULL<<(h&63))))return false;
    I high=h>>(64-Bits);
    auto lo=cut.begin()+offsets[high];
    auto hi=cut.begin()+offsets[high+1];
    return binary_search(lo,hi,h);
}
#else
vector<U> possible(1<<22);
bool overlap(U h){
    return (possible[(h>>6)&(possible.size()-1)]&(1ULL<<(h&63))) && binary_search(cut.begin(),cut.end(),h);
}
#endif

#ifdef GAIN_COVER
// Lower bound the omitted join correction using the next cell and
// every possible suffix label after its Hanzi page is resolved.
using Row = array<I,4*K>;
unordered_map<U,Row> outgoing;
void prepare_outgoing() {
 for(const auto& item:rules[0]){
   auto& row=outgoing[item.first]; row.fill(0xffffffff);
   bool seen[K]={};
   for(auto a:item.second)for(int rest=0;rest<K;rest++){
     I s=update_label[rest][a.k];
     if(seen[s])continue;
     seen[s]=true;
     for(int j=1;j<K;j++)for(int f=0;f<4;f++){
       if(L[j][f]==-999999999)continue;
       D inc=L[j][f]-weight[0][s]+weight[j][s]-H[s][f];
       assert(inc>=0 && inc<4294967295LL);
       auto& entry=row[4*j+f];
       entry=min<I>(entry,inc);
     }
   }
 }
}
D lower_join(const Q& q){
    auto it=outgoing.find(key(q.p,q.n?q.a[0]:0));
    if(it==outgoing.end())return 0;
    I inc=it->second[4*q.k+2*q.i+q.out()];
    assert(inc<0xffffffff);
    return inc;
}
#endif
void reach(bool rev,D threshold){
    Store store;
    D limit=threshold-(rev?last_cost:0);
    assert(limit>radius && limit+radius<(1LL<<32));
    vector<vector<I>> bucket(limit+radius+1);
    Q q{};
    if(!rev){q.n=1;q.a[0]=177;q.k=start_label;}
#ifdef COVER
    q.outside=!contained(q);
#endif
    bucket[0].push_back(store.relax(q,0));
    int peak=0;
    U processed=0;
    for(I z=0;z<bucket.size();++z){
#ifdef CUT_PROGRESS
        if(z%131072==0)
            cerr<<(rev?"R":"F")<<" price "<<z<<" visits "<<processed
                <<" labels "<<store.count<<" cut "<<cut.size()<<endl;
#endif
        auto& row=bucket[z];
        for(size_t j=0;j<row.size();j++){
            auto t=store.record(row[j]);
            I price=t[0];
            if(price<z)continue;
            assert(price==z);
            q.read(t);
            peak=max(peak,q.n);
            ++processed;
            if(rev){
                U h=q.hash();
                if(joins && q.n<=3){
                    if(possible[(h>>6)&(possible.size()-1)]&(1ULL<<(h&63)))
                        check_contact(q,D(price)+last_cost);
                }else assert(!overlap(h));
            }
            else assert(q.n || q.p);
#ifdef COVER
            next(q,rev,[&](Q&v,D w){
                v.outside=q.outside || !contained(v);
#else
            next(q,rev,[&](const Q&v,D w){
#endif
                assert(w>=0);
                D cost=price+w;
                D window=limit+(rev?-1:1)*bias(v);
#ifdef GAIN_COVER
                if(!rev)window-=lower_join(v);
#endif
                if(rev){
                    if(cost>=window || !possible_past(v))return;
                }else if(!possible_future(v))return;
                if(cost<window){
                    I id=store.relax(v,cost);
                    if(id)bucket[cost].push_back(id);
                }else if(!rev){
                    U h=v.hash();
                    if(joins && v.n<=3){
                        assert(cost<(1LL<<32));
                        possible[(h>>6)&(possible.size()-1)]|=1ULL<<(h&63);
#ifdef COVER
                        contact.push_back({short_key(v),I(v.k)|(I(v.outside)<<6),I(cost)});
#else
                        contact.push_back({short_key(v),I(v.k),I(cost)});
#endif
                    }else push_cut(h);
                }
            });
        }
        vector<I>().swap(row);
    }
    assert(processed==store.count);
    cout<<(rev?"Reverse ":"Forward ")<<threshold<<" labels "<<store.count<<" visits "<<processed<<" maximum lead "<<peak<<endl;
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
#ifdef COVER
#ifdef GAIN_COVER
    assert(argc==5 && string(argv[4])=="joins");
    joins=true;
    cout<<"Mark any lead above three"<<endl;
#else
    assert(argc==6 && string(argv[4])=="joins");
    joins=true;
    load_candidate(argv[5]);
#endif
#else
    assert(argc==3 || argc==4 || argc==5);
    if(argc==5){
        assert(string(argv[4])=="joins");
        joins=true;
    }
#endif
    if(argc>=4)load_bias(argv[3]);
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
    target=(stoll(argv[1])+stoll(argv[2]))*PRICE_SCALE;
#ifdef TRIM_RIGHT
    static_assert(TRIM_RIGHT>0 && TRIM_RIGHT<PRICE_SCALE);
    target-=TRIM_RIGHT;
#endif
#ifdef GAIN_COVER
    prepare_outgoing();
#endif
    reach(false,stoll(argv[1])*PRICE_SCALE);
    if(joins){
        U count=contact.size();
        sort(contact.begin(),contact.end());
        auto same=[](const Contact& u,const Contact& v){
            return u.key==v.key && u.label==v.label;
        };
        contact.erase(unique(contact.begin(),contact.end(),same),contact.end());
        cout<<"Short crossings "<<count<<" retained "<<contact.size()<<endl;
    }
    sort(cut.begin(),cut.end());
    cut.erase(unique(cut.begin(),cut.end()),cut.end());
    for(U x:cut)possible[(x>>6)&(possible.size()-1)]|=1ULL<<(x&63);
#ifdef INDEX_CUT
    index_cut();
#endif
    cout<<"Crossing fingerprints "<<cut.size()<<endl;
#ifdef TRIM_RIGHT
    reach(true,stoll(argv[2])*PRICE_SCALE-TRIM_RIGHT);
#else
    reach(true,stoll(argv[2])*PRICE_SCALE);
#endif
    if(joins){
        cout<<"Short comparisons "<<comparisons;
        if(comparisons)cout<<" minimum "<<smallest<<" threshold "<<target;
        cout<<endl;
#ifdef COVER
        cout<<"Cheaper joins covered "<<covered<<endl;
#endif
    }
}
