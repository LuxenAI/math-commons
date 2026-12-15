#include <map>
#include <tuple>
// Small exact header patterns at the version 10-L boundary. See NARROW_L.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using namespace std;
using Mask = uint32_t;

struct Edge {
    string x, y;
    Mask mask;
    int page;
    bool byte, dot;
    int k = 0, d = 0;
};

struct Index {
    unordered_map<string,vector<Edge>> exact, longer;

    void add(const Edge& e) {
        exact[e.x].push_back(e);
        for (size_t i=1; i<e.x.size(); i++)
            longer[e.x.substr(0,i)].push_back(e);
    }

    template<class F> void next(const string& r, F f) const {
        for (size_t i=1; i<=min(size_t(3),r.size()); i++) {
            auto it=exact.find(r.substr(0,i));
            if (it!=exact.end()) for (auto& e:it->second) f(e);
        }
        auto it=longer.find(r);
        if (it!=longer.end()) for (auto& e:it->second) f(e);
    }
};

// One leading Byte segment followed by the shared Hanzi segment G.
// Cost is t+u on these two pieces. The rest is left unrestricted.
struct ByteStart {
    array<Index,31> by;
    vector<Edge> first;
    int64_t visited=0, marked=0;
    int peak=0;

    void check(const string& r, Mask mask, int left, int page, int h, bool hit) {
        ++visited;
        if (hit) {
            ++marked;
            peak=max(peak,h);
            if (h>=10) throw runtime_error("G segment might be long enough");
        }
        if (h>=29) return;
        auto apply=[&](const Edge& e) {
            auto common=mask & e.mask;
            int bill=bool(common)+(e.page==30 ? 0 : int(e.y.size())-1);
            if (bill>left) return;
            string s=r+e.y;
            if (s.size()>e.x.size() && s.starts_with(e.x))
                check(s.substr(e.x.size()),common?common:e.mask,left-bill,
                      e.page,h+(e.page==30),hit||e.dot);
        };
        by[30].next(r,apply);
        if (page!=30 && left>0) by[page].next(r,apply);
        if (page==26) {
            // Include every possible omitted UTF-8 identity, relaxing validity.
            for (int n=2; n<=min(4,left+1); n++) {
                string word;
                for (int i=0; i<n; i++) word+=r[i%r.size()];
                apply({word,word,1u<<26,26,true,false});
            }
        }
    }

    void add(const Edge& e) {
        if (e.page!=30 && !e.byte) return;
        if (e.page!=30 && e.page!=26 && e.page!=28 && e.page!=29) return;
        by[e.page].add(e);
        if (e.y.size()>e.x.size() && e.page!=30) first.push_back(e);
    }

    void run() {
        for (auto& e:first) {
            int left=9-(int(e.y.size())-1);
            if (e.y.starts_with(e.x))
                check(e.y.substr(e.x.size()),e.mask,left,e.page,0,false);
            if (e.y.size()==e.x.size()+2 && e.y.substr(1,1)==e.x)
                check(e.y.substr(2),e.mask,left,e.page,0,false);
        }
        cout<<"Byte prefix visits "<<visited<<" marked "<<marked<<" peak "<<peak<<endl;
    }
};

struct Cost {
    Mask mask=0;
    int u=0, d=0, k=0, t=0;

    Cost append(const Edge& e) const {
        auto common=mask&e.mask;
        return {common?common:e.mask, u+bool(common), d+e.d, k+e.k, t+e.byte};
    }
};

struct Limits {
    int cells, t, u, d, k, omitted, tail;
};

static bool nativeRow(const string& word, bool reversed=false) {
    unsigned char v=reversed ? word.back() : word.front();
    return (v>=0xa1 && v<=0xa4) || (v>=0xb0 && v<=0xfa);
}

// Ordinary Hanzi and optional GB2312 Byte, then G, then one single-byte
// page. The order of Byte and Hanzi on page 29 is relaxed.
struct GBStart {
    Index front;
    array<Index,25> last;
    vector<Edge> first;
    int64_t prefixes=0, marked=0, tails=0;
    Limits lim;

    bool fits(Cost c) const {
        return c.u<=lim.u && c.k<=lim.k && c.d<=lim.d && c.t<=lim.t;
    }

    struct Entry {
        string q;
        Mask mask=0;
        int page=0, left=0, d=0, k=0, u=0;
    };
    vector<Entry> cache=vector<Entry>(1<<20);

