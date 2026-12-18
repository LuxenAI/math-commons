// Potential certificates on the projected three- and four-scalar queues.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <deque>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

using Key = uint64_t;
#ifndef QUEUE_LIMIT
#define QUEUE_LIMIT 3
#endif
static_assert(QUEUE_LIMIT==3 || QUEUE_LIMIT==4);
constexpr int BITS=8*QUEUE_LIMIT;
struct Rule { int prefix, text, page, mode, aligned; };
struct Edge { int target, x, y; bool x_rebate, y_rebate; };
vector<Rule> rules[3][17];
unordered_map<Key,int> indices;
vector<Key> nodes;
vector<int> terminals;
vector<vector<Edge>> graph;

int index_of(Key key) {
    auto [it,fresh] = indices.emplace(key,indices.size());
    if (fresh) nodes.push_back(key);
    return it->second;
}

void build() {
    int start, count;
    cin >> start >> count;
    while (count--) {
        int p,c;
        Rule z;
        cin >> p >> c >> z.prefix >> z.text >> z.page >> z.mode >> z.aligned;
        assert(cin && p>=0 && p<3 && c>=0 && c<17);
        assert((z.mode==8)==(z.aligned==20));
        rules[p][c].push_back(z);
    }
    // Bytes from low to high: queue entries, prefix, aligned
    // label, shifted page. Aligned 31 is undecided Hanzi, 32 is a
    // just-opened Hanzi run on 29. Opener ” is dual on 29 and 30.
    index_of(start | (Key(31)<<(BITS+8)) | (Key(15)<<(BITS+16)));
    for (size_t i=0; i<nodes.size(); ++i) {
        const Key u=nodes[i];
        Key q=u&((Key(1)<<BITS)-1);
        int p=(u>>BITS)&255, a=(u>>(BITS+8))&255, e=u>>(BITS+16);
        const bool pending=a==32;
        if (pending) a=29;
        int tail=q>>8, shift=tail>=65536 ? 24 : tail>=256 ? 16 : tail ? 8 : 0;
        graph.emplace_back();
        if (!q && !p) {
            terminals.push_back(i);
            continue;
        }
        for (auto z : rules[p][q&255]) {
            Key v=tail | (Key(z.text)<<shift);
            if (v>>BITS) continue;
            int next=z.aligned;
            if (next==31 && a!=20) next=a;
            const bool change=(next!=a && !(a==31 && next!=20));
            const bool segment=(z.page!=e || (next==20)!=(a==20));
            const int x=13+change*(z.mode==8 ? 28 : 32);
            const int y=13+(z.page!=e)*12+segment*(z.mode==8 ? 16 : 20);
            if (change && next==29) next=32;
            int j=index_of(v | (Key(z.prefix)<<BITS) | (Key(next)<<(BITS+8)) | (Key(z.page)<<(BITS+16)));
            graph[i].push_back({j,x,y,pending && change,
                                segment && z.page==29 && z.mode==13});
        }
    }
    size_t total=0;
    for (auto& row : graph) total+=row.size();
    assert(terminals.size()==2);
    if (QUEUE_LIMIT==3) assert(graph.size()==51791 && total==1270096);
    else assert(graph.size()==1102095 && total==20986973);
    cout << graph.size() << " states " << total << " edges " << terminals.size() << " terminals\n";
}

int price(int wide,int band,bool rebate) {
    return wide-(wide>13 ? 4-2*band : 0)-(band==0 && rebate);
}

void certificate(int ix,int iy,int a,int b,int expected) {
    auto weight = [&](const Edge& z) -> int64_t {
        return b*price(z.y,iy,z.y_rebate)-a*price(z.x,ix,z.x_rebate);
    };
    const int64_t inf=1LL<<50;
    const int opener=b*price(45,iy,false)-a*price(45,ix,false);
    vector<int64_t> d(graph.size(),inf);
    vector<bool> active(graph.size(),false);
    d[0]=opener;
    deque<int> queue{0};
    while (!queue.empty()) {
        int i=queue.front();
        queue.pop_front();
        active[i]=false;
        for (const Edge& z : graph[i]) {
            int j=z.target;
            auto v=d[i]+weight(z);
            if (v>=d[j]) continue;
            d[j]=v;
            if (!active[j]) {
                queue.push_back(j);
                active[j]=true;
            }
        }
    }
    // Independently check all potential inequalities, including endpoints.
    assert(d[0]==opener);
    for (size_t i=0; i<graph.size(); ++i) {
        assert(d[i]!=inf);
        for (const Edge& z : graph[i]) assert(d[z.target]-d[i]<=weight(z));
    }
    int64_t best=inf;
    for (int i : terminals) best=min(best,d[i]);
    assert(best==expected);
    cout << "Bands " << ix << ',' << iy << "   " << b << "Y - " << a << "X >= " << best << '\n';
}

int main() {
    build();
    for (int k=0;k<6;++k) {
        int i,j,a,b,c;
        cin >> i >> j >> a >> b >> c;
        assert(cin);
        certificate(i,j,a,b,c);
    }
}
