// Finite search for the reversible paired-reader grammar.
// The input catalogue is exported by larger.py from the Python tables.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <deque>
#include <tuple>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;
using Mask=uint32_t;
struct Edge {
    string x,y;
    int page,mode;
    Mask mask;
    bool dot;
};
struct State {
    string r;
    Mask mask;
    int page,mode,first;
    bool dot,crossed;
    bool operator==(const State&) const = default;
};
struct Hash {
    size_t operator()(const State& s) const noexcept {
        uint64_t key=s.page+32*(s.mode+16*(s.first+16*(s.dot+2*s.crossed)));
        return hash<string>{}(s.r) ^ ((key+(uint64_t(s.mask)<<16))*11400714819323198485ull);
    }
};

static string unhex(const string& h) {
    string t;
    for(size_t i=0;i<h.size();i+=2)
        t+=char(stoi(h.substr(i,2),nullptr,16));
    return t;
}
#if defined(QR_BRIDGE)
constexpr bool bridge=true;
#else
constexpr bool bridge=false;
#endif
#if defined(QR_BRIDGE)
// See BRIDGE.md. In this run only the minimum score matters.
constexpr int scale=22, seamPrice=1, native=12, hanzi=16, byteHeader=12;
#elif defined(QR_MIXED)
constexpr int scale=5, seamPrice=369, native=12, hanzi=16, byteHeader=12;
#elif defined(QR_MIDDLE)
constexpr int scale=5, seamPrice=395, native=14, hanzi=18, byteHeader=20;
#else
constexpr int scale=4, seamPrice=369, native=12, hanzi=16, byteHeader=12;
#endif
constexpr int runPrice=8*(scale-1), change=native+12;
static int header(int m) {return m==13 ? hanzi : m==8 ? native : byteHeader;}
static int body(const Edge& t) {return t.mode==4 ? 8*int(t.y.size()) : 13;}
static int unitScore(const Edge& t,int step,bool join) {
    if constexpr(bridge) {
        int data=t.mode==4?90*int(t.y.size()-1):24;
        // The upper bound on 4X-3Z needs a two-byte surcharge
        // only when x can be native in the base spelling.
        bool eligible=t.x.size()==2 && (t.mask&((1u<<20)|(1u<<29)));
        int excess=int(t.x.size())-1-int(eligible);
        return scale*(step-body(t))+data+(join?120:0)+30*excess;
    }
    return scale*step-8*int(t.y.size())-(join?0:runPrice);
}
static int price(const State& s,const Edge& t) {
    return body(t)+(s.page==t.page && s.mode==t.mode?0:header(t.mode))
                  +(s.page!=t.page && t.page!=0?12:0);
}

struct Search {
    int dir,cap,budget;
    bool strong=false,periodic=false;
    // Lower cost of a possible suffix, indexed by pending word.
    struct Option {int page,mode,price;};
    unordered_map<string,vector<Option>> bounded;
    array<unordered_map<string,int>,31> same;
    void load(const string& path) {
        ifstream f(path);
        string kind,q;
        int d,a,b,v;
        while(f>>kind>>d>>q>>a>>b>>v) {
            if(d!=dir) continue;
            auto word=unhex(q);
            if(kind=="P") bounded[word].push_back({a,b,v});
            else if(kind=="S") same.at(a)[word]=v;
            else throw invalid_argument(kind);
        }
        if(!f.eof() || bounded.empty()) throw invalid_argument(path);
        strong=true;
    }
    bool possible(const State& s,int room,int left) const {
        if(room<=64) {
            auto it=bounded.find(s.r);
            if(it==bounded.end()) return false;
            for(auto t:it->second) {
                if(!s.page && t.page) continue;
                int open=(s.page!=t.page && t.page ? 12 : 0)
                     + (s.page!=t.page || s.mode!=t.mode ? header(t.mode) : 0);
                if(t.price+open<=room && scale*open<=left) return true;
            }
            return false;
        }
        if(s.r.size()<=3 && (s.page==0 || left<scale*(dir>0?change:byteHeader)) &&
           (s.page==0 || (s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24))) {
            const auto& tab=same[s.page];
            auto it=tab.find(s.r);
            return it!=tab.end() && it->second<=room;
        }
        return true;
    }
    unordered_map<string,vector<Edge>> exact,longer;
    array<unordered_map<string,vector<Edge>>,31> fixed,partial;
    vector<pair<Edge,string>> starts;
    using Row=unordered_map<State,int,Hash>;
    vector<Row> rows;
    // Past this point the unbounded calculation tracks only p modulo 8.
    static constexpr int seam=seamPrice;
    array<Row,8> reached;
    deque<tuple<State,int,int>> pending;
    using Terminal=array<int,6>;
    set<Terminal> terminals;
    set<int> can_end;
    uint64_t visited=0;
    Search(int d,int c,int b):dir(d),cap(c),budget(b),rows(c+1) {}

