#include <bits/stdc++.h>
using namespace std;
struct Rule { string x,y; int a,m,hit; };
string unhex(const string& h){ string z; for(size_t i=0;i<h.size();i+=2)z+=char(stoi(h.substr(i,2),nullptr,16));return z;}
int band=0;
int head(int m){return 3*(m==4?(band?20:12):(m==13?16:12)+band*2);}
int body(const Rule& r){return r.m==4 ? 32-8*r.y.size() : 39;}
// Inverse traversal from every possible right boundary. See PERIOD.md.
void joinSearch(const vector<Rule>& all,bool rev,int cap){
    using Index=unordered_map<string,vector<Rule>>;
    Index full,part;
    struct State{string q;int a,m,seen,t;};
    unordered_map<string,int> dist;
    vector<vector<State>> by(cap+1);
    int first=8+head(4)+36;
    array<int,3> ans{cap+1,cap+1,cap+1};
    auto put=[&](string q,const Rule& e,int p,int seen,int t) {
        if(p>cap)return;
        // The opening step cannot share the marked run.
        if(!seen && p+first+39+(e.a==30?0:head(13)+36)>cap)return;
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
                int rt=(t+extra(r))%3;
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
                unsigned c=(unsigned char)x[0];
                if(((n==2&&c>=194&&c<=223)||(n==3&&c>=224&&c<=239)||(n==4&&c>=240&&c<=244))
                        && all_of(x.begin()+1,x.end(),[](unsigned char v){return (v&192)==128;})){
                    if(rev)reverse(x.begin(),x.end());
                    visit({x,x,26,4,0});
                }
            }
        }
    }
    cout<<"result "<<rev<<" "<<cap<<" "<<visits[0]<<" "<<visits[1]<<" "<<ans[0]<<" "<<ans[1]<<" "<<ans[2]<<endl;
}
int main(int argc,char**argv) {
    assert(argc==3);
    band=stoi(argv[1]);
    vector<Rule> data;
    string x,y;int a,m,v,h;
    while(cin>>x>>y>>a>>m>>v>>h)data.push_back({unhex(x),unhex(y),a,m,h});
    assert(data.size()==182170);
    for(bool rev:{false,true})joinSearch(data,rev,stoi(argv[2]));
}
