// Shortest queue prefix for the direct three-d exit. See DIRECT16.md.
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <string_view>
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
int band=0;
bool price_ascii=false;
// Bit of each page that can end in that singleton or pair.
unsigned endings[65536],singletons[256];
int last_pair(const string& q) {
    return 256*(unsigned char)q[q.size()-2]+(unsigned char)q.back();
}
int header(int b) {
    int mode=b%16;
    if(mode==4)return band?20:12;
    assert(mode==8 || mode==13);
    return (mode==8?12:16)+2*band;
}
int activation(int a,int b) {
    return a==b ? 0 : header(b)+12*(a/16!=b/16);
}
string unhex(const string& src) {
    string q;
    for(size_t i=0;i<src.size();i+=2)
        q+=char(stoi(src.substr(i,2),nullptr,16));
    return q;
}
// At a bridge q+y=x+z with a whole x at the front of q, the
// remainder must be z without its final y. A hash collision can
// only add an exact lookup. Partial overlaps are tested separately.
size_t bucket(string_view s) {
    return hash<string_view>{}(s) & ((1U<<27)-1);
}
// A forward queue L and the later queue q obey L+Y=X+q.
// Here Y starts with the bridge into the reverse table. If q
// contains bytes of L, those bytes form a proper suffix of L.
// Use the same one-sided membership test as for the bridge.
vector<bool> suffix;
bool supported(string_view q,int p,int room) {
    int page=p/16;
    // From the bridge on, no change into p's page can fit.
    if(room>=12+header(p))return true;
    unsigned bit=1U<<page;
    while(room>=0) {
        int n=q.size(),len=1;
        if(n<=1)return true;
        unsigned char b=q.back();
        int cost=8;
        if(page==28 || page==20) {
            // Allow ambiguity between a low trail and ASCII, and
            // between a Shift JIS singleton and a two-byte trail.
            if(b<128 || (singletons[b]&bit))return true;
            len=2;
            cost=13;
        }else if(b<128){
            cost=3;
        }else if(page==29 || page==30) {
            len=2;
            cost=13;
        }else if(page==26) {
            // Walk backward over UTF-8 tails, including words outside
            // the catalogue. A partial leading word is free.
            int j=n;
            while(j>0 && (q[j-1]&192)==128 && n-j<4)--j;
            if(!j)return true;
            len=n-j+1;
            int hi=(unsigned char)q[j-1];
            if(len<2 || len>4 || (len==2 ? hi<194 || hi>223 :
                 len==3 ? hi<224 || hi>239 : hi<240 || hi>244))return false;
            cost=8*len;
        }else if(!(singletons[b]&bit))return false;
        if(n<=len)return true;
        if(len==2 && page!=26 &&
           !(endings[256*(unsigned char)q[n-2]+b]&bit))return false;
        q.remove_suffix(len);
        // This could be the bridge itself, whose data is already
        // paid by the crossing step. Otherwise spend its data now.
        if(suffix[bucket(q)])return true;
        room-=cost;
    }
    return false;
}
template<class F>
void neighbors(const Table& idx,const string& q,bool rev,F consume,const vector<bool>* possible=nullptr,int budget=100) {
    int n=q.size();
    // In the ASCII extension, omit the labels of ASCII groups but pay
    // their minimum data rates. Older replays use free rotations.
    unsigned char low=rev?q.back():q.front();
    int fee=0;
    if(price_ascii && low<128){
        if(low>='0' && low<='9')fee=3;
        else if((low>='A' && low<='Z') || string_view(" $%*+-./:").find(low)!=string_view::npos)fee=5;
        else fee=8;
    }
    if(low<128)
        consume(rev?q.substr(n-1)+q.substr(0,n-1):q.substr(1)+q.substr(0,1),0,fee);
    if(budget<8)return;
    for(int i=1;i<=min(n,3);i++) {
        auto it=idx.exact.find(rev?q.substr(n-i):q.substr(0,i));
        if(it==idx.exact.end())continue;
        string rem=rev?q.substr(0,n-i):q.substr(i);
        if(possible && !(*possible)[bucket(rem)])continue;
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
        if(rev && price_ascii && !supported(q,p,cap-c))return;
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
            },nullptr,cap-c);
        }
    }
    cout<<(rev?"Reverse ":"Forward ")<<best.size()<<" queues, "<<visits<<" states"<<endl;
    return best;
}
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    int bound=stoi(argv[2]),split;
    switch(bound){
        case 196:split=112;break;
        case 233:split=128;break;
        case 234:band=2;split=134;break;
        case 268:split=158;break;
        case 302:band=1;split=161;break;
        case 304:band=2;split=163;break;
        default:return 2;
    }
    price_ascii=bound>=268;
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
        if(y.size()==1)singletons[(unsigned char)y.back()] |= 1U<<p;
        else if(y.size()==2)endings[last_pair(y)] |= 1U<<p;
        else assert(p==26);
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
    if(price_ascii){
        suffix.resize(1U<<27);
        for(auto& [q,row]:left)for(size_t j=1;j<q.size();j++)
            suffix[bucket(string_view(q).substr(j))]=true;
    }
    Rows right=search(r,targets,bound-split,true,bound);
    vector<bool> possible(1U<<27);
    for(auto& [q,row]:right)for(size_t i=1;i<=min(q.size(),size_t(4));i++)
        possible[bucket(string_view(q).substr(0,q.size()-i))]=true;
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
        },&possible);
    }
    cout<<"Minimum price through the S opening, including penalty "<<result<<endl;
    return result!=bound;
}
