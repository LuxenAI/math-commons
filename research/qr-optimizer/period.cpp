#include <bits/stdc++.h>
using namespace std;
struct Rule { string x,y; int a,m,hit; };
string unhex(const string& h){ string z; for(size_t i=0;i<h.size();i+=2)z+=char(stoi(h.substr(i,2),nullptr,16));return z;}
int band=0;
int excess=0,only=-1;
int head(int m){return 3*(m==4?(band?20:12):(m==13?16:12)+band*2);}
int body(const Rule& r){return r.m==4 ? 32-8*r.y.size() : 39;}
bool utfShape(const string& x){
    int n=x.size();
    unsigned c=(unsigned char)x[0];
    return ((n==2 && c>=194 && c<=223) || (n==3 && c>=224 && c<=239) ||
            (n==4 && c>=240 && c<=244)) &&
            all_of(x.begin()+1,x.end(),[](unsigned char v){return (v&192)==128;});
}

// List shortest retained intervals, or a prescribed range above them. The inverse search priced
// the first label of each suffix as a fresh opening. Discount that
// opening if the chosen prefix shares its mode or assignment.
string hexes(const string& x) {
    ostringstream out;
    for(unsigned char c:x) out<<hex<<setw(2)<<setfill('0')<<int(c);
    return out.str();
}

void equality(const vector<Rule>& all,const unordered_map<string,int>& dist,
              const array<int,3>& best,bool back=false){
    map<pair<int,int>,vector<Rule>> labels;
    unordered_set<string> listed;
    for(auto& r:all) if(r.a || back){
        labels[{r.a,r.m}].push_back(r);
        if(r.a==26 && r.x==r.y)listed.insert(r.x);
    }
    auto opening=[](int a,int m,int b,int n){
        return (a!=b && b!=0)*36+(a!=b || m!=n)*head(n);
    };
    auto describe=[](const Rule& r){
        return " "+to_string(r.a)+"."+to_string(r.m)+"="+hexes(r.x)+"/"+hexes(r.y);
    };
    int calls=0;
    auto walk=[&](auto&& self,const string& q,int a,int m,int p,int t,
                  bool mark,const string& path)->void{
        // Fail explicitly if any zero-price cycle becomes reachable.
        if(++calls>3500000)throw runtime_error("Recheck equality traversal");
        for(const auto& [modes,words]:labels){
            auto [b,n]=modes;
            if(!a && b)continue;
            int fee=opening(a,m,b,n);
            auto it=dist.find(q+char(b)+char(n)+char(t+mark*3));
            if(it==dist.end())continue;
            int remaining=p-fee+opening(-1,-1,b,n);
            if(it->second>remaining || (!excess && it->second!=remaining))continue;
            // Check the first possible ASCII rotation, even if no
            // non-rotating completion is known. Inverse distances already
            // permit free rotations on the way to the chosen next label.
            if((unsigned char)q.front()<128 && it->second+24<=remaining)
                throw runtime_error("A low queue can afford an ASCII rotation");
            auto visit=[&](const Rule& r){
                if(p<fee+body(r) || (r.hit && !mark))return;
                string z=q+r.y;
#ifdef QR_PERIOD_TWO
                int left=t-(r.m==4?int(r.y.size())-1:0);
                if(left<0)return;
#else
                int left=(t+3-(r.m==4?(int(r.y.size())-1)%3:0))%3;
#endif
                if(z.size()<=r.x.size()){
                    if(p==fee+body(r) && r.x.starts_with(z) && !left && !mark)
                        cout<<"path "<<path<<describe(r)<<" "<<r.x.size()-z.size()<<endl;
                }else if(z.starts_with(r.x)){
                    auto next=[&](bool still){
                        self(self,z.substr(r.x.size()),b,n,p-fee-body(r),left,still,path+describe(r));
                    };
                    next(mark);
                    if(r.hit)next(false);
                }
            };
            for(auto& r:words)visit(r);
            if(b==26)for(int k=2;k<=min(int(q.size()),4);k++){
                auto x=q.substr(0,k);
                if(utfShape(back?string(x.rbegin(),x.rend()):x) && !listed.contains(x))visit({x,x,26,4,0});
            }
        }
    };
    for(auto& r:all) if(r.a && r.y.size()>r.x.size()){
        for(size_t i=0;i+r.x.size()<r.y.size();i++) if(r.y.substr(i,r.x.size())==r.x){
            assert(!r.hit);
            for(int j=excess?0:1;j<3;j++)for(int delta=0;delta<=3*excess;delta+=3){
                if(only>=0 && only!=j)continue;
#ifdef QR_PERIOD_TWO
                // With at most two extra bytes, j and every suffix
                // count are exact. No reduction modulo three is needed.
                int t=j-(r.m==4?int(r.y.size())-1:0);
                if(t<0)continue;
#else
                int t=(j+3-(r.m==4?int(r.y.size())-1:0))%3;
#endif
                string tag=excess?to_string(j)+"+"+to_string(delta)+" ":"";
                walk(walk,r.y.substr(i+r.x.size()),r.a,r.m,
                     best[j]+delta-body(r)-opening(-1,-1,r.a,r.m),t,true,tag+to_string(i)+describe(r));
            }
        }
    }
    cout<<"calls "<<calls<<endl;
}

