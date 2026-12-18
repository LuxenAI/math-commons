// Search the two ends of a strict native shift by exact integer charge.
#include <algorithm>
#include <string>
#include <cassert>
#include <cstdint>
#include <iostream>
#ifdef NDEBUG
#error Enable assertions for the cost certificate
#endif
#include <unordered_map>
#include <vector>
using namespace std;
using U = uint64_t;
using C = uint16_t;
using I = uint32_t;
constexpr int Max = 80;
struct Queue {
    C a[Max];
    int n;
    C tag;
    C prefix() const { return tag>>6; }
};
struct Row { C x,y,tag; };
using Rules = unordered_map<U,vector<Row>>;
Rules forward_rules,reverse_rules;
U rulekey(int p,int x,int y=0){return U(p)<<32 | U(x)<<16 | y;}
U mix(U v){
    v ^= v>>30; v*=0xbf58476d1ce4e5b9ULL;
    v ^= v>>27; v*=0x94d049bb133111ebULL;
    return v^(v>>31);
}
U hashq(const Queue& q) {
    U a = q.prefix()+1031;
    for (int i=0;i<q.n;i++) a=a*65537+q.a[i];
    return mix(a);
}
struct Entry { I pos; C tag,d; };
// Intern full queue tuples without relying on a fingerprint match.
// The length precedes its characters in pool.
struct Layer {
    vector<I> slots;
    vector<Entry> data;
    vector<C> pool;
    Layer():slots(1<<19){data.reserve(1<<16);data.emplace_back();}
    bool same(I id,const Queue& q) const {
        const Entry& a=data[id];
        return a.tag==q.tag && pool[a.pos]==q.n &&
            equal(q.a,q.a+q.n,pool.begin()+a.pos+1);
    }
    Queue get(I id) const {
        Queue q{};
        auto &a=data[id]; q.n=pool[a.pos];q.tag=a.tag;
        copy_n(pool.begin()+a.pos+1,q.n,q.a);
        return q;
    }
    I slot(const Queue& q,U hash) const {
        I i=mix(hash^q.tag)&(slots.size()-1);
        while(slots[i] && !same(slots[i],q)) i=(i+1)&(slots.size()-1);
        return i;
    }
    I relax(const Queue& q,U hash,int d) {
        I i=slot(q,hash);
        if(I id=slots[i]){
            if(data[id].d<=d) return 0;
            data[id].d=d;
            return id;
        }
        assert(pool.size()+q.n+1<(1ULL<<32));
        I id=data.size();slots[i]=id;
        data.push_back({I(pool.size()),q.tag,C(d)});
        pool.push_back(q.n);
        pool.insert(pool.end(),q.a,q.a+q.n);
        if(10*data.size()>7*slots.size()){
            slots.assign(slots.size()*2,0);
            for(I j=1;j<data.size();j++){
                Queue u=get(j);slots[slot(u,hashq(u))]=j;
            }
        }
        return id;
    }
};
#ifdef NATIVE_DEFICIT
// 20 is Kanji, 29 and 30 are forced Hanzi pages, 31 is undecided.
// The opener is Hanzi, so it contributes zero to both charges.
int merged_cost,kanji_cost;
int opener(){return 0;}
int charge(C from,C& to){
    int i=from&63,j=to&63;
    if(!i || (i==20)!=(j==20) || (i!=j && i!=31 && j!=31))
        return j==20?kanji_cost:0;
    // A compatible cell extends the aligned segment. A newly forced
    // page resolves an undecided segment in either direction of search.
    if(j==31)to=(to&~63)|i;
    return merged_cost;
}
#else
// The optional third command-line argument switches to a charge of
// one per assignment run plus this much per within-mode split.
int split_price=-1;
int opener(){return split_price<0?258:1;}
int charge(C a,C b){
    if(!(a&63)) return 0; // Reverse from terminal.
    // Bit 0 identifies Hanzi. Bits 1..5 give the page. The prefix
    // above them is stored exactly but plays no part in the charge.
    bool same=!((a^b)&1), change=(a^b)&62;
    if(split_price>=0) return change*(1+split_price*same);
    return 91*same+258*change+((a&1)?387:301)*(same&&change);
}
#endif
template<class Visit>
void next(const Queue& u,bool rev,Visit f){
    int p=u.prefix(), n=u.n;
    Queue v;
    if(!rev){
        auto it=forward_rules.find(rulekey(p,n?u.a[0]:0));
        if(it==forward_rules.end())return;
        int m=max(n-1,0);
        copy_n(u.a+1,m,v.a);
        for(Row a:it->second){
            v.n=m;v.tag=a.tag;
            if(a.x)v.a[v.n++]=a.x;
            if(a.y)v.a[v.n++]=a.y;
            f(v);
        }
    } else {
        copy_n(u.a,n,v.a+1);
        for(int k=0;k<=min(n,2);k++){
            int m=n-k;
            auto it=reverse_rules.find(rulekey(p,k?u.a[m]:0,k==2?u.a[m+1]:0));
            if(it==reverse_rules.end())continue;
            for(Row a:it->second){
                if(!a.x && m)continue;
                v.tag=a.tag;v.a[0]=a.x;v.n=m+int(a.x!=0);
                f(v);
            }
        }
    }
}
// Forward hashes may only cause a false meeting, never hide one.
vector<U> cut;
#ifdef NATIVE_DEFICIT
vector<U> possible(1U<<18);
#else
vector<U> possible(1U<<22);
#endif
bool overlaps(U key) {
    if (!(possible[(key>>6)&(possible.size()-1)] & (U(1)<<(key&63)))) return false;
    return binary_search(cut.begin(),cut.end(),key);
}
void reach(bool reverse,int bound){
    Layer layer;
    vector<vector<I>> bucket(bound);
    Queue u;u.n=!reverse;u.a[0]=177;u.tag=reverse?0:31;
    int start=reverse?0:opener();
    bucket[start].push_back(layer.relax(u,hashq(u),start));
    int largest=0;
    size_t processed=0;
    for(int d=start;d<bound;d++){
        auto& t=bucket[d];
        for(size_t i=0;i<t.size();i++){
            I id=t[i];if(layer.data[id].d<d)continue;
            Queue q=layer.get(id);
            assert(layer.data[id].d==d && q.n<Max);
            ++processed; largest=max(largest,q.n);
            if(!reverse)assert(q.n || q.prefix());
            else assert(!overlaps(hashq(q)));
#ifdef NATIVE_DEFICIT
            next(q,reverse,[&](Queue& v){
#else
            next(q,reverse,[&](const Queue& v){
#endif
                int cost=d+charge(q.tag,v.tag);
                if(cost<bound) {
                    I key=layer.relax(v,hashq(v),cost);
                    if(key)bucket[cost].push_back(key);
                }else if(!reverse)cut.push_back(hashq(v));
            });
        }
        vector<I>().swap(t);
    }
    assert(processed+1==layer.data.size());
    cout<<(reverse?"suffix":"prefix")<<" bound "<<bound<<" labels "<<layer.data.size()-1
        <<" peak "<<largest<<endl;
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
#ifdef NATIVE_DEFICIT
    assert(argc==5);
    merged_cost=stoi(argv[3]);kanji_cost=stoi(argv[4]);
    assert(merged_cost>=kanji_cost && kanji_cost>=0 && merged_cost<65535);
    int p,r,s,count=0;C c,x,y;
    while(cin>>p>>c>>r>>x>>y>>s){
        assert(p<369 && r<369 && (s==20 || (s>=29 && s<=31)));
        ++count;
        forward_rules[rulekey(p,c)].push_back({x,y,C(r*64+s)});
        reverse_rules[rulekey(r,x,y)].push_back({c,0,C(p*64+s)});
    }
    assert(count==128035 && cin.eof());
#else
    int p,r,e,m,count=0;C c,x,y;
    while(cin>>p>>c>>r>>x>>y>>e>>m){
        assert(p<369 && r<369 && e>=1 && e<=30 && (m==8||m==13));
        ++count; int s=2*e+(m==13);
        forward_rules[rulekey(p,c)].push_back({x,y,C(r*64+s)});
        reverse_rules[rulekey(r,x,y)].push_back({c,0,C(p*64+s)});
    }
    assert(count==167358 && cin.eof() && (argc==3||argc==4));
    if(argc==4){
        split_price=stoi(argv[3]);
        assert(split_price>=0 && split_price<65535);
    }
#endif
    int a=stoi(argv[1]),b=stoi(argv[2]);
    assert(a>opener() && b>0 && max(a,b)<65535);
    reach(false,a);
    sort(cut.begin(),cut.end());
    cut.erase(unique(cut.begin(),cut.end()),cut.end());
    cout<<"cut "<<cut.size()<<endl;
    for(U key:cut) possible[(key>>6)&(possible.size()-1)] |= U(1)<<(key&63);
    reach(true,b);
    cout<<"total "<<a+b<<endl;
}
