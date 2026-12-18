// Positive leads through ordinary and shared Hanzi, then one byte page.
// Compile and run from gsc_price.py. See GSC_PRICE.md.
#include <bits/stdc++.h>
using namespace std;

constexpr int split_at = 21, max_cells = 32, limit = 664;
constexpr int B7 = 0xb7, C2 = 0xc2;

string decode(const string &hex) {
    string s;
    for (size_t i = 0; i < hex.size(); i += 2)
        s.push_back(stoi(hex.substr(i, 2), nullptr, 16));
    return s;
}

string encode(const string &s) {
    ostringstream out;
    for (unsigned char b: s) out << hex << setw(2) << setfill('0') << int(b);
    return out.str();
}

struct Move {
    string x, y;
    bool dot;
};

vector<Move> step[2][65536];

void read_hanzi() {
    int size;
    cin >> size;
    for (int i = 0; i < size; ++i) {
        int shared, dot;
        string a, b;
        cin >> a >> b >> shared >> dot;
        Move r{decode(a), decode(b), bool(dot)};
        assert(cin && r.x.size() >= 1 && r.x.size() <= 3 && r.y.size() == 2);
        int lead = (unsigned char)r.x[0] * 256;
        for (int phase: {0, 1}) {
            if (phase ? !shared : (shared && !dot)) continue;
            step[phase][lead].push_back(r);
            if (r.x.size() >= 2)
                step[phase][lead + (unsigned char)r.x[1]].push_back(r);
            else
                for (int j = 128; j < 256; ++j) step[phase][lead + j].push_back(r);
        }
    }
}

int key(const string &q, int i) {
    return 256 * (unsigned char)q[i] + (unsigned char)q[i+1];
}

// Parse the known bytes once. Keep separate minima for the number of
// words and the earliest appended B7. Allow arbitrary bytes beyond q.
bool possible_dot(const string &q, int left) {
    if (left <= 0) return false;
    int m = q.size();
    int dist[max_cells + 1], first[max_cells + 1];
    fill(dist, dist + m + 1, 500);
    fill(first, first + m + 1, 500);
    dist[0] = 0;
    for (int i = 0; i < m; ++i) {
        if (dist[i] >= left) continue;
        if ((unsigned char)q[i] == B7 || ((unsigned char)q[i] == C2 &&
            (i+1 == m || (unsigned char)q[i+1] == B7))) return true;
        if (dist[i]+1 >= left) continue;
        for (const Move &r: step[0][key(q, i)]) {
            if (r.dot) continue;
            if (r.x.size() == 3 && i+2 < m && r.x[2] != q[i+2]) continue;
            int j = min(m, i + (int)r.x.size());
            dist[j] = min(dist[j], dist[i]+1);
            first[j] = min(first[j], first[i]);
            for (int k: {0, 1})
                if ((unsigned char)r.y[k] == B7) first[j] = min(first[j], 2*dist[i]+k);
        }
    }
    return dist[m] < left && min(first[m], 2*dist[m]) <= 3*(left - dist[m]);
}

using Entries = vector<pair<int, string>>;

Entries forward(ofstream &prefix) {
    unordered_set<string> seen[2];
    vector<string> row[2];
    Entries marked;
    for (int i = 128; i < 256; ++i)
        for (const Move &r: step[0][i*256])
            if (r.x.size() == 1 && r.x[0] == r.y[0] && seen[0].insert(r.y.substr(1)).second)
                row[0].push_back(r.y.substr(1));
    for (int n = 1; n <= max_cells; ++n) {
        for (int s: {0, 1}) for (const string &q: row[s]) {
            if (n <= split_at) prefix << s << ' ' << n << ' ' << encode(q) << '\n';
            if (s) marked.emplace_back(n, q);
        }
        if (n == max_cells) break;
        vector<string> next[2];
        for (int s: {0, 1}) for (const string &q: row[s]) {
            for (const Move &r: step[s][key(q, 0)]) {
                if (q.size() + 2 <= r.x.size()) continue;
                if (r.x.size() == 3 && r.x[2] !=
                        (q.size() >= 3 ? q[2] : r.y[2 - q.size()])) continue;
                if (q.size() == 1 && r.x.size() >= 2 && r.x[1] != r.y[0]) continue;
                string out = (q + r.y).substr(r.x.size());
                int state = s || r.dot;
                if (!state && n+1 > split_at && !possible_dot(out, max_cells-n-1)) continue;
                if (seen[state].insert(out).second) next[state].push_back(move(out));
            }
        }
        for (int s: {0, 1}) row[s].swap(next[s]);
    }
    cout << "Marked queues through " << max_cells << " cells " << marked.size() << endl;
    return marked;
}