#ifdef QR_PERIOD_PHASE
#include "phase_prefix.inc"
#elif defined(QR_PERIOD_EARLY)
#include "period_early.inc"
#endif

// Inverse traversal from every possible right boundary. See PERIOD.md.
void joinSearch(const vector<Rule>& all,bool rev,int cap){
    using Index=unordered_map<string,vector<Rule>>;
    Index full,part;
    struct State{string q;int a,m,seen,t;};
    unordered_map<string,int> dist;
    vector<vector<State>> by(cap+1);
#ifdef QR_PERIOD_PHASE
    PhasePrefix early;
    early.compute(all,rev);
#elif defined(QR_PERIOD_EARLY)
    Early early;
    early.compute(all,rev);
#endif
    int first=8+head(4)+36;
    array<int,3> ans{cap+1,cap+1,cap+1};
    auto put=[&](string q,const Rule& e,int p,int seen,int t) {
        if(p>cap)return;
#if defined(QR_PERIOD_TWO) && defined(QR_PERIOD_GROW)
        // The prefix can increase the lead by at most one per
        // extra Byte byte and one per native cell. See PERIOD_STRICT.md.
        int rem=2-t;
        int need=max(int(q.size())-rem, int(!seen));
        int cost=39*need;
        if(int(q.size())>rem)cost+=(rem==1?16:rem==2?8:0);
        if(!seen)cost+=36+head(8)+(e.a==30?0:head(13)+36);
        if(p+cost>cap)return;
#endif
        // The opening step cannot share the marked run.
        if(!seen && p+first+39+(e.a==30?0:head(13)+36)>cap)return;
#ifdef QR_PERIOD_PHASE
        if(!early.possible(q,e.a,cap-p,seen))return;
#elif defined(QR_PERIOD_EARLY)
        if(!seen && !early.possible(q,e.a,cap-p))return;
#endif
        string key=q+char(e.a)+char(e.m)+char(3*seen+t);
        auto [it,fresh]=dist.emplace(key,p);
        if(!fresh && it->second<=p)return;
        it->second=p;
        by[p].push_back({q,e.a,e.m,seen,t});
    };
    auto extra=[](const Rule& e){return e.m==4?int(e.y.size())-1:0;};
    for(auto r:all){
        if(!rev&&!r.a)continue;
        auto&x=r.x;auto&y=r.y;
        if(rev){ reverse(x.begin(),x.end());reverse(y.begin(),y.end()); }
        assert(x.size()<=3 && y.size()<=3 && !x.empty() && !y.empty());
        full[y].push_back(r);
        for(size_t i=1;i<y.size();i++)part[y.substr(i)].push_back(r);
        // At the last step x contains the expanded word, with
        // at least one unmatched byte before it and at most one after.
        for(size_t i=1;i+y.size()<=x.size();i++)if(x.substr(i,y.size())==y){
            assert(!r.hit);
            put(x.substr(0,i),r,body(r)+head(r.m)+36*bool(r.a),0,extra(r)%3);
        }
    }
    int visits[2]={};
    for(int p=0;p<=cap;p++){
        // Zero-price edges can add states to the same bucket.
        for(size_t j=0;j<by[p].size();j++){
            auto [q,a,m,hit,t]=by[p][j];
            if(dist.at(q+char(a)+char(m)+char(3*hit+t))!=p)continue;
            visits[hit]++;
            if((unsigned char)q.back()<128)
                put(q.substr(q.size()-1)+q.substr(0,q.size()-1),{"","",a,m,0},p,hit,t);
            // Solve x + q = previous + y for the new front.
            auto visit=[&](const Rule& r){
                if(a&&!r.a)return; // 0 can only finish the reversed interval
                int cost=p+body(r);
                if(a!=r.a)cost+=36;
                if(a!=r.a||m!=r.m)cost+=head(r.m);
                if(cost>cap)return;
                string z=r.x+q;
#ifdef QR_PERIOD_TWO
                int rt=t+extra(r);
                if(rt>2)return;
#else
                int rt=(t+extra(r))%3;
#endif
                if(z.size()<=r.y.size()){
                    if(hit && (z==r.y || (z.size()==2 && r.y.size()==3 && r.y.ends_with(z)))){
                        ans[rt]=min(ans[rt],cost);
                    }
                } else if(z.ends_with(r.y))put(z.substr(0,z.size()-r.y.size()),r,cost,hit||r.hit,rt);
            };
            if(auto it=part.find(q);it!=part.end()) for(auto& r:it->second)visit(r);
            for(size_t n=1;n<=min(q.size(),size_t(3));n++)
                if(auto it=full.find(q.substr(q.size()-n));it!=full.end())for(auto& r:it->second)visit(r);
            // Unlisted UTF-8 identities cannot have proper self-overlap.
            // A superset of valid lead bytes and continuations suffices.
            for(int n=2;n<=min(int(q.size()),4);n++){
                string x=q.substr(q.size()-n);
                if(rev)reverse(x.begin(),x.end());
                if(utfShape(x)){
                    if(rev)reverse(x.begin(),x.end());
                    visit({x,x,26,4,0});
                }
            }
        }
    }
    cout<<"result "<<rev<<" "<<cap<<" "<<visits[0]<<" "<<visits[1]<<" "<<ans[0]<<" "<<ans[1]<<" "<<ans[2]<<endl;
#ifdef QR_PERIOD_BOTH
    if(rev){
        auto flipped=all;
        for(auto& r:flipped){
            reverse(r.x.begin(),r.x.end());
            reverse(r.y.begin(),r.y.end());
        }
        assert(excess && only==-1);
        int top=cap-3*excess;
        equality(flipped,dist,{top-8,top-16,top},true);
    }
#endif
    if(!rev){
        // The cap includes the score of each extra bit.
        // Residues 0 and 1 are lower by 8 and 16 points.
        int top=cap-3*excess+(only==1?16:only==0?8:0);
        if(excess)equality(all,dist,{top-8,top-16,top});
        else equality(all,dist,ans);
    }
}
int main(int argc,char**argv) {
    assert(argc==3 || (argc==4 && string(argv[3])=="--gap") ||
           ((argc==5 || argc==6) && string(argv[3])=="--tier"));
    excess=argc==3?0:argc==4?7:stoi(argv[4]);
    if(argc==6)only=stoi(argv[5]);
    assert(excess>=0 && excess<=43 && only>=-1 && only<3);
    band=stoi(argv[1]);
    assert(0<=band && band<3);
    assert(stoi(argv[2])==(band==0?530:band==1?608:614)+3*excess-(only==1?16:only==0?8:0));
    vector<Rule> data;
    string x,y;int a,m,v,h;
    while(cin>>x>>y>>a>>m>>v>>h)data.push_back({unhex(x),unhex(y),a,m,h});
    assert(data.size()==182170);
    for(bool rev:{false,true})joinSearch(data,rev,stoi(argv[2]));
}