    bool suffix(const string& r, Cost c, int count, int page) {
        if(count>=lim.tail || c.d>=lim.d || int(r.size())>2*(lim.tail-count))return false;
        // Every real terminal on this page spends d>0.
        ++tails;
        int left=lim.tail-count;
        uint64_t key=hash<string>{}(r) ^ (uint64_t(c.mask) + (uint64_t(64*page+left)<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        int d=lim.d-c.d,k=lim.k-c.k,u=lim.u-c.u;
        if(v.page==page && v.left==left && v.mask==c.mask && v.d>=d && v.k>=k && v.u>=u && v.q==r)return false;
        v={r,c.mask,page,left,d,k,u};

        bool found=false;
        last[page].next(r,[&](const Edge& e) {
            if (found) return;
            Cost w=c.append(e);
            string z=r+e.y;
            if (!fits(w) || !z.starts_with(e.x)) return;
            if (z.size()==e.x.size()) {
                // At most one omitted singleton can remain after alignment.
                found=count+1>=lim.tail-1;
                return;
            }
            found=suffix(z.substr(e.x.size()),w,count+1,page);
        });
        return found;
    }

    bool prefix(const string& r, Cost c, int n, int page, bool hit) {
        ++prefixes;
        if (hit && n>=lim.cells-lim.omitted) {
            ++marked;
            for (int a=3; a<=24; a++)
                if (suffix(r,c,0,a)) return true;
        }
        // A forward terminal still has to spend at least one unit of d.
        if (n>=lim.cells || c.d==lim.d) return false;
        bool found=false;
        front.next(r,[&](const Edge& e) {
            if (found || (page==30 && e.page!=30)) return;
            Cost w=c.append(e);
            string z=r+e.y;
            if (!fits(w) || z.size()<=e.x.size() || !z.starts_with(e.x)) return;
            found=prefix(z.substr(e.x.size()),w,n+1,e.page,hit||e.dot);
        });
        return found;
    }

    void add(Edge e) {
        if (e.page!=29 && e.page!=30 && !(e.page>=3 && e.page<=18)
                && !(e.page>=21 && e.page<=24)) return;
        bool h=e.x.size()==2 && (e.mask&(1u<<29)) && nativeRow(e.x);
        e.k=e.x.size()==2 && (e.mask&(1u<<20));
        e.d=int(e.x.size())-1-h-e.k;
        if (e.page<29) {
            if (e.y.size()!=1 || (e.x.size()>1 && e.x.ends_with(e.y) && e.d<1))
                throw runtime_error("Unexpected single-byte terminal");
            e.byte=false;
            last[e.page].add(e);
            return;
        }
        if (e.y.size()!=2) throw runtime_error("Unexpected pair length");
        // For a strict GB word its native twin costs no t. Keep that twin.
        if (e.page==29 && e.byte && nativeRow(e.y)) return;
        if (e.page==29 && e.y.starts_with(e.x) && e.y.size()>e.x.size())
            first.push_back(e);
        front.add(e);
    }

    void run(Limits v) {
        lim=v;
        for (auto& e:first) {
            auto c=Cost{}.append(e);
            if (fits(c) && prefix(e.y.substr(e.x.size()),c,1,29,false))
                throw runtime_error("Possible GB2312 case");
        }
        cout<<"Cells "<<v.cells<<" prefixes "<<prefixes<<" marked "<<marked
            <<" suffix visits "<<tails<<endl;
        prefixes=marked=tails=0;
    }
};

static string unhex(const string& h) {
    string t;
    for (size_t i=0; i<h.size(); i+=2) t+=char(stoi(h.substr(i,2),nullptr,16));
    return t;
}

// Two additional header patterns have no saved openings and just one
// possible non-native base excess byte. Enumerate their whole interval.
struct Tight {
    struct Step {Edge e; int mode;};
    unordered_map<string,vector<Step>> exact, longer;
    vector<Step> start;
    int headerCap, cells, minimum, singles;
    int64_t visits=0;

    void add(Edge e, int mode) {
        bool h=e.x.size()==2 && (e.mask&(1u<<29)) && nativeRow(e.x,reverse);
        e.k=e.x.size()==2 && (e.mask&(1u<<20));
        e.d=int(e.x.size())-1-h-e.k;
        if (e.page && e.y.size()>e.x.size()) start.push_back({e,mode});
        if (e.byte && e.y.size()!=1) return;
        if (e.page==0 && !reverse) return;
        exact[e.x].push_back({e,mode});
        for (size_t i=1;i<e.x.size();i++) longer[e.x.substr(0,i)].push_back({e,mode});
    }

    bool reverse;
    explicit Tight(bool reversed):reverse(reversed) {}

    struct State {
        Mask mask;
        int page, mode, headers, pairs, count, d;
        bool marked;
    };

    map<tuple<string,Mask,int,int,int,int,int,bool>,int> memory;
    void follow(const string& r, State s) {
        auto key=make_tuple(r,s.mask,s.page,s.mode,s.headers,s.pairs,s.d,s.marked);
        auto [position,inserted]=memory.emplace(key,s.count);
        if(!inserted&&position->second<=s.count)return;
        position->second=s.count;
        ++visits;
        auto extend=[&](const Step& t) {
            const auto& e=t.e;
            if ((s.mask&e.mask) || (!s.page && e.page)) return;
            bool change=s.page!=e.page;
            int j=s.headers+(change && e.page ? 12 : 0)
                  +(change || s.mode!=t.mode ? (t.mode==13 ? 16:12):0);
            bool marked=s.marked || e.dot;
            if (j>headerCap || (!marked && j+(e.page==30 ? 0:28)+24>headerCap)) return;
            int d=s.d+e.d;
            int n=s.pairs+(!e.byte), m=s.count+e.byte;
            if (d>1 || n>cells || m>singles) return;
            if (n<minimum && e.byte && j+12>headerCap) return;
            if (n<minimum && e.byte && e.page!=20 && e.page!=29 && j+24>headerCap) return;
            auto z=r+e.y;
            if (e.x.size()>=z.size()) {
                if (e.x.starts_with(z) && marked && n>=minimum && j==headerCap)
                    throw runtime_error("Unresolved short interval");
            } else if (z.starts_with(e.x) && (reverse || d==0)) {
                follow(z.substr(e.x.size()),{e.mask,e.page,t.mode,j,n,m,d,marked});
            }
        };
        for (size_t i=1;i<=min(size_t(3),r.size());i++) {
            auto it=exact.find(r.substr(0,i));
            if (it!=exact.end()) for (auto& t:it->second) extend(t);
        }
        auto it=longer.find(r);
        if (it!=longer.end()) for (auto& t:it->second) extend(t);
    }

    void run(int j) {
        memory.clear(); headerCap=j;
        cells=j==100 ? 18 : 19;
        minimum=j==100 ? 16 : 15;
        singles=j==100 ? 36 : 35;
        visits=0;
        for (auto& t:start) {
            auto& e=t.e;
            if ((e.byte && j!=100) || (!e.byte && j!=104)) continue;
            if (e.y.size()!=2 || !e.y.starts_with(e.x)) continue;
            follow(e.y.substr(e.x.size()),{e.mask,e.page,t.mode,t.mode==13?28:24,
                   int(!e.byte),int(e.byte),e.d,e.dot});
        }
        cout<<"Headers "<<j<<" reverse "<<reverse<<" visits "<<visits<<endl;
    }
};
int main(int argc, char** argv) {
    if (argc!=2) return 2;
    Tight ft(false),rt(true);
    GBStart gb;
    ByteStart forward,backward;
    string x,y;
    int a,b,k;
    Mask m;
    size_t count=0;
    while (cin>>x>>y>>a>>b>>m>>k) {
        Edge e{unhex(x),unhex(y),m,a,b==4,bool(k)};
        if (a) ft.add(e,b);
        forward.add(e);
        gb.add(e);
        reverse(e.x.begin(),e.x.end());
        reverse(e.y.begin(),e.y.end());
        rt.add(e,b);
        backward.add(e);
        ++count;
    }
    if (!cin.eof() || count!=182170) return 3;
    for (int j:{100,104}) {ft.run(j); rt.run(j);}
    forward.run();
    backward.run();
    ifstream tests(argv[1]);
    int cases=0;
    Limits v;
    while (tests>>v.cells>>v.t>>v.u>>v.d>>v.k>>v.omitted>>v.tail) {
        gb.run(v);
        ++cases;
    }
    if (!tests.eof() || cases<5) return 4;
    cout<<"All GB2312 cases excluded"<<endl;
}