struct Label {
    int byte, height, extra;
};

struct Page {
    vector<int> one[256], two[256][256];
    vector<pair<int, int>> three[256][256];
    bool lead[256]{}, root[256]{};
    int dist[2][256][256];
    vector<Label> cells[2*max_cells][max_cells+1];
    int cap;

    void read() {
        int rules, arcs;
        cin >> rules >> arcs;
        for (int i = 0; i < rules; ++i) {
            string hex;
            int y;
            cin >> hex >> y;
            string x = decode(hex);
            int a = (unsigned char)x[0], b = (unsigned char)x[1];
            if (x.size() > 1 && x.back() == char(y)) {
                assert(x.size() == 2);
                root[a] = true;
            }
            if (x.size() == 1) {
                if (a != y) one[a].push_back(y);
            } else if (x.size() == 2) two[a][b].push_back(y);
            else {
                assert(x.size() == 3);
                three[a][b].emplace_back((unsigned char)x[2], y);
                lead[a] = true;
            }
        }
        memset(dist, 0x3f, sizeof(dist));
        for (int i = 0; i < arcs; ++i) {
            int a, b, w, d;
            cin >> a >> b >> w >> d;
            dist[w][a][b] = d;
        }
        assert(cin);
    }

    void add(vector<Label> &row, int y, int h, int d) {
        if (h+d >= cap) return;
        for (Label r: row)
            if (r.byte == y && r.height <= h && r.extra <= d) return;
        row.push_back({y, h, d});
        for (int z: one[y]) add(row, z, h+1, d);
    }

    // All cuts are intervals of length m in two copies of q.
    int terminal(const string &q, int t) {
        int m = q.size(), best = 999;
        assert(m >= 1 && m <= max_cells);
        if (m > 1) for (int i = 0; i < m; ++i) {
            int a = (unsigned char)q[i], b = (unsigned char)q[(i+1)%m];
            if (dist[i+1 == m][a][b] > t) return best;
        }
        for (int k = 1; k <= m; ++k) {
            // At most two bytes disappear per outside contraction.
            cap = t - (m-k+1)/2;
            for (int i = 0; i+k < 2*m; ++i) {
                auto &out = cells[i][k];
                out.clear();
                if (k == 1) add(out, (unsigned char)q[i%m], i >= m ? -1 : 0, i >= m);
                for (int f = 1; f < k; ++f) for (Label a: cells[i][f]) {
                    for (Label b: cells[i+f][k-f]) for (int y: two[a.byte][b.byte]) {
                        int h = max(a.height, b.height);
                        add(out, y, h+1, a.extra + b.extra + h);
                    }
                    if (!lead[a.byte]) continue;
                    for (int g = 1; f+g < k; ++g) for (Label b: cells[i+f][g])
                        for (auto [z, y]: three[a.byte][b.byte])
                            for (Label c: cells[i+f+g][k-f-g]) if (z == c.byte) {
                                int h = max({a.height, b.height, c.height});
                                add(out, y, h+1, a.extra + b.extra + c.extra + 2*h);
                            }
                }
                if (k == m) for (Label a: out)
                    if (root[a.byte]) best = min(best, a.height + a.extra + 1);
            }
        }
        return best;
    }
};

int main(int argc, char **argv) {
    assert(argc == 2);
    ofstream prefix(argv[1]);
    read_hanzi();
    Entries queues = forward(prefix);
    prefix.close();
    assert(prefix && queues.size() == 960755);
    int pages;
    cin >> pages;
    assert(pages == 19);
    for (int i = 0; i < pages; ++i) {
        int page;
        cin >> page;
        auto p = make_unique<Page>();
        p->read();
        int hits = 0;
        for (const auto &[n, q]: queues) {
            int t = (limit - 80 - 13*n)/8;
            int steps = p->terminal(q, t);
            if (steps <= t) {
                cout << "Reached " << 80 + 13*n + 8*steps << " bits, page " << page
                     << ", queue " << encode(q) << endl;
                assert(page == 22 && n == 21 && steps == 37 &&
                       encode(q) == "c8a1b1a1b1e9d1a1b1a1a4");
                ++hits;
            }
        }
        assert(hits == (page == 22));
    }
}
