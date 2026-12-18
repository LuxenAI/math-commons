// Continuations of the two fixed prefixes in PREFIX_23.md. Compile through prefix_23.py.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <cassert>
#include <iostream>
#include <set>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;

string decode(const string &s) {
    string v;
    for (size_t i=0; i<s.size(); i+=2) v+=char(stoi(s.substr(i,2),nullptr,16));
    return v;
}
const string lead=decode("a7a1a4a1b1a1b1");
constexpr int K=31,H=29,ASCII=32;
struct Rule {string x,y; int mask,value;};
struct State {
    string q;
    int mask,joins;
    bool operator==(const State&) const=default;
};
struct Hash {
    size_t operator()(const State &s) const {
        return hash<string>{}(s.q)^(size_t(s.mask)*0x9e3779b97f4a7c15ULL+s.joins);
    }
};
using Map=unordered_map<State,int,Hash>;
void keep(Map &out,State s,int v) {
    auto [i,inserted]=out.try_emplace(move(s),v);
    if (!inserted && v>i->second) i->second=v;
}
struct Index {
    vector<Rule> row[256],start;
    set<tuple<string,int,int>> roots;
    void add(Rule e) {
        const auto &x=e.x,&y=e.y;
        assert(y.size()<=2);
        // A negative difference would have to return via a proper suffix.
        if (x.size()<y.size()) assert(!y.ends_with(x));
        if (y.starts_with(x) && roots.emplace(y.substr(x.size()),e.mask,e.value).second)
            start.push_back(e);
        row[(unsigned char)x[0]].push_back(move(e));
    }
} page[32];
vector<int> singles;  // Includes the one-byte words on page 20.

void read() {
    string x,y;
    int p,t,m,h,nrow=0;
    set<int> codes;
    while (cin>>x>>y>>p>>t>>m>>h) {
        ++nrow;
        x=decode(x);
        y=decode(y);
        if (p>=3 && p<=24 && t==4 && y.size()==1) codes.insert(p);
        else if (p==20 && t==8) p=K;
        else if ((p==29 || p==30) && t==13) p=H;
        else continue;
        unsigned char first=x[0];
        bool kanji=x.size()==2 && (m>>20&1);
        bool hanzi=x.size()==2 && (m>>29&1) &&
                   ((first>=161 && first<=164) || (first>=176 && first<=250));
        int value=kanji?9:hanzi?5:0;
        if (y.size()==1 && x.size()>1 && x.ends_with(y)) assert(!value);
        page[p].add({x,y,m,value});
    }
    assert(nrow==182170 && cin.eof() && codes.size()==20);
    singles.assign(codes.begin(),codes.end());
}

Map initial() {return {{{lead,1<<15,0},0}};}
void advanceRows(const Map &in,int p,Map &out,int maxJoins,int needed=0) {
    for (const auto &[s,v]:in) {
        const string &q=s.q;
        if (p==ASCII) {
            if (q.empty() || (unsigned char)q[0]<128)
                keep(out,{q.empty()?q:q.substr(1)+q[0],s.mask,s.joins},v);
            continue;
        }
        for (const Rule &e:q.empty()?page[p].start:page[p].row[(unsigned char)q[0]]) {
            int both=s.mask&e.mask, j=s.joins+(both!=0);
            if (j>maxJoins) continue;
            string z=q+e.y;
            if (!z.starts_with(e.x)) continue;
            string r=z.substr(e.x.size());
            int value=v+e.value;
            // Only for two one-byte groups with no joins. The last shortening
            // gives no native credit, even when alignment precedes the end.
            if (value+9*max(0,int(r.size())-1)<needed) continue;
            keep(out,{move(r),both?both:e.mask,j},value);
        }
    }
}
int highest(const Map &rows) {
    int value=-1;
    for (const auto &[s,v]:rows) if (s.q.empty()) value=max(value,v+32*s.joins);
    return value;
}

void single() {
    // Keep processing after a return to zero. Only identities can then match.
    for (int p:singles) if (p!=20) {
        Map rows=initial();
        for (int n=1; n<=24; n++) {
            Map next;
            advanceRows(rows,p,next,6);
            rows.swap(next);
            int maxValue[7]={-1,-1,-1,-1,-1,-1,-1};
            for (const auto &[s,v]:rows) if (s.q.empty())
                maxValue[s.joins]=max(maxValue[s.joins],v);
            for (int j=0; j<=6; j++) if (maxValue[j]>=0)
                cout<<"single "<<p<<" "<<n<<" "<<j<<" "<<maxValue[j]<<'\n';
        }
    }
}

void twoByteGroups() {
    // first[p] has taken only page p. second[p] has changed to p once.
    Map first[25],second[25],all;
    for (int n=1; n<=20; n++) {
        Map next;
        for (int p:singles) {
            if (n==1) first[p]=initial();
            Map a,b;
            advanceRows(first[p],p,a,0,27);
            first[p].swap(a);
            for (const auto &[s,v]:first[p]) keep(next,s,v);
            advanceRows(second[p],p,b,0,27);
            advanceRows(all,p,b,0,27);
            second[p].swap(b);
        }
        all.swap(next);
    }
    for (int p:singles) assert(highest(second[p])<27);
    cout<<"BB 20 0 27 excluded\n";
}

Map natives(Map rows,int label,int cells,int joins) {
    while (cells--) {
        Map next;
        advanceRows(rows,label,next,joins);
        rows.swap(next);
    }
    return rows;
}

void mixed(int label,int h,int b,bool ascii,int joins,int need,bool byteFirst) {
    int high=-1;
    for (int p:singles) {
        if (p==20 && label==K) continue;  // All 20, already excluded separately.
        Map rows=initial(),used;
        if (!byteFirst) rows=natives(move(rows),label,h,joins);
        for (int n=0; n<b+ascii; n++) {
            Map v,w;
            advanceRows(rows,p,v,joins);
            if (ascii) {
                advanceRows(used,p,w,joins);
                advanceRows(rows,ASCII,w,joins);
                used.swap(w);
            }
            rows.swap(v);
        }
        if (ascii) rows.swap(used);
        if (byteFirst) rows=natives(move(rows),label,h,joins);
        high=max(high,highest(rows));
    }
    assert(high<need);
    cout<<(label==K?'K':'H')<<" "<<h<<" "<<b<<" "<<ascii<<" "<<joins<<" "<<need
        <<" "<<byteFirst<<" excluded\n";
}

int main() {
    read();
    single();
    twoByteGroups();
    for (bool first:{false,true}) {
        mixed(K,1,18,true,0,3,first);
        mixed(K,1,19,false,1,35,first);
        mixed(K,2,17,false,0,3,first);
        mixed(H,2,17,false,0,3,first);
        mixed(K,3,16,false,0,11,first);
    }
}
