    // Full 104-bit patterns with no excess bytes in Byte words. See QUEUE_WORDS.md.
    struct QueueWords {
        // One edge per strict spelling and label. Different words with
        // the same spelling, prices and mask have identical effects
        // on a prefix already present in the queue.
        struct Rule {
            Mask mask;
            int d, k;
            bool dot;
        };
        struct Node {
            array<int,256> next{};
            vector<Rule> edges;
            bool longer=false;
        };
        vector<Node> trie;
        array<unsigned char,65536> pair{};
        QueueWords():trie(31) {}
        void add(const Edge& e,int mode) {
            int p=e.page;
            if (p<=24 && mode==4 && e.y.size()==1 && e.x.size()==2) {
                auto& value=pair[256*(unsigned char)e.x[0]+(unsigned char)e.x[1]];
                value=max(value,(unsigned char)(2-e.d));
            }
            if (p>24 && p!=30
#ifdef QR_WORDS104
                    && !(p==29 && mode==13)
#endif
                    ) return;
            if (p==20 && mode!=8) {
#if defined(QR_WORDS100) || defined(QR_WORDS104)
                if (e.y.size()!=1) return;
                p=25; // halfwidth on 20, separate from Kanji
#else
                return;
#endif
            }
            for (unsigned char c:e.x) {
                int j=trie[p].next[c];
                if (!j) {
                    j=int(trie.size());
                    trie[p].longer=true;
                    trie[p].next[c]=j;
                    trie.emplace_back();
                }
                p=j;
            }
            for (auto& a:trie[p].edges)
                if (a.mask==e.mask && a.d==e.d && a.k==e.k && a.dot==e.dot) return;
            trie[p].edges.push_back({e.mask,e.d,e.k,e.dot});
        }
        bool singletons(const string& r,int m,int d) const {
            int n=int(r.size());
            int waste=2*m-n, plain=m+d-n-1;
            if (waste<0 || plain<0) return false;
            int a[35]={},b[35]={};
            // Leave up to two old bytes for a strict word that reaches
            // into a later singleton. Stopping earlier only relaxes.
            for (int i=min(n-3,31);i>=0;i--) {
                unsigned char c=r[i],f=r[i+1];
                a[i]=a[i+1]+2;
                b[i]=b[i+1]+1;
                if (int w=pair[256*c+f]) {
                    a[i]=min(a[i],a[i+2]+1);
                    b[i]=min(b[i],b[i+2]+2-w);
                }
                if (c>=0xe0 && c<=0xef && (f&0xc0)==0x80 && (r[i+2]&0xc0)==0x80) {
                    a[i]=min(a[i],a[i+3]);
                    b[i]=min(b[i],b[i+3]+1);
                }
            }
            return a[0]<=waste && b[0]<=plain;
        }
        // The unconsumed length includes words emitted since this
        // prefix began. Stop at the end of the old bytes, or sooner
        // if the search branches too much. Both stops admit the state.
        struct Budget {int n,m,d,k,u,length;Mask mask;};
        bool allows(const string& r,int p,int slack,Budget b,bool hit,bool exact=false,bool late=false) const {
#ifdef QR_NATIVE40
            static constexpr int ceiling=40;
#else
            static constexpr int ceiling=25;
#endif
            int attempts=0;
            bool high=p!=20 && all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;});
            auto walk=[&](auto&& self,int i,int page,Budget a,bool dot)->bool {
                int plain=a.m+a.d-a.length;
                if (page>0) {
                    if (a.d<3 || a.m<9 || a.n<int(!dot) ||
                            plain<(a.m<=ceiling?9:2)+int(!dot)) return false;
                    if (exact && !late && ((a.d==3 && (a.m<15 || (!dot && a.u<=1))) ||
                                  (a.d==4 && a.m<10))) return false;
                    if (a.m<=ceiling && (page==30 || (exact && (page==20 || page==25 || page==29)))) {
                        if (a.length+int(!dot)-a.d>nativeLimit(a.m,high)) return false;
                    }
                } else if (plain<1 || 2*a.m<a.length) return false;
                if (i>=int(r.size()) || ++attempts>48) return true;
                // Positive pages are the current D or S. Negative
                // pages denote a fixed final singleton assignment.
                auto read=[&](int next)->bool{
                    if (next<0 && late) return true;
                    bool native=next==30 || next==20 || next==29;
                    if (native ? !a.n:!a.m) return false;
                    int h=next<0 ? -next:next;
                    for (int j=i;j<int(r.size());j++) {
                        h=trie[h].next[(unsigned char)r[j]];
                        if (!h) return false;
                        for (auto& w:trie[h].edges) {
                            if (w.d>a.d || w.k>a.k) continue;
                            Mask common=w.mask&a.mask;
                            if (common && !a.u) continue;
                            Budget z{a.n-native,a.m-!native,a.d-w.d,a.k-w.k,a.u-int(bool(common)),
                                     a.length+native+i-j,common?common:w.mask};
                            if (self(self,j+1,next,z,dot || w.dot)) return true;
                        }
                    }
                    return trie[h].longer;
                };
                if (page<0) return read(page);
                if (dot && a.n<=min(slack,a.u+1)) {
                    if (read(-22) || (a.d>=4 && read(-7))) return true;
                    if ((a.d>=7 && read(-21)) || (a.d>=9 && read(-23))) return true;
                }
                return read(page) || (page!=30 && read(30));
            };
            return walk(walk,0,p,b,hit);
        }
    } queueWords;

    bool allowsEnding(const string& r,const State& s) const {
        if (reverse || lim.full!=1 || lim.headers!=104 || lim.t) return true;
        // B K B on 20 would be the only assignment after S.
        if (s.headers==92 && s.page==20 && s.mode==8 && s.marked && lim.d<20) return false;
        if (s.mode!=4 || s.page==20 || !s.marked ||
                (s.headers!=80 && s.headers!=104)) return true;
        if (lim.cells-s.pairs>lim.u-s.u+1) return false;
        if (s.ascii<lim.ascii &&
                any_of(r.begin(),r.end(),[](unsigned char c){return c<128;})) return true;
        return queueWords.singletons(r,lim.words-s.count,lim.d-s.d);
    }
