// First marked S cell in H K S, at most two d. See HKS32.md.
#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Rule {string y; int d; bool dot;};
using Moves=unordered_map<string,vector<Rule>>;
using Costs=unordered_map<string,int>;

string decode(const string& a) {
    string out;
    for(size_t i=0;i<a.size();i+=2) out+=char(stoi(a.substr(i,2),nullptr,16));
    return out;
}
string hexword(const string& a) {
    string out;
    for(unsigned char c:a) {
        out+="0123456789abcdef"[c/16];
        out+="0123456789abcdef"[c%16];
    }
    return out;
}

int main() {
    array<Moves,3> exact,borrow;
    array<Costs,3> cur;
    string a,b;
    int cells,cap,n;
    if(!(cin>>cells>>cap>>n) || cells>23 || cap>2) return 1;
    while(n-->0) {
        if(!(cin>>a)) return 2;
        cur[0][decode(a)]=0;
    }
    int phase,fee,hit;
    while(cin>>phase>>a>>b>>fee>>hit) {
        string x=decode(a),y=decode(b);
        if(x.empty() || x.size()>3 || y.size()!=2 || phase<0 || phase>2 || fee<0)
            return 3;
        if(fee>cap) continue;
        exact[phase][x].push_back({y,fee,bool(hit)});
        // If x reaches beyond the pending bytes yet leaves a positive
        // queue, it borrows just the first byte of the new pair.
        if(x.size()>=2 && x.back()==y[0])
            borrow[phase][x.substr(0,x.size()-1)].push_back({y.substr(1),fee,bool(hit)});
    }
    if(!cin.eof()) return 4;
    auto best=cur;
    for(int n=1;n<cells;n++) {
        array<Costs,3> next;
        for(int p=0;p<3;p++) for(auto& [q,paid]:cur[p]) {
            int room=2*(cells-n)+(cap-paid)/2;
            if(int(q.size())>=room && q.find(char(0xb7))==string::npos &&
                    q.find(char(0x50))==string::npos) continue;
            for(int j=p;j<=min(p+1,2);j++) {
                auto apply=[&](const Moves& moves,const string& key) {
                    auto it=moves.find(key);
                    if(it==moves.end()) return;
                    for(auto& e:it->second) {
                        int d=paid+e.d;
                        if(d>cap) continue;
                        string r=q.substr(key.size())+e.y;
                        if(e.dot) {
                            cout<<n+1<<' '<<d<<' '<<hexword(r)<<'\n';
                            continue;
                        }
                        auto [at,fresh]=best[j].emplace(r,d);
                        if(fresh || d<at->second) next[j][r]=at->second=d;
                    }
                };
                for(int k=1;k<=min(3,int(q.size()));k++) apply(exact[j],q.substr(0,k));
                if(q.size()<3) apply(borrow[j],q);
            }
        }
        cur=move(next);
    }
    cout<<0;
    for(auto& row:best) cout<<' '<<row.size();
    cout<<'\n';
}
