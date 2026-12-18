// HKS24.md. Find first-dot queues after at most three d using a
// permissive prefix parser before putting a queue on the frontier.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

constexpr int CELLS = 24, CAP = 3;
struct Rule { string y; int d; bool dot; };
using Moves = unordered_map<string,vector<Rule>>;
using Costs = unordered_map<string,int>;

struct Prefix {
    struct Node {
        int price = CAP+1, mark = CAP+1;
        int next[256]{};
    };
    vector<Node> nodes = vector<Node>(3);
    void add(int phase,const string& x,int d,bool dot) {
        // Allow any remaining phase at every step independently.
        for (int start=0; start<=phase; ++start) {
            int i=start;
            for (unsigned char c:x) {
                int j=nodes[i].next[c];
                if (!j) {
                    j=nodes[i].next[c]=int(nodes.size());
                    nodes.emplace_back();
                }
                i=j;
            }
            int& cost=dot ? nodes[i].mark : nodes[i].price;
            cost=min(cost,d);
        }
    }
    bool possible(const string& q,int phase,int cells,int spare) const {
        auto parse=[&](auto&& self,int j,int n,int e) -> bool {
            if (!n) return false;
            if (j==int(q.size())) return true;
            int i=phase;
            for (int k=j; k<int(q.size()); ++k) {
                i=nodes[i].next[(unsigned char)q[k]];
                if (!i) return false;
                const Node& a=nodes[i];
                if (a.mark<=e) return true;
                if (a.price<=e && self(self,k+1,n-1,e-a.price)) return true;
            }
            // The final known bytes might start a longer word.
            return true;
        };
        return parse(parse,0,cells,spare);
    }
};

string decode(const string& a) {
    string out;
    for (size_t i=0; i<a.size(); i+=2) out+=char(stoi(a.substr(i,2),nullptr,16));
    return out;
}
string encode(const string& a) {
    string out;
    for (unsigned char c:a) {
        out+="0123456789abcdef"[c/16];
        out+="0123456789abcdef"[c%16];
    }
    return out;
}

int main() {
    Prefix prefix;
    array<Moves,3> exact,borrow;
    array<Costs,3> best;
    struct State { const string* q; int phase,paid; };
    // Pointers to the unordered_map keys remain valid after rehashing.
    vector<State> current;
    int starts;
    if (!(cin>>starts) || starts!=3) return 1;
    string a,b;
    while (starts-->0) {
        if (!(cin>>a)) return 2;
        auto [at,fresh]=best[0].emplace(decode(a),0);
        assert(fresh);
        current.push_back({&at->first,0,0});
    }
    int p,d,hit;
    while (cin>>p>>a>>b>>d>>hit) {
        string x=decode(a),y=decode(b);
        assert(0<=p && p<=2 && 0<=d && d<=CAP && 1<=x.size() && x.size()<=3 && y.size()==2);
        assert(x.size()<3 || d==2);
        assert(!hit || x.back()==char(0xb7) || x.back()==char(0x50));
        prefix.add(p,x,d,hit);
        exact[p][x].push_back({y,d,bool(hit)});
        if (x.size()>1 && x.back()==y[0])
            borrow[p][x.substr(0,x.size()-1)].push_back({y.substr(1),d,bool(hit)});
    }
    if (!cin.eof()) return 3;
    for (int n=1; n<CELLS; ++n) {
        vector<State> next;
        for (auto [ptr,phase,paid]:current) {
            const string& q=*ptr;
            int room=2*(CELLS-n)+(CAP-paid)/2;
            if (int(q.size())>=room && q.find(char(0xb7))==string::npos &&
                    q.find(char(0x50))==string::npos) continue;
            for (int j=phase; j<=min(phase+1,2); ++j) {
                auto apply=[&](const Moves& moves,const string& key) {
                    auto it=moves.find(key);
                    if (it==moves.end()) return;
                    for (const auto& e:it->second) {
                        int cost=paid+e.d;
                        if (cost>CAP) continue;
                        string r=q.substr(key.size())+e.y;
                        if (e.dot) {
                            cout<<n+1<<' '<<cost<<' '<<encode(r)<<'\n';
                            continue;
                        }
                        if (n+1==CELLS || !prefix.possible(r,j,CELLS-1-n,CAP-cost)) continue;
                        auto [at,fresh]=best[j].emplace(r,cost);
                        if (fresh || cost<at->second) {
                            at->second=cost;
                            next.push_back({&at->first,j,cost});
                        }
                    }
                };
                for (int k=1; k<=min(3,int(q.size())); ++k) apply(exact[j],q.substr(0,k));
                if (q.size()<3) apply(borrow[j],q);
            }
        }
        current=move(next);
    }
    cout<<0;
    for (auto& phase:best) cout<<' '<<phase.size();
    cout<<'\n';
}
