// Small exact header patterns at the version 10-L boundary. See NARROW_L.md.
#include <algorithm>
#include <array>
#include <bitset>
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

    struct Entry {
        string q;
        Mask mask=0;
        int left=0, page=0, h=0;
        bool hit=false, ascii=false;
    };
    vector<Entry> cache=vector<Entry>(1<<20);
    void check(const string& r, Mask mask, int left, int page, int h, bool hit, bool ascii) {
        uint64_t key=hash<string>{}(r) ^ (uint64_t(mask) + (uint64_t(64*page+h)<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        if (v.page==page && v.mask==mask && v.h==h && v.hit==hit && v.left>=left && v.ascii>=ascii && v.q==r) return;
        v={r,mask,left,page,h,hit,ascii};
        if (ascii && (unsigned char)r.front()<128) check(r.substr(1)+r[0],mask,left,page,h,hit,false);

        ++visited;
        if (hit) {
            ++marked;
            peak=max(peak,h);
            if (h>=9) throw runtime_error("G segment might be long enough");
        }
        if (h>=30) return;
        auto apply=[&](const Edge& e) {
            auto common=mask & e.mask;
            int bill=bool(common)+(e.page==30 ? 0 : int(e.y.size())-1);
            if (bill>left) return;
            string s=r+e.y;
            if (s.size()>e.x.size() && s.starts_with(e.x))
                check(s.substr(e.x.size()),common?common:e.mask,left-bill,
                      e.page,h+(e.page==30),hit||e.dot,ascii);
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
            int left=10-(int(e.y.size())-1);
            if (e.y.starts_with(e.x))
                check(e.y.substr(e.x.size()),e.mask,left,e.page,0,false,true);
            if (e.y.size()==e.x.size()+2 && e.y.substr(1,1)==e.x)
                check(e.y.substr(2),e.mask,left,e.page,0,false,true);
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

// A singleton suffix contracts the queue one substring at a time.
// Allow rotations between contractions. The chart computes all
// possible roots of each circular interval, including the final stop.
struct Ring {
    static constexpr int stop=256, size=384;
    using Row=bitset<size>;
    array<Row,size> one{};
    array<vector<pair<int,int>>,size> two;
    Row useful;
    int next=257;
    void build(const Index& index) {
        for (int i=0;i<size;i++) one[i].set(i);
        for (auto& [x,v]: index.exact) for (auto& e:v) {
            unsigned char y=e.y[0],a=x[0];
            if (x.size()==1) one[a].set(y);
            else {
                unsigned char b=x[1];
                if (x.size()==2) {
                    two[a].emplace_back(b,y);
                    if (b==y) one[a].set(stop);
                } else {
                    unsigned char c=x[2];
                    if (next>=size) throw runtime_error("Too many ternary productions");
                    two[a].emplace_back(b,next);
                    two[next++].emplace_back(c,y);
                    if (c==y) two[a].emplace_back(b,stop);
                }
            }
        }
        for (int k=0;k<next;k++) for (int i=0;i<next;i++)
            if (one[i][k]) one[i]|=one[k];
        useful.set(stop);
        for (;;) {
            auto old=useful;
            for (int i=0;i<next;i++) {
                if ((one[i]&useful).any()) useful.set(i);
                for (auto [j,z]:two[i]) if (useful[z]) useful.set(i).set(j);
            }
            if (useful==old) break;
        }
    }

    bool allows(const string& r) const {
        for (unsigned char c:r) if (!useful[c]) return false;
        int n=r.size();
        vector<Row> chart(n*(n+1));
        for (int i=0;i<n;i++) chart[n+i]=one[(unsigned char)r[i]];
        for (int len=2;len<=n;len++) for (int i=0;i<n;i++) {
            Row& dest=chart[len*n+i];
            for (int k=1;k<len;k++) {
                auto& left=chart[k*n+i];
                if (left.none()) continue;
                auto& right=chart[(len-k)*n+(i+k)%n];
                if (right.none()) continue;
                for (int j=left._Find_first();j<size;j=left._Find_next(j)) {
                    for (auto [b,z]:two[j]) if (right[b]) dest|=one[z];
                }
            }
        }
        for (int i=0;i<n;i++) if (chart[n*n+i][stop]) return true;
        return false;
    }
};

// Ordinary Hanzi and optional GB2312 Byte, then G, then one single-byte
// page. The order of Byte and Hanzi on page 29 is relaxed.
struct GBStart {
    array<Ring,25> rings;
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
                // At most two omitted singletons can remain after alignment.
                found=count+1>=lim.tail-2;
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
                if (rings[a].allows(r) && suffix(r,c,0,a)) return true;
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

// Header totals that leave little freedom in multibyte Byte words.
// The label is the pair (assignment, mode), with implicit Latin-1
// available only at the reverse end.
struct Pattern {
    int headers, cells, minimum, words, t, u, d, k, ascii;
};
struct Tight {
    struct Step {Edge e; int mode;};
    unordered_map<string,vector<Step>> exact, longer;
    array<unordered_map<string,vector<Step>>,31> fixed, partial;
    vector<Step> start;
    bool reverse;
    int64_t visits=0;
    Pattern lim;

    explicit Tight(bool rev):reverse(rev) {}
    void add(Edge e, int mode) {
        bool h=e.x.size()==2 && (e.mask&(1u<<29)) && nativeRow(e.x,reverse);
        e.k=e.x.size()==2 && (e.mask&(1u<<20));
        e.d=int(e.x.size())-1-h-e.k;
        if (e.page && e.y.size()>e.x.size()) start.push_back({e,mode});
        fixed[e.page][e.x].push_back({e,mode});
        for (size_t i=1;i<e.x.size();i++) partial[e.page][e.x.substr(0,i)].push_back({e,mode});
        exact[e.x].push_back({e,mode});
        for (size_t i=1;i<e.x.size();i++) longer[e.x.substr(0,i)].push_back({e,mode});
    }
    struct State {
        Mask mask=0;
        int page=0, mode=0, headers=0, pairs=0, count=0, d=0, u=0, t=0, k=0;
        bool marked=false;
        int ascii=0;
    };
    struct Entry { string r; State s; };
    vector<Entry> cache;
    bool seen(const string& r, State s) {
        uint64_t key=hash<string>{}(r) ^ (uint64_t(s.mask) +
            (uint64_t(s.headers+128*(s.page+32*(s.pairs+32*s.mode)))<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        auto& a=v.s;
        if (a.page==s.page && a.mode==s.mode && a.mask==s.mask && a.headers==s.headers
                && a.pairs==s.pairs && a.marked==s.marked && a.d<=s.d && a.u<=s.u
                && a.ascii<=s.ascii && a.k<=s.k && a.t<=s.t && a.count<=s.count && v.r==r) return true;
        v={r,s};
        return false;
    }
    void follow(const string& r, State s) {
        if (!s.marked && s.pairs>=lim.cells) return;
        if (seen(r,s)) return;
        if (s.ascii<lim.ascii && (unsigned char)r.front()<128) {
            State moved=s;
            ++moved.ascii;
            follow(r.substr(1)+r[0],moved);
        }
        ++visits;
        auto extend=[&](const Step& t) {
            const auto& e=t.e;
            Mask common=s.mask&e.mask;
            if ((!s.page && e.page) || (common && s.u>=lim.u)) return;
            int extra=s.t+(e.byte ? int(e.y.size())-1:0);
            if (extra>lim.t) return;
            bool change=s.page!=e.page;
            int j=s.headers+(change && e.page ? 12 : 0)
                  +(change || s.mode!=t.mode ? (t.mode==13 ? 16:12):0);
            bool marked=s.marked || e.dot;
            if (j>lim.headers || (!marked && j+(e.page==30 ? 0:28)+24>lim.headers)) return;
            int d=s.d+e.d, k=s.k+e.k;
            int n=s.pairs+(!e.byte), m=s.count+e.byte;
            if (d>lim.d || k>lim.k || n>lim.cells || m>lim.words) return;
            if (n<lim.minimum && e.byte && j+12>lim.headers) return;
            if (n<lim.minimum && e.byte && e.page!=20 && e.page!=29 && j+24>lim.headers) return;
            if (j==lim.headers && !reverse && (e.page==30 || e.page==26 || e.page==28 || t.mode==8)) return;
            auto z=r+e.y;
            if (e.x.size()>=z.size()) {
                if (e.x.starts_with(z) && marked && n>=lim.minimum && (j==lim.headers || !e.page))
                    throw runtime_error("Unresolved short interval");
            } else if (z.starts_with(e.x) && (reverse || d<lim.d)) {
                follow(z.substr(e.x.size()),{common?common:e.mask,e.page,t.mode,j,n,m,d,
                       s.u+bool(common),extra,k,marked,s.ascii});
            }
        };
        // With exactly enough left for the dot and the required exit
        // there is no room for a third page before the dot.
        auto use=[&](const auto& exact,const auto& longer) {
            for (size_t i=1;i<=min(size_t(3),r.size());i++) {
                auto it=exact.find(r.substr(0,i));
                if (it!=exact.end()) for (auto& t:it->second) extend(t);
            }
            auto it=longer.find(r);
            if (it!=longer.end()) for (auto& t:it->second) extend(t);
        };
        if (s.headers==lim.headers) {
            use(fixed[s.page],partial[s.page]);
        } else if (!s.marked && s.headers+(s.page==30?0:28)+24==lim.headers) {
            use(fixed[s.page],partial[s.page]);
            if (s.page!=30) use(fixed[30],partial[30]);
        } else use(exact,longer);
        for (int n=2;n<=min(4,lim.t-s.t+1);n++) {
            string word;
            for (int i=0;i<n;i++) word+=r[i%r.size()];
            extend({{word,word,1u<<26,26,true,false,0,n-1},4});
        }
    }

    void run(Pattern v) {
        lim=v;
        cache.clear();cache.resize(1<<20);
        visits=0;
        for (auto& t:start) {
            auto& e=t.e;
            int cost=e.byte ? int(e.y.size())-1:0;
            if (cost>v.t || (v.headers==100 && !e.byte)) continue;
            State init={e.mask,e.page,t.mode,t.mode==13?28:24,
                        int(!e.byte),int(e.byte),e.d,0,cost,e.k,e.dot};
            if (e.y.starts_with(e.x)) follow(e.y.substr(e.x.size()),init);
            if (e.y.size()==e.x.size()+2 && e.y.substr(1,1)==e.x) follow(e.y.substr(2),init);
        }
        cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits "<<visits<<endl;
        vector<Entry>().swap(cache);
    }
};

int main(int argc, char** argv) {
    if (argc!=3) return 2;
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
    ifstream patterns(argv[2]);
    Pattern p;
    int total=0;
    while (patterns>>p.headers>>p.cells>>p.minimum>>p.words>>p.t>>p.u>>p.d>>p.k>>p.ascii) {
        ft.run(p);
        rt.run(p);
        ++total;
    }
    if (!patterns.eof() || !total) return 5;
    forward.run();
    backward.run();
    for (int a=3;a<=24;a++) gb.rings[a].build(gb.last[a]);
    ifstream tests(argv[1]);
    int cases=0;
    Limits v;
    while (tests>>v.cells>>v.t>>v.u>>v.d>>v.k>>v.omitted>>v.tail) {
        gb.run(v);
        ++cases;
    }
    if (!tests.eof() || cases==0) return 4;
    cout<<"All GB2312 cases excluded"<<endl;
}
