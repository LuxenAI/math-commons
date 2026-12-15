// Shortest queue prefix for the direct three-d exit. See DIRECT16.md.
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

constexpr int S=30*16+13;
struct Rule {string out; int page,fee;};
using Index=unordered_map<string,vector<Rule>>;
struct Table {Index exact, overlap;};
// A label is 16 times the active ECI plus the mode indicator.
using Path=pair<int,int>;
using Rows=unordered_map<string,vector<Path>>;
int activation(int a,int b) {
    return a==b ? 0 : (b%16==13 ? 16:12)+12*(a/16!=b/16);
}
string unhex(const string& src) {
    string q;
    for(size_t i=0;i<src.size();i+=2)
        q+=char(stoi(src.substr(i,2),nullptr,16));
    return q;
}
template<class F>
void neighbors(const Table& idx,const string& q,bool rev,F consume) {
    int n=q.size();
    // Dropping ASCII headers allows an arbitrary free low-byte rotation.
    if ((unsigned char)(rev?q.back():q.front()) <128)
        consume(rev?q.substr(n-1)+q.substr(0,n-1):q.substr(1)+q.substr(0,1),0,0);
    for(int i=1;i<=min(n,3);i++) {
        auto it=idx.exact.find(rev?q.substr(n-i):q.substr(0,i));
        if(it==idx.exact.end())continue;
        string rem=rev?q.substr(0,n-i):q.substr(i);
        for(auto& w:it->second)
            consume(rev?w.out+rem:rem+w.out,w.page,w.fee);
    }
    // In q+y=x+r the base word may reach into y.
    auto it=idx.overlap.find(q);
    if(it!=idx.overlap.end())
        for(auto& w:it->second)consume(w.out,w.page,w.fee);
    // Include identities outside the catalogue, relaxing UTF-8 validity.
    for(int i=2;i<=min(4,n);i++) {
        int j=rev?n-i:0;
        int lead=(unsigned char)q[j];
        if(i==2 ? lead<194||lead>223 :
           i==3 ? lead<224||lead>239 : lead<240||lead>244)continue;
        bool valid=true;
        for(int k=1;k<i;k++)if((q[j+k]&192)!=128)valid=false;
        if(valid) consume(rev?q.substr(n-i)+q.substr(0,n-i):q.substr(i)+q.substr(0,i),26*16+4,8*i);
    }
}
Rows search(const Table& index,const vector<Rule>& starts,int cap,bool rev,int bound) {
    vector<vector<pair<string,int>>> todo(cap+1);
    Rows best;
    auto add=[&](const string& q,int p,int c) {
        if(c>cap)return;
        // A prefix starts with at least one declaration and data
        // header and pays at least twelve bits per unit of growth.
        if(rev && int(q.size())*12+24+c>bound)return;
        auto& row=best[q];
        for(auto& [a,b]:row)if(a==p) {
            if(b<=c)return;
            b=c;
            todo[c].emplace_back(q,p);return;
        }
        row.emplace_back(p,c);todo[c].emplace_back(q,p);
    };
    for(auto& r:starts)add(r.out,r.page,r.fee);
    int visits=0;
    for(int c=0;c<=cap;c++) {
        auto& bin=todo[c];
        while(!bin.empty()) {
            auto [q,p]=bin.back();bin.pop_back();
            auto& row=best.at(q);
            if(find(row.begin(),row.end(),Path{p,c})==row.end())continue;
            ++visits;
            neighbors(index,q,rev,[&](const string& z,int g,int d){
                add(z,g?g:p,c+d+(g?(rev?activation(g,p):activation(p,g)):0));
            });
        }
    }
    cout<<(rev?"Reverse ":"Forward ")<<best.size()<<" queues, "<<visits<<" states"<<endl;
    return best;
}
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    int bound=stoi(argv[2]),split=bound==196 ? 112:128;
    if(bound!=196 && bound!=233)return 2;
    int lines=0;
    string a,b;
    int p,m,v,h;
    Table f,r;
    vector<Rule> starts;
    while(cin>>a>>b>>p>>m>>v>>h) {
        ++lines;
        if(!p)continue;
        string x=unhex(a),y=unhex(b);
        int g=p*16+m,c=m==4?8*y.size():13;
        assert(!x.empty()&&!y.empty()&&max(x.size(),y.size())<=3);
        assert(c>=12*(int(y.size())-int(x.size())));
        // First step from alignment or a strict crossing.
        for(int j=0;j+int(x.size())<int(y.size());j++)
            if(y.substr(j,x.size())==x)starts.push_back({y.substr(j+x.size()),g,c+activation(0,g)});
        f.exact[x].push_back({y,g,c});
        r.exact[y].push_back({x,g,c});
        for(size_t j=1;j<min(x.size(),y.size());j++) {
            if(x.substr(x.size()-j)!=y.substr(0,j))continue;
            string q=x.substr(0,x.size()-j),z=y.substr(j);
            f.overlap[q].push_back({z,g,c});
            r.overlap[z].push_back({q,g,c});
        }
    }
    assert(lines==182170 && !starts.empty());
    vector<Rule> targets;
    map<string,int> target;
    ifstream input(argv[1]);
    int penalty;
    while(input>>a>>penalty) {
        assert(penalty>=0);
        string t=unhex(a);
        target[t]=penalty;
        targets.push_back({t,S,penalty});
    }
    if(!input.eof() || target.size()!=stoul(argv[3]) || target.empty())return 3;
    // Join a prefix up to split, one additional scalar, then a tail
    // priced backward. Include the zero-additional-scalar case too.
    Rows left=search(f,starts,split,false,bound);
    Rows right=search(r,targets,bound-split,true,bound);
    int result=100000;
    for(auto& [q,row]:left) {
        if(target.count(q))
            for(auto [p,c]:row)result=min(result,c+activation(p,S)+target.at(q));
        neighbors(f,q,false,[&](const string& z,int g,int d){
            auto it=right.find(z);
            if(it==right.end())return;
            for(auto [p,c]:row)for(auto [a,b]:it->second){
                int cost=c+d+b+(g?activation(p,g)+activation(g,a):activation(p,a));
                result=min(result,cost);
            }
        });
    }
    cout<<"Minimum price through the S opening, including penalty "<<result<<endl;
    return result!=bound;
}