    void add(Edge t) {
        auto& x=t.x;
        auto& y=t.y;
        if (dir<0) {
            reverse(x.begin(),x.end());
            reverse(y.begin(),y.end());
        }
        if(t.page==0 && dir>0) return;
        if(x.size()>y.size() && (x.ends_with(y) ||
                (x.size()==y.size()+2 && x.substr(1,1)==y))) can_end.insert(t.page);
        if(bridge && (t.page==0 || (t.page>=3 && t.page<=18) || (t.page>=21 && t.page<=24))) {
            fixed[t.page][x].push_back(t);
            for(size_t i=1;i<x.size();++i) partial[t.page][x.substr(0,i)].push_back(t);
        }
        exact[x].push_back(t);
        for(size_t i=1;i<x.size();++i) longer[x.substr(0,i)].push_back(t);
        if(y.size()>x.size() && y.starts_with(x)) starts.emplace_back(t,y.substr(x.size()));
        if(y.size()==x.size()+2 && y.substr(1,1)==x) starts.emplace_back(t,y.substr(2));
    }
    // After the last declaration change a single-byte page cannot grow
    // the queue. Finish these subgraphs locally. Forgetting a finished
    // subgraph permits a repeated visit but cannot remove an edge.
    Row suffix;
    deque<pair<State,int>> local;
    bool lastPage(const State& s,int f) const {
        return bridge && s.dot && budget-f < scale*(dir>0?24:12)
               && (s.page==0 || (s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24));
    }
    static int bucket(int p) {return bridge?0:p%8;}
    void put(int p,int f,State s) {
        if(f>budget || (!periodic && p>cap)) return;
        int need=8*((int(s.r.size())+1)/2);
        if(!s.dot) {
            if(s.page==0) return;
            int open=13+(s.page==30?0:12+hanzi);
            need=max(need,open+(strong && dir<0?96:80));
            int dotCost=bridge?scale*(open-13)+24:scale*open-(16+runPrice);
            if (f+dotCost+scale*((strong || dir>0)?change:byteHeader)>budget) return;
        } else if(!can_end.contains(s.page)) {
            int extra=dir>0?change:byteHeader;
            if(f+scale*extra>budget) return;
            need+=extra;
        }
        if((!periodic && p+need>cap) ||
           (strong && s.dot && !possible(s,periodic?100000:cap-p,budget-f))) return;
        // ASCII transitions have zero relaxed price. Expand the entire
        // closure before visiting the row to keep row iteration stable.
        for(size_t i=0;i<s.r.size();++i) {
            bool folded=periodic && p>=seam;
            bool ending=lastPage(s,f);
            auto& target=ending?suffix:folded?reached[bucket(p)]:rows[p];
            auto [at,inserted]=target.emplace(s,f);
            if(!inserted) {
                if(at->second<=f) break;
                at->second=f;
            }
            if(ending) local.emplace_back(s,f);
            else if(folded) pending.emplace_back(s,bridge?seam:seam+(p-seam)%8,f);
            if((unsigned char)s.r.front()>=128) break;
            rotate(s.r.begin(),s.r.begin()+1,s.r.end());
        }
    }
    void visit(const State& s,int p,int f,const Edge& t) {
        if(!s.page && t.page) return;
        int step=price(s,t);
        int c=p+step;
        if(!periodic && c>cap) return;
        Mask common=s.mask&t.mask;
        int g=f+unitScore(t,step,common!=0);
        assert(g>=f);
        if(g>budget) return;
        string z=s.r+t.y;
        bool hit=s.dot||t.dot;
        if(t.x.size()>=z.size()) {
            if(hit && t.x.starts_with(z))
                terminals.insert({c,bridge?g:(scale-1)*c-g,s.first,t.mode,int(z==t.x),int(!s.crossed)});
        } else if(z.starts_with(t.x)) {
            put(c,g,{z.substr(t.x.size()),common?common:t.mask,t.page,t.mode,
                     s.first,hit,s.crossed});
        }
    }
    void advance(const State& s,int p,int f) {
        bool ending=lastPage(s,f);
        auto& extended=ending?partial[s.page]:longer;
        auto& byWord=ending?fixed[s.page]:exact;
        if(auto it=extended.find(s.r);it!=extended.end())
            for(auto& t:it->second) visit(s,p,f,t);
        for(size_t i=1;i<=min(size_t(3),s.r.size());++i) {
            auto it=byWord.find(s.r.substr(0,i));
            if(it!=byWord.end()) for(auto& t:it->second) visit(s,p,f,t);
        }
        // Permit a superset of UTF-8 identity rotations. Valid
        // non-ASCII UTF-8 units are exclusive to assignment 26.
        if(!ending && (periodic || p+16<=cap)) {
            string z;
            for(size_t i=0;i<4;++i) {
                z+=s.r[i%s.r.size()];
                if(!i) continue;
                auto a=(unsigned char)(dir>0?z.front():z.back());
                if((i==1 && a>=0xc2 && a<=0xdf) || (i==2 && a>=0xe0 && a<=0xef)
                     || (i==3 && a>=0xf0 && a<=0xf4))
                    visit(s,p,f,{z,z,26,4,Mask(1)<<26,false});
            }
        }
    }
    void run() {
        for(auto& [t,r]:starts) {
            int p=body(t)+header(t.mode)+(t.page?12:0);
            assert(!t.dot && !r.empty());
            bool cross=t.y.size()-t.x.size()!=r.size();
            put(p,unitScore(t,p,false),{r,t.mask,t.page,t.mode,t.mode,false,cross});
        }
        for(int p=0;p<=cap;++p) {
            visited+=rows[p].size();
            for(auto& [s,f]:rows[p]) {
                advance(s,p,f);
            }
            Row().swap(rows[p]);
        }
        while(!pending.empty()) {
            auto [s,p,f]=move(pending.front());
            pending.pop_front();
            if(reached[bucket(p)].at(s)!=f) continue;
            ++visited;
            advance(s,p,f);
            while(!local.empty()) {
                auto [z,v]=move(local.front());
                local.pop_front();
                if(suffix.at(z)!=v) continue;
                ++visited;
                advance(z,seam,v);
            }
            if(suffix.size()>150000) suffix.clear();
        }
        cout<<"states "<<dir<<" "<<visited<<" "<<terminals.size()<<endl;
        for(auto& t:terminals) {
            cout<<"end "<<dir;
            for(int x:t) cout<<" "<<x;
            cout<<"\n";
        }
        cout.flush();
    }
};

int main(int argc,char** argv) {
    if(argc!=3 && argc!=4) return 2;
    bool periodic=string(argv[1])=="fold";
    if(bridge && (!periodic || argc!=4)) return 2;
    int cap=periodic?Search::seam-1:stoi(argv[1]),budget=stoi(argv[2]);
    vector<Edge> all;
    string x,y;
    int e,m,flag;
    Mask mask;
    while(cin>>x>>y>>e>>m>>mask>>flag)
        all.push_back({unhex(x),unhex(y),e,m,mask,bool(flag)});
    if(!cin.eof() || all.size()<100000) return 3;
    for(int dir:{1,-1}) {
        Search search(dir,cap,budget);
        search.periodic=periodic;
        if(argc==4) search.load(argv[3]);
        for(auto& t:all) search.add(t);
        search.run();
    }
}
