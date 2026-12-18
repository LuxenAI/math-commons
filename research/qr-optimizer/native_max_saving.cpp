// For each exact aligned price, minimize competing bits. Trace only the
// best representative under each pair of capacity limits.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

struct Edge { int from, to, dx, dy; };
struct Query {
    int lo, hi, cap;
    int x=0, y=0, end=-1;
};

int main() {
    int n, m, k, q, limit;
    std::cin >> n >> m >> k >> q >> limit;
    assert(n>0 && m>0 && m<32768 && k>0 && q>0 && limit>0 && limit<=23648);
    std::vector<int> ends(k);
    for (int &v:ends) {
        std::cin >> v;
        assert(v>0 && v<n);
    }
    std::vector<Query> cases(q);
    for (auto &r:cases) {
        std::cin >> r.lo >> r.hi >> r.cap;
        assert(0<r.lo && r.lo<=r.hi && r.hi<=limit && r.cap<=limit);
    }
    std::vector<Edge> edges(m);
    int span=0;
    for (auto &e:edges) {
        std::cin >> e.from >> e.to >> e.dx >> e.dy;
        assert(std::cin && e.from>=0 && e.from<n && e.to>=0 && e.to<n);
        assert(e.dx>0 && e.dx<=45 && e.dy>0 && e.dy<=45);
        span=std::max(span,e.dx+1);
    }
    // Only the preceding span-1 rows affect a price. A previous edge
    // suffices to reconstruct a plan, since it also fixes the source X.
    const int inf=limit+1;
    std::vector<std::vector<int>> cost(span,std::vector<int>(n,inf));
    std::vector<std::vector<short>> pred(limit+1,std::vector<short>(n,-1));
    cost[0][0]=0;
    for (int x=0;x<=limit;++x) {
        auto &row=cost[x%span];
        int v=ends.front();
        for (int u:ends) if (row[u]<row[v]) v=u;
        int y=row[v];
        if (y<=limit) {
            std::cout << x << " " << y << "\n";
            for (auto &r:cases) {
                if (x<r.lo || x>r.hi || y>r.cap || x<=y) continue;
                if (x-y>=r.x-r.y) {
                    r.x=x;
                    r.y=y;
                    r.end=v;
                }
            }
        }
        for (int i=0;i<m;++i) {
            const auto &e=edges[i];
            if (x+e.dx>limit) continue;
            int &next=cost[(x+e.dx)%span][e.to];
            int alt=row[e.from]+e.dy;
            if (alt<next) {
                next=alt;
                pred[x+e.dx][e.to]=static_cast<short>(i);
            }
        }
        std::fill(row.begin(),row.end(),inf);
    }
    std::cout << "Paths\n";
    for (const auto &r:cases) {
        std::cout << r.x << " " << r.y;
        int v=r.end, y=r.y;
        for (int x=r.x;x>0;) {
            int i=pred[x][v];
            const auto &e=edges.at(i);
            assert(x>=e.dx && e.to==v);
            std::cout << " " << i;
            x-=e.dx;
            y-=e.dy;
            v=e.from;
        }
        assert(y==0 && v==(r.x ? 0 : -1));
        std::cout << "\n";
    }
}
