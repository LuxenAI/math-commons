// A budgeted maximum on the normalized copy graph. See ONE_AREA.md.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

#ifdef NDEBUG
#error This verifier requires assertions
#endif

using namespace std;
struct Edge { int next, x, y; };

int main() {
    int n, cap, firstX, firstY;
    cin >> n >> cap >> firstX >> firstY;
    assert(cin && n>0 && 0<firstY && firstY<=cap && cap<=23648);
    vector<vector<Edge>> graph(n);
    vector<bool> terminal(n);
    int lag=firstY;
    for (int u=0;u<n;++u) {
        int end,count;
        cin >> end >> count;
        assert(cin && count>=0 && (!end || !count));
        terminal[u]=end;
        for (int i=0;i<count;++i) {
            Edge e;
            cin >> e.next >> e.x >> e.y;
            assert(cin && 0<=e.next && e.next<n && e.x>=0 && e.x<=128 && e.y>0);
            graph[u].push_back(e);
            lag=max(lag,e.y);
        }
    }
    // All updates go to a strictly later budget at most lag bits away.
    vector<vector<int>> ring(lag+1,vector<int>(n));
    vector<int> best(n);
    ring[firstY][0]=firstX;
    int record=0;
    for (int t=firstY;t<=cap;++t) {
        auto& row=ring[t%(lag+1)];
        vector<int*> future(lag+1);
        for (int d=1;d<=lag;++d)
            future[d]=ring[(t+d)%(lag+1)].data();
        int finish=0;
        for (int u=0;u<n;++u) {
            if (row[u]<=best[u]) continue;
            int value=best[u]=row[u];
            if (terminal[u]) finish=max(finish,value);
            for (const auto& e: graph[u]) {
                int& dest=future[e.y][e.next];
                dest=max(dest,value+e.x);
            }
        }
        if (finish>record) {
            record=finish;
            cout << t << ' ' << record << '\n';
            // Permit another excursion, including both possible extra
            // declarations at its joins with the rest of the stream.
            int& restart=future[firstY][0];
            restart=max(restart,record+firstX+24);
        }
        fill(row.begin(),row.end(),0);
    }
}

