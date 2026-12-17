// Exclude every strict first-return shift with n+d <= 103 reaching
// five queued characters. No lead limit is assumed. Reuse the exact
// variable-length labels and local transitions from the cost-cut checker.
#include <fstream>
#include <deque>
// The original entry point uses C++'s implicit return from main.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_cost_main
#include "native_costcuts.cpp"
#undef main
#pragma GCC diagnostic pop

namespace {
constexpr int scale=100, split=4530, target=103*scale;
constexpr int flag=4, mode_mask=3;
int W[65536],P[512];

void read_data(const char* path){
    ifstream in(path);
    int a,z,count=0;
    assert(in>>a && a==scale);
    while(in>>a>>z){
        assert(a && -369<a && a<65536 && -2000<z && z<2000);
        int& value=a<0?P[-a]:W[a];
        assert(!value && z);
        value=z;
    }
    assert(in.eof());
    int p,c,r,x,y,m;
    while(cin>>p){
        assert(cin>>c>>r>>x>>y>>m);
        assert(0<=p && p<369 && 0<=r && r<369 && (m==8 || m==13));
        assert(0<=c && c<=65535 && 0<=x && x<=65535 && 0<=y && y<=65535);
        // Unchanged positions cancel. Both adjusted increments are
        // nonnegative whatever the neighboring mode.
        assert(P[r]+W[x]+W[y]-P[p]-W[c]<=scale);
        int mode=2+(m==13);
        forward_rules[rulekey(p,c)].push_back({C(x),C(y),C(r*64+mode)});
        reverse_rules[rulekey(r,x,y)].push_back({C(c),0,C(p*64+mode)});
        ++count;
    }
    assert(cin.eof() && count==127595);
}
int potential(const Queue& q){
    int z=P[q.prefix()];
    for(int i=0;i<q.n;i++)z+=W[q.a[i]];
    return z;
}
// A nonempty UTF-8 prefix must eventually have a matching past and
// future. Reject only if all continuations before depth 7 are dead.
bool alive(const Queue& q,bool rev,int depth=0){
    if(!q.prefix() || depth>=7 || q.n==Max)return true;
    bool ok=false;
    next(q,rev,[&](const Queue& r){if(!ok && alive(r,rev,depth+1))ok=true;});
    return ok;
}
// A crossing is keyed by the residual and the peak history. Save
// floor((F-split)/scale) in its low five bits. If F+G <= target that
// number cannot exceed floor((target-split-G)/scale). No price rounding
// or fingerprint collision can hide a necessary overlap.
constexpr U low_mask=31;
U fingerprint(U hash,int hit){return mix(hash^hit)&~low_mask;}
bool compatible(U key,int g){
    assert(g<=target-split);
    U index=key>>5;
    if(!(possible[(index>>6)&(possible.size()-1)] & (U(1)<<(index&63))))return false;
    auto it=lower_bound(cut.begin(),cut.end(),key);
    return it!=cut.end() && (*it&~low_mask)==key &&
           (*it&low_mask)<=U((target-split-g)/scale);
}

void explore(bool rev){
    int sign=rev?1:-1;
    int bound=rev?target+1-split:split;
    // Labels are exact. Only the disjointness test uses hashes, so
    // collisions can cause a failed assertion but never a false proof.
    Layer labels;
    labels.slots.assign(1u<<27,0);
    labels.data.reserve(52000000);
    labels.pool.reserve(360000000);
    vector<deque<I>> buckets(bound);
    Queue start{};
    start.n=!rev;start.a[0]=177;start.tag=rev?0:3;
    int initial=rev?0:scale-potential(start);
    assert(0<=initial && initial<bound);
    buckets[initial].push_back(labels.relax(start,hashq(start),initial));
    int peak=0;
    size_t total=0,hit=0,collisions=0;
    for(int d=initial;d<bound;d++){
        auto& layer=buckets[d];
        while(!layer.empty()){
            I id=layer.front();layer.pop_front();
            if(labels.data[id].d<d)continue;
            Queue q=labels.get(id);
            assert(labels.data[id].d==d && q.n<Max);
            int val=potential(q);
            ++total;peak=max(peak,q.n);hit+=bool(q.tag&flag);
            assert(rev || q.n || q.prefix());
            if(rev){
                U hash=hashq(q);
                // A marked prefix suffices for every suffix. An unmarked
                // prefix is relevant only if the suffix itself reached five.
                if(compatible(fingerprint(hash,flag),d) ||
                   ((q.tag&flag) && compatible(fingerprint(hash,0),d))){
                    if(collisions<5){
                        cerr<<"match "<<d<<" prefix "<<q.prefix()<<" flag "<<bool(q.tag&flag);
                        for(int i=0;i<q.n;i++)cerr<<" "<<q.a[i];
                        cerr<<endl;
                    }
                    ++collisions;
                }
            }
            next(q,rev,[&](Queue& v){
                // The local transition puts the prefix above bit 5.
                // Bits 0..1 store the mode, bit 2 the hit-five history.
                if((q.tag&flag) || v.n>=5)v.tag|=flag;
                int price=d+scale*(1+((q.tag&mode_mask)==(v.tag&mode_mask)))+sign*(potential(v)-val);
                assert(price>=d);
                if(price>=bound){
                    if(!rev){
                        U code=(price-bound)/scale;
                        assert(code<=low_mask);
                        cut.push_back(fingerprint(hashq(v),v.tag&flag)|code);
                    }
                    return;
                }
                if(!alive(v,rev))return;
                I key=labels.relax(v,hashq(v),price);
                if(key)buckets[price].push_back(key);
            });
            assert(labels.data.size()<51999000 && labels.pool.size()<359900000 && cut.size()<104999000);
        }
#ifdef SUM_PROGRESS
        if(d%100==0)cerr<<(rev?"R ":"F ")<<d<<" closed "<<total<<" seen "<<labels.data.size()-1<<" pool "<<labels.pool.size()<<" cut "<<cut.size()<<endl;
#endif
    }
    assert(total==labels.data.size()-1);
    cout<<(rev?"Reverse":"Forward")<<" exclusive bound "<<bound<<" labels "<<total
        <<" peak "<<peak<<" visited five "<<hit<<" matches "<<collisions<<endl;
    assert(!collisions);
}
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    assert(argc==2);read_data(argv[1]);
    cut.reserve(105000000);
    explore(false);
    sort(cut.begin(),cut.end());
    cut.erase(unique(cut.begin(),cut.end()),cut.end());
    cout<<"Crossing fingerprints "<<cut.size()<<endl;
    for(U key:cut){
        U index=key>>5;
        possible[(index>>6)&(possible.size()-1)]|=U(1)<<(index&63);
    }
    explore(true);
    return 0;
}
