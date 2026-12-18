// Included in Tight. Track the letters from which B7 can first
// arise before a marked S. Prices and tests are in DOT_SOURCE.md.
    struct DotSource {
        static constexpr int wrap=128*128;
        vector<int> cost;
        static int pairId(unsigned char a,unsigned char b,bool w) {
            return 128+128*(a-128)+b-128+w*wrap;
        }
        void build(const unordered_map<string,vector<Step>>& rules,bool shared) {
            cost.assign(128+2*wrap,30000);
            array<vector<const Edge*>,256> by;
            using Item=pair<int,int>;
            priority_queue<Item,vector<Item>,greater<Item>> heap;
            auto offer=[&](int i,int w) {
                if (w<cost[i]) {
                    cost[i]=w;
                    heap.push({w,i});
                }
            };
            // A required strict word implies its first one or two bytes.
            auto need=[&](const string& x,int w) {
                offer(x.size()==1 ? (unsigned char)x[0]-128 : pairId(x[0],x[1],false),w);
            };
            if (shared) {
                need("\xa2\xb6",2);
                need("\xe3\x80\x8b",4);
                need("\xef\xbc\x97",4);
            }
            for (auto& [x,row]:rules) if (all_of(x.begin(),x.end(),[](unsigned char a){return a>=128;}))
            for (auto& t:row) if (t.mode==4 && t.e.y.size()==1) {
                unsigned char c=t.e.y[0];
                by[c].push_back(&t.e);
                if (c==0xb7 && x.find(char(c))==string::npos) need(x,1+2*t.e.d);
            }
            // An appended output is at the back. Undo its production
            // from a single position, an internal pair, or a wrapped pair.
            while (!heap.empty()) {
                auto [w,id]=heap.top();
                heap.pop();
                if (cost[id]!=w) continue;
                if (id<128) {
                    for(auto* e:by[128+id]) need(e->x,w+1+2*e->d);
                    continue;
                }
                id-=128;
                bool wrapped=id>=wrap;
                int a=128+id/128%128,b=128+id%128;
                for (auto* e:by[wrapped?a:b])
                    offer(wrapped ? pairId(e->x.back(),b,false) : pairId(a,e->x.front(),true),w+1+2*e->d);
            }
        }
        bool allows(const string& q,int budget) const {
            for (unsigned char c:q) if (cost[c-128]<=budget) return true;
            if (q.size()==1) return false;
            for (size_t i=1;i<q.size();i++)
                if (cost[pairId(q[i-1],q[i],false)]<=budget) return true;
            return cost[pairId(q.back(),q.front(),true)]<=budget;
        }
    };
    array<array<DotSource,2>,25> sources;
    bool canSupplyDot(const string& q, const State& s) {
        int d=lim.d-s.d, m=lim.words-s.count, h=lim.cells-s.pairs;
        if (reverse || s.marked || s.t!=lim.t || d>=20 || m>=87) return true;
        bool inS=s.page==30;
        if (lim.headers-s.headers!=(inS?24:52) ||
                (!inS && (s.mode!=4 || s.page<3 || s.page>24)) ||
                q.find(char(0xb7))!=string::npos ||
                !all_of(q.begin(),q.end(),[](unsigned char c){return c>=128;})) return true;
        // The rest after creating B7 costs at least 19 in m+2d,
        // rising to 20 when the 9-word five-d ending is impossible.
        int budget=m+2*d-(h<=2 || d<=4 ? 20:19);
        if (inS) return h>=3 && ((d>=4 && budget>=2 && q.find("\xa2\xb6")!=string::npos) ||
                                (d>=5 && budget>=4 && (q.find("\xe3\x80\x8b")!=string::npos ||
                                          q.find("\xef\xbc\x97")!=string::npos)));
        auto& tab=sources[s.page][h>=3];
        if (tab.cost.empty()) tab.build(fixed[s.page],h>=3);
        return tab.allows(q,budget);
    }
