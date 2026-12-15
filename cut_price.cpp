// Shortest intervals with an isolated header or unrestricted endpoints.
// See CUT_PRICE.md, KANJI_CUT.md and UNIT_FLOOR.md.
#include <algorithm>
#include <stdexcept>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
struct Rule {
    string x,y;
    int a,m,hit;
};
static string unhex(const string& h) {
    string z;
    for(size_t j=0;j<h.size();j+=2) z+=char(stoi(h.substr(j,2),nullptr,16));
    return z;
}
using Index=unordered_map<string,vector<Rule>>;
int band=0;
bool unrestricted=false, relaxed=false;
bool kanji=false, allowCross=false, unitBytes=false;
int endpoint() {return kanji ? 20 : 29;}
int header(int m) {
    if(m==4) return band ? 20 : 12;
    return (m==13?16:12)+2*band;
}
struct Node { string q; int a,m,hit; };
int cap=104;
// Enumerate all terminal leads for the specified final Byte assignment.
// Charge the suffix without its very first opening.
using Prices=unordered_map<string,int>;
Prices invert(const vector<Rule>& data,bool rev) {
    Index whole,partial;
    vector<vector<Node>> by(cap+1);
    Prices dist,answer;
    auto put=[&](const string& q,const Rule& r,int cost) {
        string key=q+char(r.a)+char(r.m);
        auto [it,fresh]=dist.emplace(key,cost);
        if(!fresh) {
            if(it->second<=cost)return;
            it->second=cost;
        }
        by[cost].push_back({q,r.a,r.m,0});
    };
    for(auto r:data) {
        if(!r.a)continue;
        auto& x=r.x;
        auto& y=r.y;
        if(rev) { reverse(x.begin(),x.end());reverse(y.begin(),y.end()); }
        whole[y].push_back(r);
        for(size_t i=1;i<y.size();i++) partial[y.substr(i)].push_back(r);
        if(r.a==endpoint() && r.m==4)
            for(size_t i=1;i+y.size()<=x.size();i++)
                if((allowCross || i+y.size()==x.size()) && x.substr(i,y.size())==y)
                    put(x.substr(0,i),r,8*y.size());
    }
    for(int p=8;p<=cap;p++) for(auto& s:by[p]) {
        auto& r=s.q;
        if(dist.at(r+char(s.a)+char(s.m))!=p)continue;
        answer.emplace(r,p);
        if(p+8>cap)continue;
        auto visit=[&](const Rule& e) {
            int cost=p+(e.m==4?8*e.y.size():13)+(e.a==s.a && e.m==s.m?0:header(s.m))
                      +12*(e.a!=s.a);
            if(cost>cap)return;
            string z=e.x+r;
            if(z.size()>e.y.size() && z.ends_with(e.y))
                put(z.substr(0,z.size()-e.y.size()),e,cost);
        };
        if(auto it=partial.find(r);it!=partial.end()) for(auto& e:it->second) visit(e);
        for(size_t i=1;i<=min(r.size(),size_t(3));i++)
            if(auto it=whole.find(r.substr(r.size()-i));it!=whole.end())
                for(auto& e:it->second) visit(e);
        if(!unitBytes) for(int n=2;n<=4;n++){
            string z=r+r+r+r;
            z=z.substr(z.size()-n);
            if(kanji && band) {
                unsigned lead = (unsigned char)(rev?z.back():z.front());
                if(!((n==2&&194<=lead&&lead<=223)||(n==3&&224<=lead&&lead<=239)||(n==4&&240<=lead&&lead<=244)))continue;
            }
            visit({z,z,26,4,0});
        }
    }
    cout<<"inverse "<<rev<<" "<<dist.size()<<" "<<answer.size()<<endl;
    return answer;
}
void search(const vector<Rule>& data,bool rev,bool last,bool single=false) {
    int limit=238+4*(header(4)-12)+2*band;
    if(unrestricted && !unitBytes)limit=band?206+2*band:182;
    else if(unrestricted)limit=band?263+4*band:(relaxed?239:252);
    else if(unitBytes)limit=band?338+4*band:308;
    else if(kanji)limit=band?281+2*band:(allowCross?201:241);
    // Initial singleton Hanzi is cheaper as Byte at narrow widths.
    // Track the first step separately until the second word is seen.
    auto pending=[](int price){return unitBytes && !relaxed && !band && price==41;};
    Prices lower;
    if(last)lower=invert(data,rev);
    Index exact,part;
    vector<vector<Node>> by(limit+1);
    unordered_map<string,int> dist;
    int best=limit+1;
    auto put=[&](string q,const Rule& r,bool hit,int price) {
        // At t=2 one extra byte lies outside. The other is already
        // spent on the terminal ECI 29 word, which never enters put().
        if(single && r.m==4 && r.y.size()>1)return;
        int need=8*((int(q.size())+1)/2);
        if(last) {
            if(r.a==0) return;
            need=max(need,(kanji?8:16)+(r.a==endpoint() && r.m==4?0:header(4)+12*(r.a!=endpoint())));
        }
        if(!hit) {
            if(r.a==0) return;
            if(kanji && (band || unitBytes))
                need=max(need,13+(r.a==30?0:header(13)+12)+header(4)+20+12+min(header(4)+8,header(8)+13));
            else need=max(need,13+(r.a==30?0:header(13)+12)+header(4)+(last && !kanji?36:rev && !last?16:28));
        }
        if(price+need>=best) return;
        if(last && price+cap>=limit) {
            auto it=lower.find(q);
            if(it==lower.end() || price+it->second>=best) return;
        }
        string key=q+char(r.a)+char(r.m)+char(hit);
        if(unitBytes)key+=char(pending(price));
        auto [it,fresh]=dist.emplace(key,price);
        if(!fresh) {
            if(it->second<=price) return;
            it->second=price;
        }
        by[price].push_back({q,r.a,r.m,hit});
    };
    for(auto r:data) {
        auto& x=r.x;
        auto& y=r.y;
        if(rev) { reverse(x.begin(),x.end());reverse(y.begin(),y.end()); }
        if(!rev && r.a==0) continue;
        exact[x].push_back(r);
        for(size_t i=1;i<x.size();i++) part[x.substr(0,i)].push_back(r);
        if(!unrestricted && !last && (r.a!=29 || r.m!=4)) continue;
        int cost=(r.m==4?8*y.size():13)+(header(r.m))+(r.a?12:0);
        if(y.size()>x.size() && y.starts_with(x)) put(y.substr(x.size()),r,false,cost);
        if(y.size()==x.size()+2 && y.substr(1,1)==x) put(y.substr(2),r,false,cost);
    }
    long visits=0;
    for(int price=1;price<best;price++) {
        // A zero-cost ASCII rotation can append to this same bucket.
        for(size_t i=0;i<by[price].size();i++) {
            auto [q,e,m,hit]=by[price][i];
            string key=q+char(e)+char(m)+char(hit);
            if(unitBytes)key+=char(pending(price));
            if(dist.at(key)!=price) continue;
            visits++;
            if(unrestricted && (unsigned char)q[0]<128)
                put(q.substr(1)+q[0],{"","",e,m,0},hit,price);
            auto visit=[&](const Rule& r) {
                if(!e && r.a) return;
                int cost=price+(r.m==4?8*r.y.size():13)+
                    (e==r.a && m==r.m?0:header(r.m))+12*(e!=r.a && r.a);
                if(pending(price) && (r.a!=e || r.m!=m))cost+=13;
                if(cost>=best) return;
                string z=q+r.y;
                if(z.size()<=r.x.size()) {
                    if(!(hit || r.hit) || !r.x.starts_with(z)) return;
                    if(last && (r.a!=endpoint() || r.m!=4 || (!allowCross && z!=r.x)))return;
                    best=cost;
                } else if(z.starts_with(r.x))
                    put(z.substr(r.x.size()),r,hit||r.hit,cost);
            };
            if(auto it=part.find(q);it!=part.end()) for(auto& r:it->second) visit(r);
            for(size_t i=1;i<=min(q.size(),size_t(3));i++)
                if(auto it=exact.find(q.substr(0,i));it!=exact.end())
                    for(auto& r:it->second) visit(r);
            if(!unitBytes && price+16<best) for(int i=2;i<=4;i++) {
                string z=(q+q+q+q).substr(0,i);
                unsigned c=(unsigned char)(rev?z.back():z.front());
                if((i==2&&194<=c&&c<=223)||(i==3&&224<=c&&c<=239)||(i==4&&240<=c&&c<=244))
                    visit({z,z,26,4,0});
            }
        }

    }
    cout<<"result "<<rev<<" "<<last<<" "<<single<<" "<<visits<<" "<<dist.size()<<" "<<best<<endl;
}
int main(int argc,char** argv) {
    assert(argc==1 || argc==2);
    if(argc==2){
        string arg=argv[1];
        relaxed=arg=="unit-relaxed";
        allowCross=arg=="kanji-cross";
        if(relaxed)arg="unit-0";
        if(arg=="kanji" || allowCross)arg="kanji-0";
        if(arg.size()==1)arg="hanzi-"+arg;
        string prefix=arg.substr(0,arg.size()-1);
        assert(prefix=="kanji-" || prefix=="hanzi-" || prefix=="single-" ||
               prefix=="unit-" || prefix=="any-");
        unrestricted=prefix=="unit-" || prefix=="any-";
        unitBytes=prefix=="single-" || prefix=="unit-";
        kanji=prefix=="kanji-" || prefix=="single-";
        band=arg.back()-'0';
    }
    assert(0<=band && band<=2);
    if(band)cap=120;
    if(unitBytes)cap=band?124:110;
    vector<Rule> data;
    string u,v;
    int a,m,hit,mask;
    while(cin>>u>>v>>a>>m>>mask>>hit)
        data.push_back({unhex(u),unhex(v),a,m,hit});
    assert(data.size()==182170);
    if(unitBytes){
        erase_if(data,[](const Rule& r){return r.m==4 && r.y.size()>1;});
        assert(data.size()==51868);
    }
    for(bool rev:{false,true}) {
        if(!kanji)search(data,rev,false);
        if(!unrestricted)search(data,rev,true);
    }
    if(!kanji && !unrestricted)search(data,false,true,true);
}
