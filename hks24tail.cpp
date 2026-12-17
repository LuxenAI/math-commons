// HKS24.md. ROUND_PRICE.md with one word charged per C scalar,
// including low rotations, and an exact finite language on entry.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int states,limit,budget;
struct Path {
    int end,d,cost;
};
struct Matrix {
    vector<vector<Path>> rows;
    vector<int> active;
    Matrix():rows(2*states) {}
    void clear() {
        for (int i:active) rows[i].clear();
        active.clear();
    }
    void put(int i,int j,int d,int cost) {
        if (d>budget || cost>=limit) return; // Reserve the terminal.
        auto& row=rows[i];
        for (auto& a:row) if (a.end==j) {
            if (a.d<=d && a.cost<=cost) return;
            if (a.d>=d && a.cost>=cost) {
                a={j,d,cost};
                return;
            }
        }
        if (row.empty()) active.push_back(i);
        row.push_back({j,d,cost});
    }
    void extend(const Matrix& a,int d,int cost) {
        for (int i:a.active) for (auto& u:a.rows[i])
            put(i,u.end,d+u.d,cost+u.cost);
    }
    void compose(const Matrix& a,const Matrix& b,int d=0,int cost=0) {
        for (int i:a.active) for (auto& u:a.rows[i])
            for (auto& v:b.rows[u.end])
                put(i,v.end,d+u.d+v.d,cost+u.cost+v.cost);
    }
};
struct Rule {int n,y,d,x[3];};

int main() {
    int edges,moves;
    if (!(cin>>states>>limit>>budget>>edges>>moves)) return 1;
    assert(states>=3 && limit>=1 && budget>=0);
    vector<Matrix> plain(256),current(256),next(256);
    Matrix temp;
    for (int k=0;k<edges;k++) {
        int c,i,j;
        if (!(cin>>c>>i>>j)) return 2;
        assert(64<=c && c<256 && 0<=i && i<states && 0<=j && j<states);
        plain[c].put(i,j,0,0);
        current[c].put(i,j,0,0);
        if (j==2) current[c].put(i,states,0,0); // Jump from accept to start.
    }
    vector<pair<int,int>> roots;
    vector<Rule> rules;
    Matrix left,right;
    for (int k=0;k<moves;k++) {
        Rule r{};
        if (!(cin>>r.n>>r.y>>r.d)) return 3;
        assert(1<=r.n && r.n<=3 && 64<=r.y && r.y<256 && r.d>=0);
        for (int i=0;i<r.n;i++) {
            if (!(cin>>r.x[i])) return 4;
            assert(64<=r.x[i] && r.x[i]<256);
        }
        rules.push_back(r);
        if (r.n>1 && r.x[r.n-1]==r.y) {
            assert(r.n==2);
            roots.emplace_back(r.x[0],r.d);
        }
        // A rewritten letter of the partial pass spends one word.
        const Matrix* m=&plain[r.x[0]];
        for (int i=1;i<r.n;i++) {
            Matrix& t=i==1 ? left:right;
            t.clear();
            t.compose(*m,plain[r.x[i]]);
            m=&t;
        }
        for (int i:m->active) for (auto& a:m->rows[i])
            current[r.y].put(i+states,a.end+states,r.d,1);
    }
    int answer=limit+1;
    for (int depth=0;depth<limit;depth++) {
        for (auto [c,d]:roots)
            for (int i:current[c].active)
                for (auto& a:current[c].rows[i])
                    if (a.end==i+states && a.d+d<=budget)
                        answer=min(answer,a.cost+1);
        if (depth+2>=answer) break; // Each full pass costs at least one.
        for (auto& t:next) t.clear();
        for (const auto& r:rules) {
            auto& m=next[r.y];
            if (r.n==1) m.extend(current[r.x[0]],r.d,1);
            else if (r.n==2) m.compose(current[r.x[0]],current[r.x[1]],r.d,1);
            else {
                temp.clear();
                temp.compose(current[r.x[0]],current[r.x[1]]);
                m.compose(temp,current[r.x[2]],r.d,1);
            }
        }
        current.swap(next);
    }
    cout<<answer<<'\n';
}
