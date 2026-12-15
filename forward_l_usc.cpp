// A bounded reverse traversal for one shared Hanzi segment.
// See FORWARD_L_USC.md. Both included sections come from forward_76.cpp.
#include "usc_words.inc"

// Complete words of an active UTF-8 suffix must have a listed
// nonidentity spelling. In reverse, only the last word may be partial.
bool valid(const Word& q) {
    int n = 0;
    for (int i = 0; i < int(q.size()); i++) {
        Byte c = q[i];
        if (128 <= c && c < 192) {
            if (++n > 2) return false;
        } else if (width(c) == n+1 && exact.contains(q.substr(i-n, n+1))) {
            n = 0;
        } else {
            return false;
        }
    }
    return true;
}

vector<Memo> impossible(1<<18);

// A failed traversal excludes the same pending string with no greater
// remaining excess. Include whether a dot has already been processed.
bool enter(const Word& q, int allowance) {
    vector<pair<Word,int>> todo{{q+char(0), allowance}};
    unordered_map<Word,int> seen;
    seen.emplace(todo[0]);
    while (!todo.empty()) {
        auto [r, left] = move(todo.back());
        todo.pop_back();
        bool mark = r.back();
        r.pop_back();
        if (mark && valid(r) && closes(r, left)) return true;
        const auto& options = r.size() == 1 ? shortShared[Byte(r[0])] : shared[cell(r)];
        for (const Spelling& step : options) {
            int next = left-step.d;
            if (next < 0) continue;
            Word v = (r+step.x).substr(2);
            if (v.empty() || !possible(v)) continue;
            v += char(mark || cell(step.y) == 0xa4a1);
            auto& a = impossible[hash<Word>{}(v)%impossible.size()];
            if (a.q == v && a.best >= next) continue;
            auto [it, added] = seen.try_emplace(v, next);
            if (!added && it->second >= next) continue;
            it->second = next;
            todo.emplace_back(move(v), next);
        }
    }
    for (const auto& [v, w] : seen) {
        auto& a = impossible[hash<Word>{}(v)%impossible.size()];
        if (a.q != v || a.best < w) a = {v, w};
    }
    return false;
}

#include "usc_graph.inc"

int main(int argc, char** argv) {
    assert(argc == 6);
    ifstream derivations(argv[1]), prices(argv[2]), limits(argv[3]), words(argv[4]);
    assert(derivations && prices && limits && words);
    readGraph(derivations);
    contained = string(argv[5]) == "contained";
    int w;
    while (prices >> w) maxPrice.push_back(w);
    assert(prices.eof() && maxPrice.size() > 1);
    maxLength = int(maxPrice.size())-1;
    vector<int> spare(maxPrice.size());
    readWords(words);
    if (contained) {
        assert(enter(decode("b1a1a4"), 0));
        for (int& price : spare) {
            limits >> price;
            assert(limits);
        }
    } else {
        readLimits(limits);
        assert(maxLength+1 == int(maxPrice.size()));
        assert(closes(decode("b7"), 0));
        int budget[2];
        for (int t = 0; t < 2; t++) {
            budget[t] = allowance[1][4][t];
            allowance[1][4][t] = 6;
        }
        inspect(decode("a4a182c3"), 1);
        assert(wins.contains({decode("a4a182c3"), decode("82c3b7"), 1, 0}));
        assert(wins.contains({decode("a4a182c3"), decode("82c3b7c2"), 1, 1}));
        wins.clear();
        for (int t = 0; t < 2; t++) allowance[1][4][t] = budget[t];
    }
    prepare();
    for (auto [price, id] : roots) walk(id, price, Word(1,0), Word(1,0));
    if (contained) {
        assert(queues.at(decode("b1a1a1a1a4")) == 28);
        for (const auto& [q, price] : queues) {
            int gap = spare.at(q.size())-price;
            assert(gap < 0 || !enter(q, gap/2));
        }
    }
    cout << queues.size() << " " << wins.size() << endl;
    for (const auto& [key, price] : wins) {
        auto [q,u,h,d] = key;
        cout << encode(q) << ' ' << encode(u) << ' ' << h << ' ' << d << ' ' << price << endl;
    }
}
