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
#if defined(QR_Q7) && !defined(QR_H7)
#error QR_Q7 also requires a QR_H7 count ceiling
#endif
#if defined(QR_Q12) && !defined(QR_Q7)
#error QR_Q12 also requires QR_Q7
#endif
#if defined(QR_FIVE) && (!defined(QR_H7) || defined(QR_Q7))
#error QR_FIVE requires QR_H7 and ordinary prices
#endif
#if defined(QR_CAP56) && (!defined(QR_H7) || defined(QR_Q7) || defined(QR_FIVE))
#error QR_CAP56 requires QR_H7 only
#endif
using Mask=uint32_t;
struct Edge {
    string x,y;
    int page,mode;
    Mask mask;
    bool dot;
    bool validH=false;
};
struct State {
    string r;
    Mask mask;
    int page,mode,first;
    bool dot,crossed;
#ifdef QR_H7
    int extra;       // Non-ASCII Byte bytes beyond the first per word.
    bool isolated;   // A t=0 start that leaves Hanzi immediately.
#endif
#ifdef QR_Q7
    int run=0;       // 1 or 2 eligible Byte words on 29, 3 for a finished run.
#endif
    bool operator==(const State&) const = default;
};
struct Hash {
    size_t operator()(const State& s) const noexcept {
        uint64_t key=s.page+32*(s.mode+16*(s.first+16*(s.dot+2*s.crossed)));
#ifdef QR_H7
        key+=uint64_t(s.extra+16*s.isolated)<<48;
#endif
#ifdef QR_Q7
        key+=uint64_t(s.run)<<56;
#endif
        return hash<string>{}(s.r) ^ ((key+(uint64_t(s.mask)<<16))*11400714819323198485ull);
    }
};