#ifdef QR_WORDS100
    // WORDS100.md. A direct D S C ending. All native cells
    // must have been used by the switch to the final C.
    bool allows100(const string& r,const State& s) const {
        if (reverse || lim.full!=1 || lim.headers!=100 || lim.ascii) return true;
        int m=lim.words-s.count,d=lim.d-s.d,p=s.page;
        if (d>8 || m>36) return true;
        if (p==30) {
            if (s.headers!=76) return true;
        } else if (s.headers!=48 || s.marked) return true;
        else if (p>=25 || (p==20 && s.mode==4)) {
            if (lim.t>s.t) return true;
            p=p==20 ? 25:30;  // only halfwidth, or next step must be S
        }
        return queueWords.allows(r,p,0,
            {lim.cells-s.pairs,m,d,lim.k-s.k,lim.u-s.u,int(r.size()),s.mask},s.marked,true);
    }
#endif
    bool allowsThroughS(const string& r,const State& s) const {
        if (reverse || lim.full!=1 || lim.headers!=104 || lim.t) return true;
#if defined(QR_NATIVE40) && defined(QR_ASCII104)
        // NATIVE40.md. A low rotation can first occur on the
        // final singleton page. The parser stops at that change.
        int m=lim.words-s.count,d=lim.d-s.d;
        if (d>=20 || m>36) return true;
        int p=s.page;
        if (p==30) {
            if (s.headers!=80) return true;
        } else if (s.headers!=52 || s.marked || p>=25) return true;
        else if (p==20 && s.mode==4) p=25;
        bool late=s.ascii<lim.ascii && (p==20 ||
                any_of(r.begin(),r.end(),[](unsigned char c){return c<128;}));
        if (late && !byteASCII104(lim)) return true;
        return queueWords.allows(r,p,lim.cells-lim.minimum,
            {lim.cells-s.pairs,m,d,lim.k-s.k,lim.u-s.u,int(r.size()),s.mask},s.marked,true,late);
#else
        int m=lim.words-s.count,d=lim.d-s.d;
        if (d>=20 || m>25) return true;
        if (s.page==30) {
            if (s.headers!=80) return true;
        } else if (s.headers!=52 || s.marked || s.page>=25 ||
                   (s.page==20 && s.mode!=8)) return true;
        if (s.ascii<lim.ascii && (s.page==20 ||
                any_of(r.begin(),r.end(),[](unsigned char c){return c<128;}))) return true;
        return queueWords.allows(r,s.page,lim.cells-lim.minimum,
            {lim.cells-s.pairs,m,d,lim.k-s.k,lim.u-s.u,int(r.size()),s.mask},s.marked);
#endif
    }

#ifdef QR_WORDS104
    // WORDS104.md. Full 104-bit openings, including multibyte Byte runs.
    bool allows104(const string& r,const State& s) const {
        if (reverse || lim.full!=1 || lim.headers!=104 || !lim.t || lim.d>=20)
            return true;
        // At 40 only G H G S C can finish. The next G costs a Byte excess.
        if (s.headers==40 && s.page==29 && (s.mode==4 || s.t==lim.t)) return false;
        if (s.headers==92 && s.page==20 && s.mode==8 && s.marked) return false;
        if ((s.headers==80 || s.headers==104) && s.mode==4 && s.marked &&
                lim.cells-s.pairs>lim.u-s.u+1) return false;
        int m=lim.words-s.count,d=lim.d-s.d,p=s.page;
        if (d>8 || m>36) return true;
        int slack=lim.cells-lim.minimum;
        if (p==30) {
            if (s.headers!=80) return true;
        } else if (s.headers!=52 || s.marked) return true;
        else if (p==29 && s.mode==13) slack=0; // F H or T H, both endpoints Byte
        else if (p>=25 || (p==20 && s.mode==4)) {
            if (lim.t>s.t) return true;
            p=p==20 ? 25:30;
        }
        if (s.ascii<lim.ascii && (p==20 ||
                any_of(r.begin(),r.end(),[](unsigned char c){return c<128;}))) return true;
        return queueWords.allows(r,p,slack,
            {lim.cells-s.pairs,m,d,lim.k-s.k,lim.u-s.u,int(r.size()),s.mask},s.marked,true);
    }
#endif