static string unhex(const string& h) {
    string t;
    for(size_t i=0;i<h.size();i+=2)
        t+=char(stoi(h.substr(i,2),nullptr,16));
    return t;
}
#if defined(QR_PRESSURE)
constexpr bool pressure=true;
#else
constexpr bool pressure=false;
#endif
#if defined(QR_BRIDGE) || defined(QR_PRESSURE)
constexpr bool bridge=true;
#else
constexpr bool bridge=false;
#endif
#ifdef QR_SLOPE
// See EXCESS_SLOPE.md. Fold every price into one score-only bucket.
constexpr int slope=QR_SLOPE;
static_assert(slope>0 && slope<24 && !bridge);
#else
constexpr int slope=0;
#endif
constexpr bool scoreOnly=bridge || slope>0;
#if defined(QR_BRIDGE) || defined(QR_PRESSURE)
// See BRIDGE.md and PRESSURE.md. In this run only the minimum score matters.
constexpr int scale=pressure?50:22, seamPrice=1, native=12, hanzi=16, byteHeader=12;
#elif defined(QR_MIXED)
constexpr int scale=5, seamPrice=369, native=12, hanzi=16, byteHeader=12;
#elif defined(QR_MIDDLE)
constexpr int scale=5, seamPrice=395, native=14, hanzi=18, byteHeader=20;
#else
constexpr int scale=4, seamPrice=slope?1:369, native=12, hanzi=16, byteHeader=12;
#endif
constexpr int runPrice=8*(scale-1), change=native+12;
static int header(int m) {return m==13 ? hanzi : m==8 ? native : byteHeader;}
#ifdef QR_Q7
// Remove the extra eight bits per additional Byte byte from both prices.
static int length(const Edge& t) {return t.mode==4?1:2;}
#else
static int length(const Edge& t) {return int(t.y.size());}
#endif
static int body(const Edge& t) {return t.mode==4 ? 8*length(t) : 13;}
static int unitScore(const Edge& t,int step,bool join) {
    if constexpr(bridge) {
        int data=t.mode==4?(pressure?174:90)*int(t.y.size()-1):24;
        // The upper bound on 4X-3Z needs a two-byte surcharge
        // only when x can be native in the base spelling.
        bool eligible=t.x.size()==2 && ((t.mask&(1u<<20))||t.validH);
        int excess=int(t.x.size())-1-int(eligible);
        int saved=pressure?264:120;
        return scale*(step-body(t))+data+(join?saved:0)+(pressure?90:30)*excess;
    }
    return scale*step-8*length(t)-(join?0:runPrice)
          -(t.mode==4?slope*int(t.y.size()-1):0);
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
#if defined(QR_ZERO_EXACT)
    // See PERIOD_ZERO.md. Keep all potential equalities below the seam.
    static constexpr int seam=741;
#elif defined(QR_FIVE)
    // See PERIOD_FIVE.md. Preserve the finite equality prices.
    static constexpr int seam=801;
#else
    static constexpr int seam=seamPrice;
#endif
    array<Row,8> reached;
    deque<tuple<State,int,int>> pending;
#ifdef QR_H7
    using Terminal=array<int,8>;
#else
    using Terminal=array<int,6>;
#endif
    set<Terminal> terminals;
    set<int> can_end;
    uint64_t visited=0;
    Search(int d,int c,int b):dir(d),cap(c),budget(b),rows(c+1) {}

    static bool singlePage(int page) {
        return page==0 || (page>=3 && page<=18) || (page>=21 && page<=24);
    }

    // A suffix on a single-byte page must discharge all the weight of
    // its pending bytes. Every local weight inequality is checked below.
    struct Potential {
        array<int,256> phi;
        int last=99999;
        int weight(const string& x) const {
           int sum=0;
           for(unsigned char c:x) sum+=phi[c];
           return sum;
        }
    };
    array<Potential,31> potentials;
    void init_potentials(){
        for(int page=0;page<=24;page++) {
            if(!singlePage(page))continue;
            auto& pot=potentials[page];
            pot.phi.fill(45);
            auto& tab=fixed[page];
            for(auto& [x,items]:tab)for(auto& t:items) {
                assert(t.y.size()==1);
                if(x.size()==2 && !unitScore(t,body(t),false))
                    pot.phi[(unsigned char)x[dir>0?0:1]]=0;
            }
            for(bool changed=true;changed;){
                changed=false;
                for(auto& [x,items]:tab)for(auto& t:items) {
                    int c=unitScore(t,body(t),false);
                    if(pot.weight(x)>pot.weight(t.y)+c){
                        for(unsigned char a:x)pot.phi[a]=0;
                        changed=true;
                    }
                }
            }
            for(auto& [x,items]:tab)for(auto& t:items) {
                int bill=unitScore(t,body(t),false);
                assert(pot.weight(x)<=bill+pot.weight(t.y));
                if(x.size()>1 && x.ends_with(t.y))pot.last=min(pot.last,bill-pot.weight(x.substr(0,x.size()-1)));
                if(x.size()==3 && x.substr(1,1)==t.y)pot.last=min(pot.last,bill-pot.weight(x.substr(0,1)));
            }
        }
    }
    // Before the first dot, with no other change of assignment affordable,
    // parse the known pending prefix at 26 then 30. Permit arbitrary bytes
    // beyond that prefix. See PRESSURE.md for the relaxed transitions.
    struct Cost {int unit=99999,dot=99999,part=99999;};
    array<unordered_map<string,Cost>,2> stem;
    int unavoidable(const State& s) const {
        int reserve=scale*24 + (dir>0?90:0);
        int open=s.page==30?0:scale*28;

        if(s.page!=26 && s.page!=30)return 0;
        if(s.r.size()>512) return 0;
        int a[514],b[514];
        int n=s.r.size();
        a[n]=b[n]=24;
        for(int i=n-1;i>=0;--i){
            int v=(unsigned char)s.r[i];
            a[i]=v<128?a[i+1]:99999;
            b[i]=v<128?b[i+1]:99999;
            for(int k=1;k<=min(4,n-i);++k){
                auto q=s.r.substr(i,k);
                for(int j=0;j<=1;++j) {
                  auto it=stem[j].find(q);
                  if(it==stem[j].end())continue;
                  auto c=it->second;
                  auto& dp=j?b:a;
                  dp[i]=min({dp[i],c.dot,c.unit+dp[i+k]});
                  if(i+k==n)dp[i]=min(dp[i],c.part);
                }
                if(k>=2)a[i]=min(a[i],174*(k-1)+a[i+k]);
                if(k==n-i && k<4)a[i]=min(a[i],174*k+24);
            }
            a[i]=min(a[i],b[i]);
        }
        return (s.page==30?b[0]:a[0])+reserve+open;
    }
    array<int,31> terminal={};
    void add(Edge t) {
        auto& x=t.x;
        unsigned char a=x[0];
        t.validH=(t.mask&(1u<<29)) && (!pressure || (a>=0xa1&&a<=0xa4) || (a>=0xb0&&a<=0xfa));
        auto& y=t.y;
        if (dir<0) {
            reverse(x.begin(),x.end());
            reverse(y.begin(),y.end());
        }
        if(t.page==0 && dir>0) return;
#ifdef QR_Q12
        if(t.page==30)shared.insert(y);
#endif
        if(x.size()>y.size() && (x.ends_with(y) ||
                (x.size()==y.size()+2 && x.substr(1,1)==y))) {
            can_end.insert(t.page);
            int k=unitScore(t,body(t),false)+1;
            int& v=terminal[t.page];
            if(!v || k<v)v=k;
            if(pressure && dir>0) assert(k>=91);
        }
#if !defined(QR_Q7) && !defined(QR_CAP56)
        if(scoreOnly && t.page!=26 && (pressure || singlePage(t.page)))
#endif
        {
            fixed[t.page][x].push_back(t);
            for(size_t i=1;i<x.size();++i) partial[t.page][x.substr(0,i)].push_back(t);
        }
        if(pressure && (t.page==30 || t.page==26)){
            auto& tab=stem[t.page==30];
            int bill=unitScore(t,body(t),false);
            int& v=t.dot?tab[x].dot:tab[x].unit;
            v=min(v,bill);
            for(size_t i=1;i<x.size();++i){
                auto& v=tab[x.substr(0,i)].part;
                v=min(v,bill+(t.dot?0:24));
            }
        }
        exact[x].push_back(t);
        for(size_t i=1;i<x.size();++i) longer[x.substr(0,i)].push_back(t);
        if(y.size()>x.size() && y.starts_with(x)) starts.emplace_back(t,y.substr(x.size()));
        if(y.size()==x.size()+2 && y.substr(1,1)==x) starts.emplace_back(t,y.substr(2));
    }
#if defined(QR_Q7) || defined(QR_CAP56)
    #include "period_q.inc"
#endif
    // Finish fixed-page suffixes locally. The caches may be cleared
    // independently of their work queues. A cache miss always expands
    // the entry, even if that requires revisiting some states.
    Row suffix;
    deque<pair<State,int>> local;
    bool lastPage(const State& s,int f) const {
        return scoreOnly && s.dot && budget-f < scale*(dir>0?24:12)
               && s.page!=26 && (pressure || singlePage(s.page));
    }
    static int bucket(int p) {return scoreOnly?0:p%8;}
    void put(int p,int f,State s) {
#ifdef QR_CAP56
        // Reserve enough extra Byte bytes to reach at least five.
        int reserve=max(0,5-s.extra);
        int budget=this->budget-24*reserve;
        if(f>budget || p+8*reserve>cap)return;
        if(!s.dot && f+316>budget && (s.page==26 || s.page==30)){
            // At most the current page and S can precede the dot.
            if(!projectMark(s.r,s.page==30?0:QR_H7-s.extra))return;
        }
        if(s.dot && f+96>budget && !(finalPages(s.r)&(1u<<s.page)))return;
#endif
#ifdef QR_FIVE
        // Every extra Byte byte still missing costs 24 score units.
        int reserved=f+24*(5-s.extra);
        if(reserved>budget)return;
        if(!s.dot && reserved+(s.page==30?108:220)>budget)return;
#endif
        if(f>budget || (!periodic && p>cap)) return;
        if(pressure && lastPage(s,f) && singlePage(s.page)) {
            auto& pot=potentials[s.page];
            if(f+pot.weight(s.r)+pot.last>budget)return;
        }
        if(pressure && lastPage(s,f) && (!terminal[s.page] || f+terminal[s.page]-1>budget))return;
        int need=8*((int(s.r.size())+1)/2);
        if(!s.dot) {
            if(s.page==0) return;
#ifdef QR_Q7
            if(!mayMark(s,p))return;
#ifdef QR_Q12
            if(!beforeMark(s,p,f))return;
#endif
#endif
            int open=13+(s.page==30?0:12+hanzi);
            need=max(need,open+(strong && dir<0?96:80));
#ifdef QR_Q7
            if(f+(s.page==30?204:316)>budget){
                int room=cap-p-open-24;
                if(dir<0 && room<124)return;
                if(dir>0 && room<=112 && !directPossible(s,room))return;
            }
#endif
            int dotCost=bridge?scale*(open-13)+24:scale*open-(16+runPrice);
            if constexpr(pressure) {
                int rem=budget-f-dotCost-scale*change-(dir>0?90:0);
                if(rem<0)return;
                if(rem<scale*24 && f+unavoidable(s)>budget) return;
            } else if(f+dotCost+scale*((strong || dir>0)?change:byteHeader)>budget) return;
        } else if(!can_end.contains(s.page)) {
            int extra=dir>0?change:byteHeader;
            if(f+scale*extra>budget) return;
            need+=extra;
        }
        if((!periodic && p+need>cap) ||
           (strong && s.dot && !possible(s,periodic?100000:cap-p,budget-f))) return;
#ifdef QR_Q7
        if(s.dot && f+96<=budget && f+192>budget && cap-p<=111){
            int fuel=70;
            bool alone=(finalPages(s.r)&(1u<<s.page))&&shortEnd(s.r,s.page,s.mode,cap-p,fuel);
            fuel=60;
            if(!alone&&!willChange(s,cap-p-24,budget-f-96,fuel))return;
        }
        if(s.dot && f+96>budget){
            if(!(finalPages(s.r)&(1u<<s.page)))return;
            int fuel=100;
            if(cap-p>64 && cap-p<=120 && !shortEnd(s.r,s.page,s.mode,cap-p,fuel))return;
        }
#endif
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
            else if(folded) pending.emplace_back(s,scoreOnly?seam:seam+(p-seam)%8,f);
            if((unsigned char)s.r.front()>=128) break;
            rotate(s.r.begin(),s.r.begin()+1,s.r.end());
        }
    }
    void visit(const State& s,int p,int f,const Edge& t) {
        if(!s.page && t.page) return;
#ifdef QR_CAP56
        if(t.page!=s.page && t.page && (s.dot || t.page!=30)){
            int reserve=24*max(0,5-s.extra);
            if(f+reserve+(s.dot?96:316)>budget)return;
        }
#endif
#ifdef QR_H7
        int extra=s.extra+(t.mode==4?int(t.y.size())-1:0);
        if(extra>QR_H7) return;
#ifdef QR_ZERO_PILCROW
        // No ASCII can occur at equality. Detect a separate greedy run
        // consisting of just the strict pilcrow pair, between two runs.
        if(s.isolated && !(s.mask&t.mask))return;
        bool isolated=t.x=="\x81\xf7" && !(s.mask&t.mask);
#else
        bool isolated=s.isolated || (!QR_H7 && p==41 && (t.mode!=s.mode || t.page!=s.page));
#endif
#endif
#ifdef QR_Q7
        int run=0;
        if(s.run==3) run=3;
#ifdef QR_Q12
        // A first shared word on 29 can move into the preceding S.
        else if(dir>0 && s.page==30 && t.page==29 && t.mode==4 && shared.contains(t.y))run=3;
#endif
        else if(t.page==29 && t.mode==4) {
            unsigned char lead=dir>0?t.y.front():t.y.back();
            if((lead>=0xa1&&lead<=0xa4)||(lead>=0xb0&&lead<=0xfa))
                run=(s.page==29 && s.mode==4)?(s.run?2:0):1;
        } else if (s.run==2)run=3;
#endif
        int step=price(s,t);
        int c=p+step;
        if(!periodic && c>cap) return;
        Mask common=s.mask&t.mask;
#ifdef QR_FIVE
        // The flagged opening costs 48. The next high word determines
        // whether the initial strict pair is a separate greedy run.
        if(p==48 && common)isolated=false;
#endif
        int g=f+unitScore(t,step,common!=0);
        assert(g>=f);
        if(g>budget) return;
#ifdef QR_CAP56
        int reserve=max(0,5-extra);
        if(g+24*reserve>budget || c+8*reserve>cap)return;
#endif
#ifdef QR_FIVE
        if(g+24*(5-extra)>budget)return;
#endif
        string z=s.r+t.y;
        bool hit=s.dot||t.dot;
        if(t.x.size()>=z.size()) {
            if(hit && t.x.starts_with(z))
                terminals.insert({slope?0:c,scoreOnly?g:(scale-1)*c-g,s.first,t.mode,int(z==t.x),int(!s.crossed)
#ifdef QR_Q7
                                  ,extra,t.page+32*(run==3)
#elif defined(QR_H7)
                                  ,extra,int(isolated)
#endif
                                  });
        } else if(z.starts_with(t.x)) {
#ifdef QR_Q12
            // After a first dot reserve 48 for the two assignments.
            // For a direct exit use the queue before the dot.
            if(!s.dot && t.dot && cap-c<=135 &&
               !affordable(1,z.substr(t.x.size()),cap-c-48) &&
               (dir<0 || !directPossible(s,cap-c-24)))return;
#endif
            put(c,g,{z.substr(t.x.size()),common?common:t.mask,t.page,t.mode,
                     s.first,hit,s.crossed
#ifdef QR_H7
                     ,extra,isolated
#endif
#ifdef QR_Q7
                     ,run
#endif
                     });
        }
    }
    void advance(const State& s,int p,int f) {
        bool ending=lastPage(s,f);
#ifdef QR_Q7
        ending=nextPages(s,p,f);
#else
        auto& extended=ending?partial[s.page]:longer;
        auto& byWord=ending?fixed[s.page]:exact;
        if(auto it=extended.find(s.r);it!=extended.end())
            for(auto& t:it->second) visit(s,p,f,t);
        for(size_t i=1;i<=min(size_t(3),s.r.size());++i) {
            auto it=byWord.find(s.r.substr(0,i));
            if(it!=byWord.end()) for(auto& t:it->second) visit(s,p,f,t);
        }
#endif
        // Permit a superset of UTF-8 identity rotations. Valid
        // non-ASCII UTF-8 units are exclusive to assignment 26.
#ifdef QR_Q7
        if(!ending && p+8<=cap) {
#else
        if(!ending && (periodic || p+16<=cap)) {
#endif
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
#ifdef QR_H7
            int extra=t.mode==4?int(t.y.size())-1:0;
            if(extra>QR_H7) continue;
#endif
            put(p,unitScore(t,p,false),{r,t.mask,t.page,t.mode,t.mode,false,cross
#ifdef QR_H7
#ifdef QR_FIVE
                ,extra,t.x=="\xe9\xac" && t.page==26 && t.y=="\xe9\xac\xaf"
#else
                ,extra,false
#endif
#endif
                });
        }
        for(int p=0;p<=cap;++p) {
            visited+=rows[p].size();
            for(auto& [s,f]:rows[p]) {
                advance(s,p,f);
            }
            Row().swap(rows[p]);
        }
        while(!pending.empty()) {
            // Score-only slope trials use a stack and may revisit evicted
            // states. Every insertion still schedules its own expansion.
            auto [s,p,f]=move(slope ? pending.back():pending.front());
            if(slope) pending.pop_back(); else pending.pop_front();
            auto& epoch=reached[bucket(p)];
            if(auto it=epoch.find(s);it!=epoch.end() && it->second<f)continue;
            if((pressure && epoch.size()>1800000) || (slope && epoch.size()>1700000))epoch.clear();
            ++visited;
            advance(s,p,f);
            while(!local.empty()) {
                auto [z,v]=move(local.front());
                local.pop_front();
                if(auto it=suffix.find(z);it!=suffix.end() && it->second<v) continue;
                if((pressure && suffix.size()>1000000) || (slope && suffix.size()>500000)) suffix.clear();
                ++visited;
                advance(z,seam,v);
            }
            if(suffix.size()>(pressure?250000:150000)) suffix.clear();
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
#ifdef QR_CAP56
    if(argc!=5 || string(argv[1])=="fold")return 2;
#elif defined(QR_Q12)
    if(argc!=7 || string(argv[1])=="fold")return 2;
#elif defined(QR_Q7)
    if(argc!=6 || string(argv[1])=="fold")return 2;
#else
    if(argc!=3 && argc!=4) return 2;
#endif
    bool periodic=string(argv[1])=="fold";
    if(scoreOnly && (!periodic || argc!=4)) return 2;
    int cap=periodic?Search::seam-1:stoi(argv[1]),budget=stoi(argv[2]);
    vector<Edge> all;
    string x,y;
    int e,m,flag;
    Mask mask;
    while(cin>>x>>y>>e>>m>>mask>>flag)
        all.push_back({unhex(x),unhex(y),e,m,mask,bool(flag)});
    if(!cin.eof() || all.size()<100000) return 3;
#if defined(QR_ZERO_EXACT) || defined(QR_ZERO_PILCROW)
    static_assert(QR_H7==0 && scale==4 && !scoreOnly);
    if(!periodic || budget!=536 || argc!=4)return 2;
#endif
#ifdef QR_FIVE
    static_assert(QR_H7==5 && scale==4 && !scoreOnly);
    if(!periodic || budget!=534 || argc!=4)return 2;
#endif
    for(int dir:{1,-1}) {
        Search search(dir,cap,budget);
        search.periodic=periodic;
#ifdef QR_CAP56
        static_assert(QR_H7==6 && scale==4 && !scoreOnly);
        if(periodic || budget!=568 || cap!=461)return 2;
        search.load(argv[3]);
        search.readPairs(argv[4]);
#elif defined(QR_Q7)
        if(budget>504 || cap>269 || cap+8*QR_H7>390 || scale!=4 || scoreOnly)return 2;
        search.load(argv[3]);
        search.readDirect(argv[4],argv[5]);
#ifdef QR_Q12
        if(budget>496 || cap>256 || QR_H7>12)return 2;
        search.readTwo(argv[6]);
#endif
#else
        if(argc==4) search.load(argv[3]);
#endif
        for(auto& t:all) search.add(t);
#ifdef QR_Q7
        search.prepareClose();
#endif
        if(pressure) search.init_potentials();
        search.run();
    }
}
