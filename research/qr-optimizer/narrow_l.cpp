// Small exact header patterns at the version 10-L boundary. See NARROW_L.md.
#include <algorithm>
#include <array>
#include <bitset>
#include <queue>
#ifdef QR_SPAN35
#include <sstream>
#ifdef QR_PRE30
#include <set>
#include <tuple>
#endif
#endif
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using namespace std;
using Mask = uint32_t;

struct Edge {
    string x, y;
    Mask mask;
    int page;
    bool byte, dot;
    int k = 0, d = 0;
};

#ifdef QR_POSITION
#include "position.inc"
#endif

struct Index {
    unordered_map<string,vector<Edge>> exact, longer;

    void add(const Edge& e) {
        exact[e.x].push_back(e);
        for (size_t i=1; i<e.x.size(); i++)
            longer[e.x.substr(0,i)].push_back(e);
    }

    template<class F> void next(const string& r, F f) const {
        for (size_t i=1; i<=min(size_t(3),r.size()); i++) {
            auto it=exact.find(r.substr(0,i));
            if (it!=exact.end()) for (auto& e:it->second) f(e);
        }
        auto it=longer.find(r);
        if (it!=longer.end()) for (auto& e:it->second) f(e);
    }
};

// One leading Byte segment followed by the shared Hanzi segment G.
// Cost is t+u on these two pieces. The rest is left unrestricted.
struct ByteStart {
    array<Index,31> by;
    vector<Edge> first;
    int64_t visited=0, marked=0;
    int peak=0;

    bool rev=false;
#if defined(QR_EXTRA)
    static constexpr int lookahead=4, minS=4, reverseCap=10;
#elif defined(QR_SHORT)
    static constexpr int lookahead=4, minS=4, reverseCap=9;
#else
    static constexpr int lookahead=7, minS=10, reverseCap=10;
#endif
    // The current queue must start a concatenation of future base words.
    // Look ahead no farther than the compulsory number of S cells.
    // Charge only excess Byte bytes. Incomplete final words count.
    struct Choice {
        uint8_t byte=255;
        bool g=false;
        uint8_t complete=255;
        bool native=false;
    };
    vector<Choice> word=vector<Choice>(1<<24);
    vector<Choice> pair=vector<Choice>(1<<16), one=vector<Choice>(256);
    void remember(const Edge& e) {
        if (e.page!=30 && e.page!=26) return;
        int z=0;
        for (size_t i=0;i<e.x.size();i++) {
            z=z*256+(unsigned char)e.x[i];
            auto& w=i==0?one[z]:i==1?pair[z]:word[z];
            if (i+1==e.x.size()) {
                if (e.page==30) w.native=true;
                else w.complete=min(int(w.complete),int(e.y.size())-1);
            }
            if (e.page==30) w.g=true;
            else w.byte=min(int(w.byte),int(e.y.size())-1);
        }
    }
    int price(const string& r,int depth=lookahead) const {
        int n=min({depth,int(r.size()),31});
        int b[32],g[32];
        b[n]=g[n]=0;
        for (int i=n-1;i>=0;i--) {
            int c=(unsigned char)r[i];
            b[i]=g[i]=99;
            if (c<128) {
                b[i]=b[i+1];
                g[i]=g[i+1];
            }
            int z=0;
            for(int j=i;j<min(n,i+3);j++) {
                z=z*256+(unsigned char)r[j];
                auto& w=j==i?one[z]:(j==i+1?pair[z]:word[z]);
                if (j+1==n ? w.g : w.native) g[i]=min(g[i],g[j+1]);
                b[i]=min(b[i],(j+1==n ? w.byte : w.complete)+b[j+1]);
            }
            for (int l=2;l<=4;l++) {
                int j=min(n,i+l);
                bool valid=true;
                for (int k=i;k<j;k++) {
                    bool first=rev ? k==i+l-1 : k==i;
                    if (!first && ((unsigned char)r[k]&0xc0)!=0x80) valid=false;
                }
                if (!valid) continue;
                int a=rev?(unsigned char)r[j-1]:c;
                if ((rev && j-i<l) || (l==2 && a>=0xc2 && a<=0xdf)
                         || (l==3 && a>=0xe0 && a<=0xef) || (l==4 && a>=0xf0 && a<=0xf4))
                    b[i]=min(b[i],l-1+b[j]);
            }
            b[i]=min(b[i],g[i]);
        }
        return b[0];
    }
    struct Entry {
        string q;
        Mask mask=0;
        int left=0, page=0, h=0;
        bool hit=false; int ascii=0;
    };
    vector<Entry> cache=vector<Entry>(1<<20);
    void check(const string& r, Mask mask, int left, int page, int h, bool hit, int ascii) {
        if (page==26 && price(r)>left) return;
        uint64_t key=hash<string>{}(r) ^ (uint64_t(mask) + (uint64_t(64*page+h)<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        if (v.page==page && v.mask==mask && v.h==h && v.hit==hit && v.left>=left && v.ascii>=ascii && v.q==r) return;
        v={r,mask,left,page,h,hit,ascii};
        if (ascii && (unsigned char)r.front()<128) check(r.substr(1)+r[0],mask,left,page,h,hit,ascii-1);

        ++visited;
        if (hit) {
            ++marked;
            peak=max(peak,h);
            if (h>=minS) throw runtime_error("G segment might be long enough");
        }
        if (h>=31) return;
        auto apply=[&](const Edge& e) {
            auto common=mask & e.mask;
            int bill=bool(common)+(e.page==30 ? 0 : int(e.y.size())-1);
            if (bill>left) return;
            string s=r+e.y;
            if (s.size()>e.x.size() && s.starts_with(e.x))
                check(s.substr(e.x.size()),common?common:e.mask,left-bill,
                      e.page,h+(e.page==30),hit||e.dot,ascii);
        };
        by[30].next(r,apply);
        if (page!=30 && left>0) by[page].next(r,apply);
        if (page==26) {
            // Include every possible omitted UTF-8 identity, relaxing validity.
            for (int n=2; n<=min(4,left+1); n++) {
                string word;
                for (int i=0; i<n; i++) word+=r[i%r.size()];
                int a=(unsigned char)(rev ? word.back():word.front());
                if ((n==2 && a>=0xc2 && a<=0xdf) || (n==3 && a>=0xe0 && a<=0xef)
                    || (n==4 && a>=0xf0 && a<=0xf4))
                    apply({word,word,1u<<26,26,true,false});
            }
        }
    }

    void add(const Edge& e) {
        if (e.page!=30 && !e.byte) return;
        if (e.page!=30 && e.page!=26 && e.page!=28 && e.page!=29) return;
        remember(e);
        by[e.page].add(e);
        if (e.y.size()>e.x.size() && e.page!=30) first.push_back(e);
    }

    void run() {
        for (auto& e:first) {
            int left=(rev?reverseCap:11)-(int(e.y.size())-1);
            if (e.y.starts_with(e.x))
                check(e.y.substr(e.x.size()),e.mask,left,e.page,0,false,2);
            if (e.y.size()==e.x.size()+2 && e.y.substr(1,1)==e.x)
                check(e.y.substr(2),e.mask,left,e.page,0,false,2);
        }
        cout<<"Byte prefix visits "<<visited<<" marked "<<marked<<" peak "<<peak<<endl;
    }
};

struct Cost {
    Mask mask=0;
    int u=0, d=0, k=0, t=0;

#ifdef QR_ORDER
    int firstNon=0, lastNon=0, omitted=-1;
#endif
    Cost append(const Edge& e) const {
        auto common=mask&e.mask;
        return {common?common:e.mask, u+bool(common), d+e.d, k+e.k, t+e.byte};
    }
};

struct Limits {
    int cells, t, u, d, k, omitted, tail;
};

static bool nativeRow(const string& word, bool reversed=false) {
    unsigned char v=reversed ? word.back() : word.front();
    return (v>=0xa1 && v<=0xa4) || (v>=0xb0 && v<=0xfa);
}

// A singleton suffix contracts the queue one substring at a time.
// Allow rotations between contractions. The chart computes all
// possible roots of each circular interval, including the final stop.
struct Ring {
    static constexpr int stop=256, size=384;
    using Row=bitset<size>;
    array<Row,size> one{};
    array<vector<pair<int,int>>,size> two;
    Row useful;
    int next=257;
    void build(const Index& index) {
        for (int i=0;i<size;i++) one[i].set(i);
        for (auto& [x,v]: index.exact) for (auto& e:v) {
            unsigned char y=e.y[0],a=x[0];
            if (x.size()==1) one[a].set(y);
            else {
                unsigned char b=x[1];
                if (x.size()==2) {
                    two[a].emplace_back(b,y);
                    if (b==y) one[a].set(stop);
                } else {
                    unsigned char c=x[2];
                    if (next>=size) throw runtime_error("Too many ternary productions");
                    two[a].emplace_back(b,next);
                    two[next++].emplace_back(c,y);
                    if (c==y) two[a].emplace_back(b,stop);
                }
            }
        }
        for (int k=0;k<next;k++) for (int i=0;i<next;i++)
            if (one[i][k]) one[i]|=one[k];
        useful.set(stop);
        for (;;) {
            auto old=useful;
            for (int i=0;i<next;i++) {
                if ((one[i]&useful).any()) useful.set(i);
                for (auto [j,z]:two[i]) if (useful[z]) useful.set(i).set(j);
            }
            if (useful==old) break;
        }
    }

    bool allows(const string& r) const {
        for (unsigned char c:r) if (!useful[c]) return false;
        int n=r.size();
        vector<Row> chart(n*(n+1));
        for (int i=0;i<n;i++) chart[n+i]=one[(unsigned char)r[i]];
        for (int len=2;len<=n;len++) for (int i=0;i<n;i++) {
            Row& dest=chart[len*n+i];
            for (int k=1;k<len;k++) {
                auto& left=chart[k*n+i];
                if (left.none()) continue;
                auto& right=chart[(len-k)*n+(i+k)%n];
                if (right.none()) continue;
                for (int j=left._Find_first();j<size;j=left._Find_next(j)) {
                    for (auto [b,z]:two[j]) if (right[b]) dest|=one[z];
                }
            }
        }
        for (int i=0;i<n;i++) if (chart[n*n+i][stop]) return true;
        return false;
    }
};

// Ordinary Hanzi and optional GB2312 Byte, then G, then one single-byte
// page. The order of Byte and Hanzi on page 29 is relaxed.
// Necessary distances for following one marked byte or two adjacent
// marked bytes of a singleton-page suffix. See PAIR_L.md.
struct PairBound {
    bool weighted=false;
    int dw=0,kw=0,unit=1;
    array<int,256> weight{};
    int phi(const string& word) const {
        int total=0;
        for(unsigned char x:word) total+=weight[x];
        return total;
    }
    static constexpr int inf=100000000;
    array<int,256> one;
    vector<int> pairDist;
    static int key(int i,int j,int wrap) {return i*512+j*2+wrap;}

    void build(const Index& rules,int dWeight,int kWeight,int step=1,const int* cert=nullptr,bool beforeMulti=false,
               const PairBound* ending=nullptr) {
        unit=step;
        weighted=bool(cert);
        if (cert) {
            // No low byte can arise from a high queue. Include even
            // the unreachable rules in the reduced-cost check.
            weight.fill(-10000);
            copy_n(cert,128,weight.begin()+128);
        }
        dw=dWeight;kw=kWeight;
        array<vector<pair<int,int>>,256> first,last;
        one.fill(inf);
        pairDist.assign(131072,inf);
        using Item=pair<int,int>;
        priority_queue<Item,vector<Item>,greater<Item>> pq;
        auto push=[&](int i,int j,int wrap,int cost) {
            int z=key(i,j,wrap);
            if (pairDist[z]>cost) {
                pairDist[z]=cost;
                pq.emplace(cost,z);
            }
        };
        auto price=[&](const Edge& e) {
            int p=e.d*dw+e.k*kw+unit+phi(e.y)-phi(e.x);
            if(p<0) throw runtime_error("Invalid queue weight");
            return p;
        };
#ifdef QR_SPAN35
        // The next declaration can occur at any point. Seed the
        // active page with the next page's complete terminal prices.
        if (ending) {
            one=ending->one;
            for (int i=0;i<131072;i++) if (ending->pairDist[i]<inf)
                push(i/512,(i/2)%256,i%2,ending->pairDist[i]);
        }
#endif
        if (beforeMulti) {
            // One final Byte group remains, on 20 or 29. Include the
            // full aligned inverse closures, charging one terminal word.
            auto seed=[&](const string& q,int d){
                int fee=dw*d+unit;
                for(unsigned char c:q) one[c]=min(one[c],fee);
                if(q.size()>1) {
                    for(size_t i=1;i<q.size();i++)
                        push((unsigned char)q[i-1],(unsigned char)q[i],0,fee);
                    push((unsigned char)q.back(),(unsigned char)q.front(),1,fee);
                }
            };
            seed("\xef\xbd",2);
            seed("\xbd\xef",2);
            seed("\xef\xbd\xbd\xef",4);
            seed("\xe4",2);
            seed("\xd1",3);
        }
        for(auto& [x,row]:rules.exact) for(auto& e:row) {
            int p=price(e);
            unsigned char y=e.y[0],a=x[0],b=x.back();
            first[y].emplace_back(a,p);
            last[y].emplace_back(b,p);
            if(!ending && !beforeMulti && x.size()>=2 && b==y) {
                one[a]=min(one[a],p);
                if(x.size()==3) {
                    unsigned char q=x[1];
                    one[q]=min(one[q],p);
                    push(a,q,0,p);
                    push(q,a,1,p);
                }
            }
        }
        for(bool changed=true;changed;) {
            changed=false;
            for(auto& [x,row]:rules.exact) for(auto& e:row) {
                int cost=price(e)+one[(unsigned char)e.y[0]];
                for(unsigned char c:x) if(cost<one[c]){
                    one[c]=cost;
                    changed=true;
                }
            }
        }
        for(auto& [x,row]:rules.exact) if(x.size()>=2) for(auto& e:row) {
            int z=price(e)+one[(unsigned char)e.y[0]];
            for(size_t i=1;i<x.size();i++) push((unsigned char)x[i-1],(unsigned char)x[i],0,z);
            push((unsigned char)x.back(),(unsigned char)x.front(),1,z);
        }
        while(!pq.empty()){
            auto [cost,z]=pq.top();
            pq.pop();
            if (pairDist[z]!=cost) continue;
            unsigned char i=z/512,j=(z/2)%256;
            if(z%2) for(auto [v,c]:last[i]) push(v,j,0,cost+c);
            else for(auto [v,c]:first[j]) push(i,v,1,cost+c);
        }
    }
    bool allows(const string& q,int d,int k,int left) const {
        int cap=d*dw+k*kw+unit*left;
        if (weighted) cap-=phi(q);
        if (cap<0) return false;
        if(q.size()==1) return one[(unsigned char)q[0]]<=cap;
        auto a=(unsigned char)q.front(),b=(unsigned char)q.back();
        if (pairDist[key(b,a,1)]>cap) return false;
        for(size_t i=1;i<q.size();i++)
            if(pairDist[key((unsigned char)q[i-1],(unsigned char)q[i],0)]>cap) return false;
        return true;
    }
};

struct GBStart {
    array<array<PairBound,3>,25> bounds;
    array<Ring,25> rings;
#ifdef QR_PRICE
    static constexpr int certs[][131]={
#include "queue_weights.inc"
    };
    array<PairBound,size(certs)> repriced;
    void prices() {
        for (size_t i=0;i<repriced.size();i++) {
            const int* v=certs[i];
            repriced[i].build(last[22],v[0],v[1],v[2],v+3);
        }
    }
#endif
    Index front;
    array<Index,25> last;
    vector<Edge> first;
    int64_t prefixes=0, marked=0, tails=0;
    Limits lim;

    bool fits(Cost c) const {
        return c.u<=lim.u && c.k<=lim.k && c.d<=lim.d && c.t<=lim.t;
    }

    struct Entry {
        string q;
        Mask mask=0;
        int page=0, left=0, d=0, k=0, u=0;
    };
    vector<Entry> cache=vector<Entry>(1<<20);

    bool suffix(const string& r, Cost c, int count, int page) {
        if(count>=lim.tail || c.d>=lim.d || int(r.size())>2*(lim.tail-count))return false;
        // Every real terminal on this page spends d>0.
#ifdef QR_PRICE
        if(page==22) for(auto& w:repriced)
            if(!w.allows(r,lim.d-c.d,lim.k-c.k,lim.tail-count)) return false;
#endif
        ++tails;
        int left=lim.tail-count;
        uint64_t key=hash<string>{}(r) ^ (uint64_t(c.mask) + (uint64_t(64*page+left)<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        int d=lim.d-c.d,k=lim.k-c.k,u=lim.u-c.u;
        if(v.page==page && v.left==left && v.mask==c.mask && v.d>=d && v.k>=k && v.u>=u && v.q==r)return false;
        v={r,c.mask,page,left,d,k,u};
        for (auto& w:bounds[page]) if (!w.allows(r,d,k,left)) return false;

        bool found=false;
        last[page].next(r,[&](const Edge& e) {
            if (found) return;
            Cost w=c.append(e);
            string z=r+e.y;
            if (!fits(w) || !z.starts_with(e.x)) return;
            if (z.size()==e.x.size()) {
                // One plus the maximum number of exterior joins.
#if defined(QR_EIGHT)
                found=count+1>=lim.tail-8;
#elif defined(QR_SEVEN)
                found=count+1>=lim.tail-7;
#elif defined(QR_SIX)
                found=count+1>=lim.tail-6;
#elif defined(QR_MIDDLE)
                found=count+1>=lim.tail-5;
#elif defined(QR_EXTEND)
                found=count+1>=lim.tail-4;
#else
                found=count+1>=lim.tail-3;
#endif
                return;
            }
            found=suffix(z.substr(e.x.size()),w,count+1,page);
        });
        return found;
    }

#ifdef QR_GBMARK
    // Code 1 or 2 is the position of B7 plus one, zero means absent.
    array<unsigned char,65536> b7{};
    void offer(const Edge& e) {
        int k=e.y.find(char(0xb7));
        if (k<0) return;
        int i=256*(unsigned char)e.x[0];
        auto mark=[&](int j) {
            auto& v=b7[i+j];
            if(!v || k+1<v) v=k+1;
        };
        mark(0);
        if(e.x.size()==1) for(int j=128;j<256;j++) mark(j);
        else mark((unsigned char)e.x[1]);
    }
    bool needsDot(const string& r,int cells,int spare) const {
        if (!cells) return false;
        // Every extra byte over 2/cell costs two d except that
        // C2 B7 can spend a single d to move B7 one place.
        int maxPos=2*(cells-1)+min(cells,(spare+1)/2);
        if (r.find(char(0xb7))<=size_t(maxPos)) return true;
        int last=maxPos-int(r.size());
        if(last<0) return false;
        // A B7 produced after i previous words is at offset 2i+k
        // in the appended data. Its base rule starts no later than
        // 2i+min(i,spare/2). Ignore the remaining bytes of x.
        int steps=last/2, bound=2*steps+min(steps,spare/2);
        if (bound>=int(r.size())) return true;
        for (int a=0; a<=bound; a++) {
            int first=max((a+2)/3,(a-spare/2+1)/2);
            int v=b7[256*(unsigned char)r[a]+(unsigned char)r[a+1]];
            if(v && 2*first+v-1<=last) return true;
        }
        return false;
    }
#endif
    bool prefix(const string& r, Cost c, int n, int page, bool hit) {
#ifdef QR_GBMARK
        if (lim.tail<87) {
            int spare=lim.d-c.d-3;
            if (spare<0) return false;
            if (!hit) {
                if (!spare && lim.u-c.u<2 && lim.tail<(lim.u==c.u?38:37)) return false;
                if (!needsDot(r,lim.cells-n,spare)) return false;
            }
        }
#endif
#ifdef QR_ORDER
        // The Byte block precedes or follows ordinary Hanzi. Its pair
        // touching Hanzi must be non-strict or moving it saves three bits.
        if (page==29 && lim.t) {
            if (c.firstNon && n-c.firstNon>=lim.t &&
                    (c.lastNon>lim.t || c.lastNon+lim.omitted<lim.t)) return false;
            if (!c.firstNon && n>=lim.t && n+lim.t>=lim.cells) return false;
        }
        if (c.omitted>=0 && n+c.omitted>lim.cells) return false;
        bool eligible=hit && (c.omitted<0 || n+c.omitted==lim.cells);
#else
        bool eligible=hit;
#endif
        ++prefixes;
        if (eligible && n>=lim.cells-lim.omitted) {
            ++marked;
            Cost w=c;
            // Copy the omitted page-29 prefix for one opening.
            w.u+=max(0,lim.cells-n-1-lim.k/8);
            if (fits(w) && w.d<lim.d) for (int a=3;a<=24;a++) {
                if (bounds[a][0].allows(r,lim.d-w.d,lim.k-w.k,lim.tail) &&
                    rings[a].allows(r) && suffix(r,w,0,a)) return true;
            }
        }
        // A forward terminal still has to spend at least one unit of d.
        if (n>=lim.cells || c.d==lim.d) return false;
        bool found=false;
        front.next(r,[&](const Edge& e) {
            if (found || (page==30 && e.page!=30)) return;
            Cost w=c.append(e);
            string z=r+e.y;
            if (!fits(w) || z.size()<=e.x.size() || !z.starts_with(e.x)) return;
#ifdef QR_ORDER
            w.firstNon=c.firstNon ? c.firstNon : (e.byte ? n+1 : 0);
            w.lastNon=e.byte ? n+1 : c.lastNon;
            w.omitted=c.omitted;
            if (page==29 && e.page==30 && lim.t) {
                bool leading=c.lastNon && n>c.lastNon && c.lastNon<=lim.t &&
                             lim.t-c.lastNon<=lim.omitted;
                bool trailing=n>lim.t && c.firstNon==n-lim.t+1;
                if (!leading && !trailing) return;
                if (!trailing) w.omitted=lim.t-c.lastNon;
            }
#endif
            found=prefix(z.substr(e.x.size()),w,n+1,e.page,hit||e.dot);
        });
        return found;
    }

    void add(Edge e) {
        if (e.page!=29 && e.page!=30 && !(e.page>=3 && e.page<=18)
                && !(e.page>=21 && e.page<=24)) return;
        bool h=e.x.size()==2 && (e.mask&(1u<<29)) && nativeRow(e.x);
        e.k=e.x.size()==2 && (e.mask&(1u<<20));
        e.d=int(e.x.size())-1-h-e.k;
        if (e.page<29) {
            if (e.y.size()!=1 || (e.x.size()>1 && e.x.ends_with(e.y) && e.d<1))
                throw runtime_error("Unexpected single-byte terminal");
            e.byte=false;
            last[e.page].add(e);
            return;
        }
        if (e.y.size()!=2) throw runtime_error("Unexpected pair length");
        // For a strict GB word its native twin costs no t. Keep that twin.
        if (e.page==29 && e.byte && nativeRow(e.y)) return;
        if (e.page==29 && e.y.starts_with(e.x) && e.y.size()>e.x.size())
            first.push_back(e);
#ifdef QR_GBMARK
        offer(e);
#endif
        front.add(e);
    }

    void run(Limits v) {
        lim=v;
#ifdef QR_GSC
        // The only H S C lead through 664 bits needs 21 prefix
        // cells, 37 C words and eleven d on C. See GSC_PRICE.md.
        if (!v.t && 13*v.cells+8*v.tail<=584 &&
                (v.cells<21 || v.tail<37 || v.d<11)) {
            cout<<"Cells "<<v.cells<<" prefixes 0 marked 0 suffix visits 0"<<endl;
            return;
        }
#endif
        for (auto& e:first) {
            auto c=Cost{}.append(e);
#ifdef QR_ORDER
            if (e.byte) c.firstNon=c.lastNon=1;
#endif
            if (fits(c) && prefix(e.y.substr(e.x.size()),c,1,29,false))
                throw runtime_error("Possible GB2312 case");
        }
        cout<<"Cells "<<v.cells<<" prefixes "<<prefixes<<" marked "<<marked
            <<" suffix visits "<<tails<<endl;
        prefixes=marked=tails=0;
    }
};

static string unhex(const string& h) {
    string t;
    for (size_t i=0; i<h.size(); i+=2) t+=char(stoi(h.substr(i,2),nullptr,16));
    return t;
}

#ifdef QR_SPAN37
namespace span37 {
#include "entry_span.inc"
// A single Byte group can still run before S. Invert its zero-d
// transitions using the number of words from both Byte groups.
using Table=unordered_map<string,int>;
Table preceding(const Index& rules) {
    array<vector<string>,256> incoming;
    for (auto& [x, group]:rules.exact)
        for (auto& e:group) if (!e.d)
            incoming[(unsigned char)e.y[0]].push_back(x);
    array<vector<string>,38> layers;
    for (auto& [q, count]:before) layers[count].push_back(q);
    Table costs;
    for (int i=1;i<=37;i++) for (auto& q:layers[i]) {
        if (!costs.emplace(q,i).second || i==37) continue;
        for (auto& x:incoming[(unsigned char)q.back()])
            layers[i+1].push_back(x+q.substr(0,q.size()-1));
    }
    return costs;
}
bool allows(const Table& costs,const string& q,int room) {
    auto it=costs.find(q);
    return it!=costs.end() && it->second<=room;
}
}
#endif

#ifdef QR_SPAN35
namespace span35 {
struct Prices {
    unordered_map<string,int> table[2][2];
    string letters;
    Prices() {
        istringstream input(
#include "span35.inc"
        );
        string key;
        input>>key;
        letters=unhex(key);
        int d,marked,m;
        while (input>>d>>marked>>key>>m)
            table[d-4][marked].emplace(unhex(key),m);
        if (!input.eof() || table[0][0].size()!=24984 || table[0][1].size()!=24232 ||
                table[1][0].size()!=1819 || table[1][1].size()!=1508)
            throw runtime_error("Invalid span35 data");
    }
};
const Prices& data35() {
    static const Prices prices;
    return prices;
}
bool allows(const string& q,int d,int m,bool marked) {
    if (m>35 || d<4 || d>5) return true;
    auto& prices=data35();
    if (d==5) {
        if (q.find_first_not_of(prices.letters)!=string::npos) return true;
    } else {
        for (unsigned char c:q) if (c<128) return true;
    }
    auto& t=prices.table[d-4][marked];
    auto it=t.find(q);
    return it!=t.end() && it->second<=m;
}
#ifdef QR_PRE30
using Table=unordered_map<string,int>;
Table earlier(const Index& rules) {
    // Four remaining d and no joins. A preceding Byte phase may
    // spend one d only when the S and final C tail spend three.
    array<vector<const Edge*>,256> incoming;
    for (auto& [x,group]:rules.exact)
        if (all_of(x.begin(),x.end(),[](unsigned char c){return c>=128;}))
            for (auto& e:group) if (e.d<=1)
                incoming[(unsigned char)e.y[0]].push_back(&e);
    using State=tuple<string,Mask,int>;
    array<vector<State>,31> layer;
    for (auto& [q,m]:span37::before)
        if (m<=30 && all_of(q.begin(),q.end(),[](unsigned char c){return c>=128;}))
            layer[m].emplace_back(q,0,3);
    for (auto& [q,m]:data35().table[0][0]) if (m<=30)
        layer[m].emplace_back(q,0,4);
    set<State> seen;
    Table result;
    for (int m=1;m<=30;m++) {
        for (auto& s:layer[m]) {
            auto& [q,mask,d]=s;
            result.emplace(q,m);
            if (m==30 || !seen.insert(s).second) continue;
            for (auto* e:incoming[(unsigned char)q.back()]) {
                if (d+e->d<=4 && !(mask&e->mask))
                    layer[m+1].emplace_back(e->x+q.substr(0,q.size()-1),e->mask,d+e->d);
            }
        }
        layer[m].clear();
    }
    return result;
}
#endif
}
#endif

// Header totals that leave little freedom in multibyte Byte words.
// The label is the pair (assignment, mode), with implicit Latin-1
// available only at the reverse end.
struct Pattern {
    int headers, cells, minimum, words, t, u, d, k, ascii;
#ifdef QR_WIDTH
    int full;
#endif
};
struct Tight {
#ifdef QR_POSITION
    PositionBound position;
    bool fitsPosition(const string& r,int budget) {
        if (position.P[2].empty()) {
            vector<Edge> moves;
            for (auto& [x,row]:fixed[22]) for (auto& t:row) moves.push_back(t.e);
            position.build(moves);
        }
        return position.bound(r)<=budget;
    }
#endif
    struct Step {Edge e; int mode;};
    unordered_map<string,vector<Step>> exact, longer;
    array<unordered_map<string,vector<Step>>,31> fixed, partial;
    vector<Step> start;
    bool reverse;
    int64_t visits=0;
    Pattern lim;
    struct Candidate {};
    bool precise=false;
    int initialPage=-1;
#ifdef QR_ROUND
    const ByteStart* prefix=nullptr;
#endif
    const GBStart* finalPage=nullptr;
#ifdef QR_REVPAIR
    vector<PairBound> multiBounds;
    void buildMultiPrices(const GBStart& gb) {
        multiBounds.resize(25);
        for(int p=3;p<=24;p++) if (p!=19 && p!=20)
            multiBounds[p].build(gb.last[p],128,0,1,nullptr,true);
    }
    vector<PairBound> reverseBounds;
    void buildReversePrices() {
        reverseBounds.resize(50);
        for (int p=3;p<=24;p++) {
            if(p==19 || p==20) continue;
            Index rules;
            for (auto& [word,row]:fixed[p]) for (auto& t:row) {
                Edge e=t.e;
                if (e.y.size()!=1 || e.x.size()>3) throw runtime_error("Unexpected reverse terminal");
                rules.add(e);
                if (e.x.size()==3 && e.x[1]==e.y[0]) {
                    e.x.resize(2);
                    rules.add(e);
                }
            }
            reverseBounds[p].build(rules,128,0);
            // With one more data opening, only unmarked Latin-1 can
            // follow a declared singleton. Allow its terminal anywhere.
            rules.add({"\x83\xc3","\xc3",1u<<26,0,true,false,0,1});
            reverseBounds[25+p].build(rules,128,0);
        }
    }
#endif


    // Minimum t to consume a known prefix before the exceptional dot.
    // Keep up to five spare d before or on the dot.
    struct Word {
        int t=127; bool s=false,dot=false;
    };
    using Choices=array<Word,2>;
    vector<Choices> one=vector<Choices>(256),two=vector<Choices>(65536),last=vector<Choices>(256);
    void indexWord(const Edge& e) {
        if (e.d>1 || (e.page!=26 && e.page!=30)) return;
        unsigned char c=e.x.front();
        auto update=[&](Choices& choices) {
            auto& w=choices[e.d];
            if (e.page==26) w.t=min(w.t,(int)e.y.size()-1);
            else if (e.dot) w.dot=true;
            else w.s=true;
        };
        if (e.x.size()==1) update(one[c]);
        else if (e.x.size()==2) update(two[(c<<8)+(unsigned char)e.x.back()]);
        else throw runtime_error("Long low-d word");
        update(last[c]);
    }
    bool toDot(const string& q,int remaining,int spare) const {
        int n=min((int)q.size(),31);
        int native[6][32],bytes[6][32];
        for (int d=0;d<=spare;d++) bytes[d][n]=native[d][n]=0;
        for (int d=0;d<=spare;d++)
        for (int i=n-1;i>=0;i--) {
            unsigned char c=q[i];
            int h=(c<128 ? native[d][i+1]:127);
            int b=(c<128 ? bytes[d][i+1]:127);
            auto step=[&](const Choices& choices,int j) {
                for (int delta=0;delta<=min(d,1);delta++) {
                    auto& w=choices[delta];
                    if (w.dot) h=0;
                    if (w.s) h=min(h,1+native[d-delta][j]);
                    b=min(b,w.t+bytes[d-delta][j]);
                }
            };
            if (i+1==n) step(last[c],n);
            else {
                step(one[c],i+1);
                step(two[(c<<8)+(unsigned char)q[i+1]],i+2);
            }
#ifdef QR_ONE
            // All longer base words are UTF-8. A three-byte base word
            // can also match an ordinary S cell. Relax that last test.
            for (int len=3;len<=min(4,d+1);len++) {
                int j=min(n,i+len);
                bool ok=true;
                for (int k=i;k<j;k++) {
                    unsigned char b=q[k];
                    if (k==(reverse ? i+len-1:i)) {
                        if (len==3 ? b<0xe0 || b>0xef : b<0xf0 || b>0xf4) ok=false;
                    } else if ((b&0xc0)!=0x80) ok=false;
                }
                if (!ok) continue;
                if (len==3) h=min(h,1+native[d-2][j]);
                b=min(b,len-1+bytes[d-len+1][j]);
            }
#endif
            native[d][i]=h;
            bytes[d][i]=h<lim.cells ? 0:b;
        }
        return bytes[spare][0]<=remaining;
    }
    explicit Tight(bool rev):reverse(rev) {
        // Include all possible omitted UTF-8 identities with d<=1.
        for (int a=0xc2;a<=0xdf;a++) for (int b=0x80;b<=0xbf;b++) {
            int i=rev?b:a, j=rev?a:b;
            two[i*256+j][1].t=1;
            last[i][1].t=1;
        }
    }
#ifdef QR_FIND35
    array<bitset<65536>,2> dotSources;
    static bool source(const string& x) {
        return x.find(char(0xb7))!=string::npos || x.find("\x81\x74")!=string::npos ||
               x.find("\x82\x56")!=string::npos;
    }
    static int pairCode(const string& x,int i) {
        return 256*(unsigned char)x[i]+(unsigned char)x[i+1];
    }
#endif
    void add(Edge e, int mode) {
        bool h=e.x.size()==2 && (e.mask&(1u<<29)) && nativeRow(e.x,reverse);
        e.k=e.x.size()==2 && (e.mask&(1u<<20));
        e.d=int(e.x.size())-1-h-e.k;
#ifdef QR_FIND35
        if (!reverse && (e.page==20 || e.page==28) && !e.d && e.y.size()==2 && source(e.y)) {
            if (e.x.size()!=2) throw runtime_error("Unexpected mixed dot source");
            dotSources[e.page==28].set(pairCode(e.x,0));
        }
#endif
#ifdef QR_NATIVE_ROOM
        if (!reverse && e.page<25 && e.page!=20 && mode==4 && !e.d && e.x.size()==2)
            eligibleD[pairIndex(e.x,0)]|=1u<<e.page;
#endif
#ifdef QR_QUEUE_WORDS
        if (!reverse && e.page) queueWords.add(e,mode);
#endif
        indexWord(e);
        if (e.page && e.y.size()>e.x.size()) start.push_back({e,mode});
        fixed[e.page][e.x].push_back({e,mode});
        exact[e.x].push_back({e,mode});
        // At a proper prefix r of x, the remaining x and y must agree
        // until one ends. Otherwise neither x nor r+y can prefix the other.
        for (size_t i=1;i<e.x.size();i++) {
            size_t n=min(e.x.size()-i,e.y.size());
            if (e.x.compare(i,n,e.y,0,n)!=0) continue;
            partial[e.page][e.x.substr(0,i)].push_back({e,mode});
            longer[e.x.substr(0,i)].push_back({e,mode});
        }
    }
    struct State {
        Mask mask=0;
        int page=0, mode=0, headers=0, pairs=0, count=0, d=0, u=0, t=0, k=0;
        bool marked=false;
        int ascii=0;
    };
    struct Entry { string r; State s; };
    vector<Entry> cache;
    // Q451.md. Only two lost 12-bit openings, no neutral separator.
    bool lost24Q() const {
#if QR_REVERSE82 == 451 && QR_NARROW == 1057
        return !reverse && !lim.full && !lim.ascii && lim.headers==104 &&
               lim.cells==15 && lim.minimum==1 && lim.words==15 && lim.t==1 &&
               lim.u==1 && lim.d==4 && lim.k==3;
#else
        return false;
#endif
    }
    // M551.md. Match profiles by all original count bounds.
    bool special551(int which) const {
#if QR_FORWARD_M == 551
        if (reverse || lim.full || lim.ascii) return false;
        if (which==82)
            return lim.headers==116 && lim.cells==15 && lim.minimum==11 &&
                   lim.words==28 && lim.t==2 && lim.u==2 && lim.d==5 && lim.k==4;
        if (lim.headers!=128) return false;
        if (which==7)
            return lim.cells==15 && lim.minimum==1 && lim.words==27 &&
                   !lim.t && !lim.u && lim.d==2 && lim.k==2;
        return lim.cells==11 && lim.minimum==8 && lim.words==32 &&
               lim.t==3 && lim.u==1 && lim.d==1 && lim.k==3;
#else
        (void)which;
        return false;
#endif
    }
    // FULL128.md. No missing openings. All Byte excess lies in the stated bounds.
    bool full128() const {
#if QR_FORWARD_M == 550 && defined(QR_REMAINDER)
        return !lim.full && lim.headers==128 && lim.cells==14 && !lim.ascii &&
               lim.words+lim.t==30 && lim.t+lim.u==2;
#else
        return false;
#endif
    }
#ifdef QR_HGHSC
    // Conditional on the full-price residue in the current single-price driver.
    bool hghsc() const {
        return !reverse && lim.headers==108 && lim.minimum>1 && lim.ascii<=1 && !lim.full &&
               lim.t && lim.d<20 && lim.words<87 &&
               108+13*lim.cells+8*(lim.words+lim.t+lim.ascii)==QR_REVERSE82 &&
               lim.words>2*lim.t+2*(lim.d/2)+lim.u+1;
    }
#endif
    bool seen(const string& r, State s) {
        uint64_t key=hash<string>{}(r) ^ (uint64_t(s.mask) +
            (uint64_t(s.headers+128*(s.page+32*(s.pairs+32*s.mode)))<<32))*11400714819323198485ull;
        auto& v=cache[(key^(key>>32))&(cache.size()-1)];
        auto& a=v.s;
#ifdef QR_HGHSC
        if (hghsc() && s.t!=a.t) {
            v={r,s};
            return false;
        }
#endif
#ifdef QR_MIDDLE
        // Kanji words may lower the middle price. Smaller k does not
        // dominate larger k once the terminal checks this price.
        if ((precise || (!reverse && full128() && lim.t<=1)) && s.k!=a.k) {
            v={r,s};
            return false;
        }
#endif
#ifdef QR_REMAINDER
        if (!reverse && (lim.full==1 || full128() || special551(11)) && bool(s.t)!=bool(a.t)) {
            v={r,s};
            return false;
        }
#endif
        if (precise && (s.t!=a.t || s.count!=a.count)) {
            v={r,s};
            return false;
        }
        if (a.page==s.page && a.mode==s.mode && a.mask==s.mask && a.headers==s.headers
                && a.pairs==s.pairs && a.marked==s.marked && a.d<=s.d && a.u<=s.u
                && a.ascii<=s.ascii && a.k<=s.k && a.t<=s.t && a.count<=s.count && v.r==r) return true;
        v={r,s};
        return false;
    }
#ifdef QR_REVPAIR
    bool needsKanji() const {
        return !reverse && lim.headers==100 && lim.full==1 && lim.t+lim.u<=11 &&
               lim.ascii<=2 && lim.words>lim.t && lim.words<87 &&
               lim.d<=2 && 4<=lim.cells && lim.cells<=31;
    }
#endif
#ifdef QR_SPAN35
#ifdef QR_PRE30
    array<span35::Table,25> pre30;
#ifdef QR_ZERO35
    array<span35::Table,30> zero35;
    // The suffix from just after the dot still needs four d,
    // even when a changed base spelling was used for the dot.
    void buildZero(int p) {
        unordered_map<string,vector<const Edge*>> suffix,overlap;
        size_t length=0;
        for(auto& [x,group]:fixed[p]) {
            if (!all_of(x.begin(),x.end(),[](unsigned char c){return c>=128;})) continue;
            for(auto& t:group) if (t.mode==4 && !t.e.d) {
                auto& y=t.e.y;
                length=max(length,y.size());
                suffix[y].push_back(&t.e);
                if (x.size()==2 && y.size()>=2 && x.back()==y[0])
                    overlap[y.substr(1)].push_back(&t.e);
            }
        }
        using Key=pair<string,Mask>;
        array<vector<Key>,36> layer;
        for (auto& [q,m]:span35::data35().table[0][0])
            layer[m].emplace_back(q,0);
        set<Key> seen;
        for(int m=1;m<=35;m++) {
            for(auto& key:layer[m]) {
                auto& [q,mask]=key;
                zero35[p].emplace(q,m);
                if (m==35 || !seen.insert(key).second) continue;
                for(size_t i=1;i<=min(length,q.size());i++) {
                    auto it=suffix.find(q.substr(q.size()-i));
                    if (it!=suffix.end()) for(auto* e:it->second)
                        if (!(e->mask&mask)) layer[m+1].emplace_back(e->x+q.substr(0,q.size()-i),e->mask);
                }
                auto it=overlap.find(q);
                if (it!=overlap.end()) for(auto* e:it->second)
                    if (!(e->mask&mask)) layer[m+1].emplace_back(e->x.substr(0,1),e->mask);
            }
            layer[m].clear();
        }
    }
#endif
#endif
#ifdef QR_TWOEND
    vector<PairBound> singleEnd,twoEnd;
    void buildEnds() {
        PairBound terminal;
        terminal.one.fill(PairBound::inf);
        terminal.pairDist.assign(131072,PairBound::inf);
        // The terminal catalogue includes every multibyte lead
        // at four d, relaxing the remaining word cost to zero.
        auto allow=[&](const string& q,int d=2) {
            int price=128*d;
            for(unsigned char a:q) terminal.one[a]=min(terminal.one[a],price);
            auto pair=[&](unsigned char i,unsigned char j,int wrap) {
                int key=PairBound::key(i,j,wrap);
                terminal.pairDist[key]=min(terminal.pairDist[key],price);
            };
            for(size_t i=1;i<q.size();i++) pair(q[i-1],q[i],0);
            if(q.size()>1) pair(q.back(),q.front(),1);
        };
        if(reverse) {
            allow("\x82"); allow("\xaf"); allow("\xbd");
            allow("\xaf\xbd\xef",4); allow("\xbd\xbd\xef",4);
        } else {
            allow("\xe4"); allow("\xef"); allow("\xf1");
            allow("\xef\xbd"); allow("\xbd\xef");
            allow("\xd1",3); allow("\xe5\x88",4); allow("\xef\xbd\xbd\xef",4);
        }
        // Allow the final page to be chosen separately for each pair.
        singleEnd.resize(25);
        twoEnd.resize(25);
        Index rule[25];
        for(int p=3;p<=24;p++) if(p!=14 && p!=19 && p!=20) {
            Index crossed;
            for(auto& [x,row]:fixed[p]) for(auto& t:row) {
                auto e=t.e;
                rule[p].add(e);
                crossed.add(e);
                if (x.size()==3 && x[1]==e.y[0]) {
                    e.x.resize(2);
                    crossed.add(e);
                }
            }
            auto& v=singleEnd[p];
            v.build(crossed,128,0);
            for(int i=0;i<256;i++) terminal.one[i]=min(terminal.one[i],v.one[i]);
            for(int i=0;i<131072;i++) terminal.pairDist[i]=min(terminal.pairDist[i],v.pairDist[i]);
        }
        for(int p=3;p<=24;p++) if(p!=14 && p!=19 && p!=20)
            twoEnd[p].build(rule[p],128,0,1,nullptr,false,&terminal);
    }
#endif
    vector<PairBound> mixed;
    void buildMixed() {
        Index rules[25];
        for (int p=3;p<=24;p++) for (auto& [x,row]:fixed[p]) for (auto& t:row) {
            auto e=t.e;
            if (!e.byte || e.y.size()!=1 ||
                    !all_of(x.begin(),x.end(),[](unsigned char c){return c>=128;})) continue;
            rules[p].add(e);
            // Also cover a strict terminal crossing at unchanged d.
            if (e.x.size()==3 && e.x[1]==e.y[0]) {
                e.x.resize(2);
                rules[p].add(e);
            }
        }
        for (int p=3;p<=24;p++) if (!rules[p].exact.empty() && p!=22) {
            PairBound terminal;
            terminal.build(rules[p],128,0);
            mixed.emplace_back();
            mixed.back().build(rules[22],128,0,1,nullptr,false,&terminal);
        }
    }
#endif
#if defined(QR_END_H) && defined(QR_SPAN35)
    // From a singleton page a remaining 28 bits can only open Hanzi
    // on 29. The complete terminal leads are E4 at d=2 and D1 at d=3.
    array<PairBound,25> toH;
    bool reachesH(const string& q, State s){
        int d=lim.d-s.d;
        if(d<2 || lim.minimum-s.pairs>lim.u-s.u+(d==2?2:4))return false;
        auto& p=toH[s.page];
        if(p.pairDist.empty()){
            PairBound terminal;
            terminal.one.fill(PairBound::inf);
            terminal.one[0xe4]=256;
            terminal.one[0xd1]=384;
            terminal.pairDist.assign(131072,PairBound::inf);
            p.build(finalPage->last[s.page],128,0,1,nullptr,false,&terminal);
        }
        return p.allows(q,d,0,lim.words-s.count);
    }
#endif
#ifdef QR_LATE4
    // Reverse multibyte endings. All queues are in scan order.
    // Through four d, the terminal catalogue and the optional
    // unmarked Latin-1 continuation have only the following leads.
    static bool lateLead(const string& r,int p,int left,int d) {
        if ((p==0 || left==12) && d>=1 && r=="\x83") return true;
        if (p==29 && d>=2 && r=="\x82") return true;
        if (p!=20 || d<2) return false;
        if (r=="\xaf" || r=="\xbd") return true;
        if (left==12 && (r=="\x48" || r=="\x81" || r=="\xa8" || r=="\xf6")) return true;
        if (d<4) return false;
        if (r=="\xaf\xbd\xef" || r=="\xbd\xbd\xef") return true;
        return left==12 && (r=="\xa8\xbd\xef" || r=="\xab\x89");
    }
#ifdef QR_K_TOUCH
    // With no ASCII before the exit, K must consume the prefix
    // through the A4 exactly. See K_TOUCH.md.
    bool touchesInK(const string& r,State s,int stop,int d,int cells) const {
        if (!stop || !cells) return false;
        if (stop>32) return true;
        array<array<int,5>,33> need;
        for(int i=0;i<=stop;i++) need[i].fill(1000);
        need[0][0]=0;
        for(int i=0;i<stop-1;i++) for(int n=1;n<=3 && i+n<stop;n++) {
            auto it=fixed[20].find(r.substr(i,n));
            if (it==fixed[20].end()) continue;
            for(auto& t:it->second) if (t.mode==8) {
                for(int j=t.e.d;j<=d;j++)
                    need[i+n][j]=min(need[i+n][j],1+need[i][j-t.e.d]);
            }
        }
        auto it=fixed[20].find(r.substr(stop-1,2));
        if (it==fixed[20].end()) return false;
        int joins=lim.u-s.u,words=lim.words-s.count;
        static constexpr int minimum[]={41,31,28,24,23};
        for(auto& t:it->second) if(t.mode==8) for(int j=0;j+t.e.d<=d;j++) {
            int used=need[stop-1][j]+1;
            if (used<cells) return true;
            if (used>cells) continue;
            if (words<minimum[min(4,joins)]) continue;
            if (d-j<=3 && !joins) continue;
            if (words<=37 && (d-j<3 || (d-j==3 && r[stop-1]!=char(0xc9)))) continue;
            return true;
        }
        return false;
    }
#endif
    bool lateArrival(const string& r,State s) const {
        int d=lim.d-s.d,left=lim.headers-s.headers;
        if (d>4 || (s.page!=0 && s.page!=20 && s.page!=26 && s.page!=28 && s.page!=29))
            return true;
        if (left==0 || left==12) return lateLead(r,s.page,left,d);
        if (left!=24 || s.page==0) return true;
        // If D cannot consume the first byte of A4 A1, neither a
        // final singleton nor another multibyte assignment can end.
        int m=s.mode==4 ? lim.t-s.t : lim.cells-s.pairs;
        int bytes=s.page==20 && s.mode==4 ? 3*m+2*d+lim.u-s.u+1 : 2*m+d;
        auto i=r.rfind("\xa4\xa1");
        if (i==string::npos) return true;
        if (int(i)>=bytes+lim.ascii-s.ascii) return false;
#ifdef QR_K_TOUCH
        if (s.page==20 && s.mode==8 && s.ascii==lim.ascii)
            return touchesInK(r,s,int(i),d,m);
#endif
        return true;
    }
#endif
#ifdef QR_DOT_SOURCE
#include "dot_source.inc"
#endif
#ifdef QR_ASCII104
#include "ascii104.inc"
#endif
#ifdef QR_HKS32
    // H (or a one-cell S), K, the marked S, then one assignment.
    // HKS32.md uses only upper limits on the retained counts.
    bool excludesHKS32(const State& s) const {
        bool noRotation=!lim.ascii;
#ifdef QR_ASCII104
        // The ASCII can only belong to C. HKS32 already allows low
        // rotations in C with the full 32-character allowance.
        noRotation=noRotation || (byteASCII104(lim) && lim.words+lim.ascii<=32);
#endif
        return !reverse && lim.headers==104 && !lim.t && noRotation &&
#ifdef QR_HKS24
               lim.cells<=24 && lim.words<=32 && lim.d<=8 &&
#else
               lim.cells<=23 && lim.words<=32 && lim.d<=7 &&
#endif
               s.headers==52 && s.page==20 && s.mode==8 && !s.marked;
    }
#endif
#ifdef QR_FORWARD_M
    // The refined pass tracks the first assignment separately.
    // At a final C the remaining native count can no longer grow.
    bool forwardM(int page,int j,int n,int joins) const {
        static_assert(QR_NARROW==1457 && QR_MIDDLE==1728 && QR_FORWARD_M<554);
        if (reverse || !precise || lim.full!=1 || lim.headers!=104 || j!=104 ||
                !((page>=3 && page<=18) || (page>=21 && page<=24))) return false;
        if (initialPage==26) return true; // U S G C or U G S C
        return initialPage==29 && !lim.t && lim.cells-n>lim.u-joins+1;
    }
#endif
#if defined(QR_NATIVE_ROOM) || defined(QR_QUEUE_WORDS)
    static int nativeLimit(int m,bool high) {
#ifdef QR_NATIVE40
        static constexpr int mixed[]={0,1,2,2,3,4,4,4,5,5,6,6,6,7,7,8,8,9,9,9,10,11,12,12,13,14,14,14,15,15,16,17};
        static constexpr int onlyHigh[]={0,1,2,2,2,2,3,3,3,3,4,4,5,5,5,6,6,7,7,7,8,8,9,9,10,10,10,11,11,11,12,12};
#else
        static constexpr int mixed[]={0,1,2,2,3,4,4,4,5,5,6,6,6,7,7,8,8};
        static constexpr int onlyHigh[]={0,1,2,2,2,2,3,3,3,3,4,4,5,5,5,6,6};
#endif
        return (high ? onlyHigh:mixed)[m-9];
    }
#endif
#ifdef QR_NATIVE_ROOM
    // See NATIVE_ROOM.md. A second declaration before S leaves
    // only one assignment after it, with an aligned singleton exit.
    vector<Mask> eligibleD=vector<Mask>(65536);
    static int pairIndex(const string& q,int i) {
        return 256*(unsigned char)q[i]+(unsigned char)q[i+1];
    }
    bool directRoom(const string& r,const State& s) const {
        int d=lim.d-s.d, m=lim.words-s.count, n=int(r.size());
        if (d>6 || m>25) return true;
        if (d<3 || m<9) return false;
        int required=n+int(!s.marked)-d;
        if (required>m-9) return false;
        bool initial=s.headers==24;
        bool high=s.page!=28 && (s.page!=20 || (s.mode==4 && lim.t==s.t)) &&
                  all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;});
        int cap=nativeLimit(m,high && !initial);
        if (required<=cap) return true;
        if (!initial && (s.page>=25 || s.page==20)) return false;
        if (!high) return true;
        // First try fitting all eligible words of D inside r. If D
        // spills, some of the Byte words cannot earn native credit.
        Mask possible=initial ? ~Mask(0):1u<<s.page;
        int pairs=0;
        for (int i=0;i+1<n;i++)
            if (possible&eligibleD[pairIndex(r,i)]) {
                pairs++;
                i++;
            }
        int waste=max(0,n+2-2*pairs-d);
        if (initial) waste=(waste+1)/2;
        return required<=max(cap+pairs,m-9-waste);
    }
#endif
#ifdef QR_QUEUE_WORDS
#include "queue_words.inc"
#endif
    void follow(const string& r, State s) {
#ifdef QR_HGHSC
        if (hghsc()) {
            int h=s.headers, n=s.pairs, left=lim.cells-n;
            if (h==28) {
                if (s.page!=29 || left<7) return;
            } else if (h==40) {
                if (s.page!=29 || s.mode!=4 || left<7 || n+lim.cells-lim.minimum<6) return;
            } else if (h==56) {
                if (s.page!=29 || s.t!=lim.t || !left) return;
            } else if (h==84) {
                if (s.page!=30 || s.t!=lim.t) return;
            } else if (h!=108 || !s.marked || s.t!=lim.t ||
                       (s.page>=25 || s.page==20)) return;
            if (h<108 && s.d+3>lim.d) return;
            if (!s.marked) {
                int spare=lim.d-s.d-3, cells=left+lim.t-s.t;
                if (!cells || !finalPage->needsDot(r,cells,spare)) return;
            }
        }
#endif
        // FULL128.md. The observed eligible count at T=0 is n-d-|r|.
        // Reserve one d and one ineligible word for the terminal.
        if (!reverse && full128() && !lim.t) {
            int remaining=min(13-s.pairs+int(r.size()),43-s.pairs-s.count);
            if (4*(s.k+remaining)<15+5*s.d) return;
        }
#if defined(QR_REVERSE104) && defined(QR_FULL104)
        // At full price 104 scan order F S H C is covered by the
        // four-segment bound. The other endings on 20 or 29
        // require the 82 and AF tests in REVERSE104.md.
        if (reverse && lim.headers==104 && lim.full==1 && !lim.ascii && lim.d<20) {
            int d=lim.d-s.d, m=lim.words-s.count;
            if (s.headers==24 && d<5) return;
            if (s.headers==52) {
                if (s.page==30) {
                    // Only F S C H. The final H retains one cell.
                    if (m<26 || d<6 || (d==6 && m<54) || s.pairs>=lim.cells) return;
                } else if (d<5) return;
            }
            if (s.headers==76 && (s.mode!=4 || s.page>=25 || s.page==20)) return;
            if (s.headers==80 && s.page!=30) return;
        }
#endif
#ifdef QR_QUEUE_WORDS
        if (!allowsEnding(r,s)) return;
#endif
#ifdef QR_NATIVE_ROOM
        bool avoidD=false;
        if (!reverse && lim.headers==100) {
            if ((s.headers==48 || (s.headers==76 && s.page==30)) && !directRoom(r,s)) return;
            if (s.headers==24 && s.page==26 && !directRoom(r,s)) {
                avoidD=true;
#ifdef QR_ONE
                // S must now follow UTF-8 directly. Reserve one d
                // for the terminal and use the known-byte parser.
                if (lim.d<=s.d || !toDot(r,lim.t-s.t,lim.d-s.d-1)) return;
#endif
            }
        }
#endif
#ifdef QR_DOT_SOURCE
        if (!canSupplyDot(r,s)) return;
#endif
#ifdef QR_HKS32
        if (excludesHKS32(s)) return;
#endif
#ifdef QR_POSITION
        if (!reverse && s.page==22 && s.headers==lim.headers &&
                r.size()<=PositionBound::N &&
                (s.ascii==lim.ascii || all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) &&
                !fitsPosition(r,lim.d-s.d+lim.words-s.count)) return;
#endif
#if defined(QR_END_H) && defined(QR_SPAN35)
        if (!reverse && finalPage && lim.headers-s.headers==28 &&
                s.ascii==lim.ascii && ((s.page>=3 && s.page<=18) ||
                (s.page>=21 && s.page<=24)) && !reachesH(r,s)) return;
#endif
#ifdef QR_SPAN35
#ifdef QR_PRE30
        if (!reverse && finalPage && !s.marked && s.headers+52==lim.headers &&
                (s.page==4 || s.page==6 || s.page==7 || s.page==22) &&
                lim.d-s.d==4 && lim.ascii==s.ascii && lim.u==s.u &&
                lim.words-s.count<=30 &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
            auto& tab=pre30[s.page];
            if (tab.empty()) tab=span35::earlier(finalPage->last[s.page]);
            if (!span37::allows(tab,r,lim.words-s.count)) return;
        }
#endif
#ifdef QR_TWOEND
        if ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)) {
            bool two=s.headers+24==lim.headers && lim.d-s.d<=4;
            if ((two || (!reverse && s.headers==lim.headers)) &&
                    (lim.ascii==s.ascii || all_of(r.begin(),r.end(),[](unsigned char a){return a>=128;}))) {
                if (singleEnd.empty()) buildEnds();
                if (!(two ? twoEnd:singleEnd)[s.page].allows(
                        r,lim.d-s.d,0,lim.words-s.count)) return;
            }
        }
#endif
        if (!reverse && s.headers+24==lim.headers) {
            if (!s.marked && s.page==30 && s.ascii==lim.ascii &&
                    !span35::allows(r,lim.d-s.d,lim.words-s.count,false)) return;
            if (s.page==22 && !lim.t && !lim.ascii &&
                    all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
                if (mixed.empty()) buildMixed();
                if (none_of(mixed.begin(),mixed.end(),[&](const auto& p) {
                    return p.allows(r,lim.d-s.d,0,lim.words-s.count);
                })) return;
            }
        }
#endif
#ifdef QR_SPAN37
        // Before the mark, with exactly the S and final declaration
        // left, all three d are reserved for the exit. See ENTRY_SPAN.md.
        if (!reverse && !s.marked && s.ascii==lim.ascii && lim.d-s.d<=3 &&
                lim.words-s.count<=37 && lim.headers-s.headers==(s.page==30 ? 24:52)) {
            int m=lim.words-s.count;
            if (lim.d-s.d<3 || m<15) return;
            if (s.page==30 && !span37::allows(span37::before,r,m)) return;
            if (finalPage && s.page==4) {
                static const auto costs=span37::preceding(finalPage->last[4]);
                if (!span37::allows(costs,r,m)) return;
            }
            if (finalPage && s.page==6) {
                static const auto costs=span37::preceding(finalPage->last[6]);
                if (!span37::allows(costs,r,m)) return;
            }
        }
#endif
#ifdef QR_FIVE116
        // With no excess Byte bytes only seven orders survive.
        // See ORDERS116.md for the header and consumption tests.
        if (!reverse && !lim.t && lim.headers==116 && lim.words<87 && lim.d<20) {
            int left=lim.d-s.d, room=lim.cells-s.pairs, h=s.headers;
            if (h!=28 && h!=52 && h!=56 && h!=64 && h!=80 && h!=92 && h!=104 && h!=116) return;
            if (h==28 && s.page==30 && left<3) return;
            if ((h==52 || h==64) && (s.page!=20 || left<3)) return;
            if (h==56 && s.page!=30) return;
            if (h==80 && (s.page==30 || s.page==29 || !s.marked)) return;
            if (h==92 && (s.page==30 ? left<3 : s.page!=20 || !s.marked)) return;
            if (h==104 && (s.page!=20 || s.mode!=8 || !s.marked)) return;
            if (h==116 && (!s.marked || s.page>=25)) return;
            if (s.marked && (h==56 || h==80 || (h==92 && s.page==20) || h==104) &&
                    lim.cells<=24 && s.d<3) return;
            if (h==80 && s.page!=20 && left<2) return;
            if ((h==104 || (h==116 && s.page==20)) && left<2) return;
            if (!s.marked) {
                int bytes=2*room+lim.ascii-s.ascii+(left-1)/2;
                if (h==28 || h==52 || (h==64 && s.mode==4))
                    bytes+=lim.u-s.u+1+3*(max(0,left-3)/2);
                if (int(r.size())>=bytes && r.find(char(0xb7))==string::npos &&
                        r.find(char(0x50))==string::npos) return;
            }
        }
        // Check the remaining changes of label before doing a queue
        // lookup. In reverse only UTF-8 and 29 can precede S here.
        if (reverse && !s.marked && (lim.headers==104 || lim.headers==116)) {
            if (s.page!=26 && s.page!=29 && s.page!=30) return;
            if (s.page==26 && s.headers!=24) return;
            if ((lim.headers==104 || lim.d-s.d<=4) &&
                    s.headers!=24 && s.headers!=52 && s.headers!=80) return;
            if (s.headers==80 && s.page!=30) return;
        }
        if (!reverse) {
            int remain=lim.headers-s.headers, left=lim.d-s.d;
            if (!s.marked && left<20) {
                int extra=remain-(s.page==30 ? 24:52);
                int charge=lim.words-s.count<87 ? 3:2;
                if (extra==12 && ((s.page!=20 && s.page!=29) || left<charge)) return;
                if (extra==16 && (s.page!=29 || s.mode!=4 || left<charge)) return;
                if (extra==20) return;
            }
            if (left<2 && (remain==12 ||
                    (remain==0 && (s.page==20 || s.page==29 || s.page==30)))) return;
            if (s.pairs<lim.minimum && s.mode==4 && remain==24 &&
                    (s.page!=20 || left<2)) return;
        }
#endif
#ifdef QR_MARK34
        // See MARK_REACH.md. The only openings that can reach the
        // dot without spending the last d now start with F or T.
        if (!reverse && lim.headers==116 && lim.t<=2 && lim.cells+lim.t<=34 &&
                lim.words<87 && lim.d<=1) {
            if (!lim.d || lim.t!=2 || !s.t) return;
            if (s.headers==24) {
                if ((s.page!=26 && s.page!=28) || s.t!=1) return;
            } else if (s.headers==52) {
                if (s.page!=30 || s.t!=1) return;
            } else if (s.headers==76 || s.headers==80 || s.headers==92) {
                if (s.page!=29 || !s.marked || (s.headers!=80 && s.t!=2)) return;
            } else if (s.headers!=116) return;
        }
#endif
#ifdef QR_REVPAIR
        if (lim.headers==76 && s.page==26 && lim.full!=2 &&
                prefix->price(r,lim.minimum)>lim.t-s.t) return;
#ifdef QR_LAYOUT112
        // Other prefixes would leave a single 24-bit exit or a
        // 36-bit exit on 20 or through an unmarked terminal.
#ifdef QR_DIRECT17
        // A detour before S forces the direct ending S C in reverse.
        // Its charge applies to any incoming bytes (DIRECT17.md).
        if (reverse && lim.headers==100 && !s.marked &&
                (lim.d-s.d+lim.u-s.u<7 || lim.words-s.count<17)) {
            if (s.headers!=24 && s.page!=30) return;
            int spare=lim.d-s.d;
            if (spare<0) return;
            if (s.headers==24 && spare<=5 && !toDot(r,lim.t-s.t,spare)) return;
        }
#endif
        if (reverse && ((lim.headers==100 && lim.d<=4) ||
                        (lim.headers==112 && lim.d<=2)
#ifdef QR_TURN112
                        // TURN112.md. The only detour crosses with BD.
                        || (lim.headers==112 && lim.d==3 && lim.u<=2 && QR_TURN112<789)
#endif
#ifdef QR_DIRECT31
                        // DIRECT31.md. An indirect start needs C, U and F.
                        || (lim.headers==112 && lim.d==3 && !lim.u &&
                            lim.words<(lim.ascii<4 ? 33:18))
#endif
                        ) && !s.marked) {
            if (s.headers!=24 && s.page!=30) return;
#ifdef QR_ONE
            if (s.headers==24 && !toDot(r,lim.t-s.t,lim.d-s.d)) return;
#endif
        }
#endif
        if (reverse && lim.headers==100 && lim.d<=2) {
            if (!s.marked && s.page!=26 && s.page!=30) return;
            if (s.page==0 && (s.headers!=100 || r!="\x83")) return;
            if (s.headers>=88 && s.page>=20 && !(s.page>=21 && s.page<=24)) {
                if (r.size()>1 || s.d==lim.d) return;
                if (s.headers==100 && (lim.d-s.d<2 ||
                        (s.page!=20 && s.page!=29))) return;
            }
#if defined(QR_ONE) && !defined(QR_LAYOUT112)
            if (s.page==26 && s.headers==24 &&
                    !toDot(r,lim.t-s.t,lim.d-s.d)) return;
#endif
        }
#ifdef QR_SINGLE100
        // A direct S exit needs at least three d below 87 words.
        if (!reverse && lim.headers==100 && lim.d<=2 && lim.words<87) {
            if (lim.d==0) return;
            if (!s.marked && s.headers!=24 && s.page!=30) return;
            if (s.headers<100 && s.d==lim.d) return;
            if (s.headers==24 && s.page==26 && !toDot(r,lim.t-s.t,lim.d-s.d-1)) return;
        }
#endif
        if (needsKanji() && s.page==26) {
            // Reserve one d for the terminal. All S cells come before K.
            if (lim.d<=s.d || !toDot(r,lim.t-s.t,lim.d-s.d-1)) return;
        }
#endif
        if (!s.marked && s.pairs>=lim.cells) return;
#ifdef QR_REACH100
        // Reserve a single-page exit, then bound consumption through
        // the dot using the remaining excess. See DIRECT17.md.
        if (!reverse && lim.headers==100 && !s.marked && lim.d<=5 && lim.words<87 &&
                (s.headers==48 || (s.headers==76 && s.page==30))) {
            int left=lim.d-s.d, a=lim.ascii-s.ascii, remain=lim.words-s.count;
            int single=left==3 ? max(10,15-a) : left==4 ? 10 : 9;
            if (left<3 || remain<single) return;
            int allowance=s.mode==4 ? remain-single:0;
            if (s.mode==4 && s.page>=26) allowance=min(allowance,lim.t-s.t);
            int bytes=2*(lim.cells-s.pairs+allowance)+a+(left-3)/2;
            if (int(r.size())>=bytes &&
                    r.find(char(0xb7))==string::npos && r.find(char(0x50))==string::npos)
                return;
        }
#endif
#ifdef QR_88
#ifdef QR_REVERSE88
        // At most 15 d still forces UTF-8, shared Hanzi, C and unmarked Latin-1.
        if (reverse && lim.headers==88 && lim.d<=15 && (s.page==26 || s.page==30)) {
            // One unmarked terminal and at least 13 preceding C words.
            int left=lim.words-s.count;
            if (left<14) return;
            int spare=lim.d-s.d-(left<23 ? 4:3);
            if (spare<0) return;
            if (s.page==26 && prefix->price(r,lim.minimum)>lim.t-s.t) return;
#ifdef QR_ONE
            if (s.page==26 && spare<=5 && !toDot(r,lim.t-s.t,spare)) return;
#else
            if (s.page==26 && spare<=1 && !toDot(r,lim.t-s.t,spare)) return;
#endif
        }
#else
        if (reverse && lim.headers==88 && lim.d<=4 && (s.page==26 || s.page==30)) {
            int spare=lim.d-s.d-3;
            if (spare<0) return;
            if (s.page==26 && prefix->price(r,lim.minimum)>lim.t-s.t) return;
            if (s.page==26 && !toDot(r,lim.t-s.t,spare)) return;
        }
#endif
        if (lim.full==5) {
            // The full pattern has a reverse UTF-8 start, all native
            // cells in S, a singleton page, then unmarked Latin-1.
            if (!reverse) return;
            if (s.page==26 || s.page==30) {
                int spare=lim.d-s.d-3;
                if (spare<0) return;
                if (s.page==26 && prefix->price(r,lim.cells)>lim.t-s.t) return;
                if (s.page==26 && spare<=1 && !toDot(r,lim.t-s.t,spare)) return;
            }
        }
#endif
#ifdef QR_DROP
        if (reverse && lim.headers==76 && !s.marked &&
                lim.d-s.d+lim.u-s.u<8) return;
#endif
#ifdef QR_ROUND
        if (lim.full==2) {
            // Full R=76 with a forced singleton exit. The pair bound
            // reserves d even when some of the initial Byte run is skipped.
            if (!s.marked && 128*(lim.d-s.d)+lim.words-s.count<(reverse?648:292)) return;
#ifdef QR_DEEP
            if (s.page==26 && prefix->price(r,lim.cells)>lim.t-s.t) return;
            int cost=(reverse?648:292)-lim.words+s.count;
            int spare=lim.d-s.d-(cost+127)/128;
            if (s.page==26 && spare>=0 && spare<=1 && !toDot(r,lim.t-s.t,spare)) return;
#else
            if (s.page==26 && prefix->price(r,min(4,lim.cells))>lim.t-s.t) return;
#endif
        }
#endif
        // The only header not divisible by twelve is Hanzi (16).
#ifdef QR_EXIT
        // With a single 28-bit opening left after S the only new label
        // can be ordinary Hanzi. Its terminal closure cannot reach S.
        if (!s.marked && lim.headers-s.headers==(s.page==30?28:56)) return;
#endif
        int hanzi=(lim.headers-s.headers)%12/4;
        if (!s.marked && s.page!=30 && !hanzi) hanzi=3;
        if (s.pairs+hanzi>lim.cells) return;
#ifdef QR_DROP
        // Only S and one final assignment remain. See LAST_GROUP.md.
        if (!s.marked && s.headers+(s.page==30?0:28)+24==lim.headers) {
            if (reverse && lim.d-s.d<=4) return;
#ifdef QR_DIRECT17
            if (reverse && (lim.words-s.count<17 ||
                    lim.d-s.d+lim.u-s.u<7)) return;
#endif
#ifdef QR_ONE
            // A forward exit on 20 needs at least 20 d. All other
            // multibyte pages fail. Reserve a direct single-byte ending.
            if (!reverse && lim.d-s.d<20) {
                int m=lim.words-s.count;
                int a=lim.ascii-s.ascii;
                if (m<9) return;
                int need=m>=87 ? 2 : m>=10 && m+a>=15 ? 3 : m>=10 ? 4 : 5;
                int spare=lim.d-s.d-need;
                if (spare<0) return;
                if (s.page==26 && spare<=5 && !toDot(r,lim.t-s.t,spare)) return;
            }
#endif
            if (!reverse && lim.d-s.d<=3 && lim.words-s.count<87) {
                if (lim.d-s.d<3 || lim.words-s.count<10 ||
                        lim.words-s.count+lim.ascii-s.ascii<15) return;
#ifdef QR_NOJOIN38
                // At three d the required C count depends on how many
                // joins the suffix may spend, including the dot.
                int joins=lim.u-s.u, letters=lim.words-s.count;
                static constexpr int words[]={38,37,16,15};
#ifdef QR_ROTATED38
                // Four rotations preserve every bound. Independently,
                // refusing all native Kanji in C can raise the price.
                if (lim.ascii-s.ascii<=4) {
                    if (letters<words[min(3,joins)]) return;
                } else if (joins==0 && letters<11) return;
                if (lim.k==s.k && letters<(joins<=4 ? 87 : joins==5 ? 23:22)) return;
#else
                if (lim.ascii==s.ascii && letters<words[min(3,joins)]) return;
#endif
#endif
                // A C exit needs all three d. A prefix in 26 must
                // still be parseable up to the dot at zero d.
                if (s.page==26 && !toDot(r,lim.t-s.t,0)) return;
            }
        }
#endif
        if (!reverse && !s.marked && s.headers+(s.page==30?0:28)+24==lim.headers) {
            // Only these two intermediate pages can supply B7 at d=0.
            if (lim.headers==104 && s.headers==52 && lim.t==0 && lim.d<=3
                    && lim.words<36 && s.page!=4 && s.page!=6
                    && ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)))
                return;
#ifdef QR_SINGLE
            // With at most one d the terminal must be a singleton
            // page C. From S to C the pair lemma requires at least two.
            if (lim.d-s.d<2) return;
#endif
            // With no excess Byte bytes, K cannot terminate and
            // page 20 singletons preserve A4. See PAIR_L.md.
            if (s.t==lim.t && (lim.d-s.d)*128+lim.words-s.count<2*128+36) return;
        }
#if defined(QR_ZERO35) && defined(QR_PRE30) && defined(QR_SPAN35)
        // The dot and its suffix need four d. No remaining zero-d
        // singleton page except 4, 6 and 7 can introduce B7.
        if (!reverse && !s.marked && s.headers+52==lim.headers &&
                ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)) &&
                s.page!=4 && s.page!=6 && s.page!=7 &&
                lim.d-s.d==4 && lim.ascii==s.ascii && lim.u-s.u<=1 &&
                lim.words-s.count<=36 && r.find(char(0xb7))==string::npos &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) return;
        if (!reverse && !s.marked && s.headers+52==lim.headers &&
                (s.page==22 || s.page==26 || s.page==29) && s.mode==4 &&
                lim.d-s.d==4 && lim.ascii==s.ascii && lim.u==s.u &&
                lim.words-s.count<=35 &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
            if (zero35[s.page].empty()) buildZero(s.page);
            if (!span37::allows(zero35[s.page],r,lim.words-s.count)) return;
        }
#endif
#ifdef QR_FIND35
#if defined(QR_ONE) && defined(QR_ROTATED38)
        // A second declaration before S would force a direct C exit,
        // excluded by the three-d bounds. Reserve one d for closure.
        if (!reverse && lim.headers==100 && s.headers==24 && s.page==26 &&
                lim.d-s.d<=3 && lim.u-s.u<=1 && lim.ascii-s.ascii<=4 &&
                lim.words-s.count<(lim.u==s.u ? 38:37)) {
            if (lim.d<=s.d || !toDot(r,lim.t-s.t,lim.d-s.d-1)) return;
        }
#endif
        // Only B7, 8174 and 8256 can supply the marked B7 in S.
        if (!reverse && !s.marked && s.headers+52==lim.headers &&
                (s.page==20 || s.page==28) && lim.d-s.d==4 &&
                lim.ascii==s.ascii && lim.u==s.u && lim.words-s.count<=36 &&
                !source(r)) {
            int room=s.mode==8 ? lim.cells-s.pairs-1 : lim.t-s.t;
            int limit=room*(s.page==20 && s.mode==4 ? 3:2);
            if (int(r.size())>=limit) {
                bool hit=false;
                for(int i=1;i<limit;i++) if(dotSources[s.page==28][pairCode(r,i-1)]) {
                    hit=true;
                    break;
                }
                if (!hit) return;
            }
        }
#endif
#ifdef QR_LATE4
        if (reverse && !lateArrival(r,s)) return;
#endif
        // When every later word belongs to a final singleton page,
        // the same two-mark distances apply. Ignore mixed ASCII queues.
#ifdef QR_REVPAIR
        // A full interval cannot leave a strict crossing on page 20.
        if (!reverse && lim.full==1 && s.headers==lim.headers && s.page==20 &&
                r!="\xef\xbd" && r!="\xbd\xef" && r!="\xef\xbd\xbd\xef") return;
        if (!reverse && lim.full==1 && lim.t && !s.t &&
                s.headers+24==lim.headers && !multiBounds.empty() &&
                ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)) &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;}) &&
                !multiBounds[s.page].allows(r,lim.d-s.d,0,lim.words-s.count)) return;
        if (reverse && !reverseBounds.empty() &&
                (s.headers==lim.headers || s.headers+12==lim.headers) &&
                ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)) &&
                (lim.ascii==s.ascii || all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) &&
                !reverseBounds[s.page+(s.headers==lim.headers ? 0:25)].allows(
                    r,lim.d-s.d,lim.k-s.k,lim.words-s.count)) return;
#endif
        if (finalPage && s.headers==lim.headers &&
                ((s.page>=3 && s.page<=18) || (s.page>=21 && s.page<=24)) &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
#ifdef QR_LAST
            if (precise && (lim.headers==100 || initialPage==26 || initialPage==28)
                    && s.pairs!=lim.cells) return;
            if (precise && initialPage==26 && lim.t-s.t>lim.d-s.d) return;
            if (s.page==22) for (auto& w:finalPage->repriced)
                if (!w.allows(r,lim.d-s.d,lim.k-s.k,lim.words-s.count)) return;
#endif
            for (auto& w:finalPage->bounds[s.page])
                if (!w.allows(r,lim.d-s.d,lim.k-s.k,lim.words-s.count)) return;
        }
#ifdef QR_TAIL
        // No remaining joins means disjoint consecutive masks inside
        // the suffix. See the terminal22 closure in phase_prices.py.
        if (reverse && s.page==22 && s.headers==lim.headers &&
                lim.u==s.u && lim.ascii==s.ascii && lim.d-s.d<=4 &&
                int(r.size())>2*(lim.d-s.d)-1) return;
        // Additive queue certificates for a final singleton page, with
        // an optional intervening S segment. See phase_prices.py.
        if (!reverse && lim.headers==104 && lim.full==1
#ifndef QR_REMAINDER
                && !lim.ascii
#endif
                && lim.t==s.t && lim.words<87
                && (lim.d<12
#ifdef QR_DOT_SOURCE
                    || (!s.marked && lim.d-s.d<20)
#endif
#ifdef QR_QUEUE_WORDS
                    || (!lim.t && s.marked && s.headers==80 && s.page==22)
#endif
                )
                ) {
            if (s.headers==104 && s.page==20 && s.mode==4 && !lim.ascii) {
                // Each non-identity contributes EF BD to the queue.
                if (r.size()%2) return;
                for (unsigned char c:r) if (c!=0xef && c!=0xbd) return;
            }
            bool before=!s.marked && ((s.headers==52 && s.mode==4) ||
                                      (s.headers==80 && s.page==30));
            bool after=s.marked && s.headers==80 && s.mode==4 && s.page==22;
            if ((before || after) && all_of(r.begin(),r.end(),
                                    [](unsigned char c){return c>=128;})) {
                struct Tail {
                    int kind,pages,ends,m,d,k,h,dot,rm,rd,w[384];
                };
                static constexpr Tail weights[]={
#include "phase_prices.inc"
                };
                // In the first case the last page follows S directly.
                int d=lim.d-s.d;
                int ends=before ? (1<<22)|(1<<7)|(1<<21)|(1<<23)
                                : ((1<<25)-8) & ~(1<<14|1<<19|1<<22);
                if (before) {
                    if (d<4) ends&=~(1<<7);
                    if (d<7) ends&=~(1<<21);
                    if (d<9) ends&=~(1<<23);
                }
                for (auto& w:weights) {
                    if ((w.kind==2)!=after || !(w.pages&(1<<s.page)) ||
                            !(w.ends&ends)) continue;
                    int price=w.m*(lim.words-s.count)+w.d*d+w.k*(lim.k-s.k)
                             +w.h*(lim.cells-s.pairs)-w.dot-9*w.rm-3*w.rd;
                    for (unsigned char c:r) price-=w.w[c-128];
                    if (price<0) ends&=~w.ends;
                    if (!ends) return;
                }
            }
        }
#endif
#ifdef QR_DOT_PRICE
        // All y in this continuation are high. ASCII elsewhere
        // in the full profile cannot rotate a high first byte.
        if (!reverse && lim.headers==76 && !s.marked && lim.d-s.d<=8 &&
                ((s.page==26 && s.headers==24) || (s.page==30 && s.headers==52)) &&
                lim.words<87 &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
            struct Price { int cap,page,m,d,k,dot,t,h,w[256]; };
            static constexpr Price weights[]={
#include "extra_dot_prices.inc"
            };
            int pages=(lim.d-s.d>=3 ? 1<<22:0) | (lim.d-s.d>=4 ? 1<<7:0)
                     | (lim.d-s.d>=7 ? 1<<21:0);
            for (auto& w:weights) {
                if (lim.d-s.d>w.cap || !(pages&(1<<w.page))) continue;
                int bound=w.m*(lim.words-s.count)+w.d*(lim.d-s.d)+w.k*(lim.k-s.k)
                         +w.dot+(lim.cells-s.pairs-1)*w.h+w.t*(lim.t-s.t);
                for (unsigned char c:r) bound-=w.w[c-128];
                if (bound<0) pages&=~(1<<w.page);
            }
            if (!pages) return;
        }
        if (!reverse && lim.headers==76 && lim.cells==1 && s.page==26 &&
                s.headers==24 && !s.marked && lim.d-s.d<=6 &&
                all_of(r.begin(),r.end(),[](unsigned char c){return c>=128;})) {
            struct DotPrice { int page,m,d,k,h,t,w[256]; };
            static constexpr DotPrice dotWeights[]={
#include "dot_prices.inc"
            };
            int pages=(1<<22) | (lim.d-s.d>=4 ? 1<<7:0);
            for (auto& w:dotWeights) {
                if (!(pages&(1<<w.page))) continue;
                int bound=w.m*(lim.words-s.count)+w.d*(lim.d-s.d)+w.k*(lim.k-s.k)
                         +w.h+w.t*(lim.t-s.t);
                for (unsigned char c:r) bound-=w.w[c-128];
                if (bound<0) pages&=~(1<<w.page);
                if (!pages) return;
            }
        }
#endif
#ifdef QR_REMAINDER
        if (!reverse && s.headers+12==lim.headers &&
                (s.page==29 ? s.mode!=13 || lim.t==s.t :
                 s.page!=20 || s.mode!=8)) return;
        if (!reverse && s.headers==lim.headers && s.page==29 &&
                r!="\xe4" && r!="\xd1") return;
        if (!reverse && lim.full==1 && lim.t && !s.t && lim.d<20) {
            bool singleton=(s.page>=3 && s.page<=18)||(s.page>=21 && s.page<=24);
            if (singleton && s.headers==lim.headers) return;
            if (!s.marked && s.headers+(s.page==30 ? 0:28)+24==lim.headers &&
                    !(s.page==20 && s.mode==4)) return;
        }
#endif
#ifdef QR_QUEUE_WORDS
        if (!allowsThroughS(r,s)) return;
#ifdef QR_WORDS100
        if (!allows100(r,s)) return;
#endif
#ifdef QR_WORDS104
        if (!allows104(r,s)) return;
#endif
#endif
        if (seen(r,s)) return;
        if (s.ascii<lim.ascii && (unsigned char)r.front()<128) {
            State moved=s;
            ++moved.ascii;
            follow(r.substr(1)+r[0],moved);
        }
        ++visits;
        auto extend=[&](const Step& t) {
            const auto& e=t.e;
#ifdef QR_OPENING120
            if (!reverse && lim.headers==120 && !s.marked &&
                    e.page!=29 && e.page!=30) return;
#endif
            Mask common=s.mask&e.mask;
            if ((!s.page && e.page) || (common && s.u>=lim.u)) return;
            int extra=s.t+(e.byte ? int(e.y.size())-1:0);
            if (extra>lim.t) return;
            bool change=s.page!=e.page;
            int j=s.headers+(change && e.page ? 12 : 0)
                  +(change || s.mode!=t.mode ? (t.mode==13 ? 16:12):0);
#ifdef QR_NATIVE_ROOM
            if (avoidD && j==48) return;
#endif
            bool marked=s.marked || e.dot;
#if QR_REVERSE82 > 1
            // In reverse, F S C now forces a final H. See REVERSE82.md.
            if (reverse && lim.headers==104 && s.page==30 && s.headers==52 &&
                    j==76 && ((e.page>=3 && e.page<=18) || (e.page>=21 && e.page<=24))) {
                int d=lim.d-s.d, m=lim.words-s.count;
                if (QR_REVERSE82<463 || d<6 || (d==6 && QR_REVERSE82<626)) return;
                if (e.page==22) {
                    if (m<(d==6 ? 54:26)) return;
                } else if ((e.page!=21 && e.page!=23) || m<28 || d<(e.page==21 ? 8:9))
                    return;
            }
#endif
#ifdef QR_88
#ifdef QR_REVERSE88
            if (reverse && lim.headers==88 && lim.d<=15 && change) {
                if (s.page==26 && e.page!=30) return;
                if (s.page==30 && (!s.marked || s.pairs<lim.minimum ||
                        !(e.page==7 || e.page==21 || e.page==22 || e.page==23))) return;
                if (s.page!=26 && s.page!=30 && e.page) return;
            }
#endif
            if (lim.full==5 && change) {
                if (s.page==26 && e.page!=30) return;
                if (s.page==30 && (!s.marked || s.pairs!=lim.cells ||
                        !(e.page==7 || e.page==21 || e.page==22 || e.page==23))) return;
                if (s.page!=26 && s.page!=30 && e.page) return;
            }
#endif
            if (j>lim.headers || (!marked && j+(e.page==30 ? 0:28)+24>lim.headers)) return;
            int room=lim.headers-j;
            if (room==4 || room==8 || room==20) return;
#ifdef QR_REMAINDER
            if (!reverse && room==12 && e.page!=20 && e.page!=29) return;
#endif
            int d=s.d+e.d, k=s.k+e.k;
            int n=s.pairs+(!e.byte), m=s.count+e.byte;
            if (d>lim.d || k>lim.k || n>lim.cells || m>lim.words) return;
#ifdef QR_HGHSC
            if (hghsc()) {
                if (j==40 && (extra==1 || extra==lim.t) && nativeRow(e.y)) return;
                if (j==108 && (e.page>=25 || e.page==20 || !marked ||
                            extra!=lim.t)) return;
            }
#endif
#if QR_FORWARD_M == 550 || (QR_REVERSE82 == 663 && QR_NARROW == 1857)
            // A single missing opening with no excess. See ASCII6.md.
            if (!reverse && lim.full==6 && j==104 && !lim.t && lim.ascii==1 &&
                    ((QR_NARROW==1457 && lim.cells==18 && lim.words==24) ||
                     (QR_NARROW==1857 && lim.cells==23 && lim.words==30)) &&
                    lim.u==1 && (e.page<=18 || (e.page>=21 && e.page<=24)) &&
                    lim.cells-n>lim.u-s.u-bool(common)+1) return;
#endif
#ifdef QR_FORWARD_M
            if (forwardM(e.page,j,n,s.u+bool(common))) return;
#if QR_FORWARD_M == 551
            if (!reverse && j==lim.headers && (e.page<=18 || (e.page>=21 && e.page<=24))) {
                if (special551(7) && lim.cells-n>1) return;
                if (special551(11) && (!extra || lim.cells-n>lim.u-s.u-bool(common)+1)) return;
                if (special551(82) && (initialPage==26 || initialPage==28)
                        && lim.cells!=n) return;
            }
#endif
            if (!reverse && j==128 && full128() && (e.page<=18 || (e.page>=21 && e.page<=24)) &&
                    ((lim.t && !extra) || 14-n>lim.u-s.u-bool(common)+1)) return;
#endif
#ifdef QR_REVPAIR
#ifdef QR_SINGLE100
            if (lim.headers==100 && lim.d<=1) {
                if (j==52 && e.page!=30) return;
                if (j==76 && (!s.marked || (e.byte && lim.full==1 && n!=lim.cells))) return;
                if (j==100 && (e.page==0 || e.page==20 || e.page>=25)) return;
                if (j!=24 && j!=52 && j!=76 && j!=100) return;
            }
#endif
            if (needsKanji()) {
                if (j==52 && (e.page!=30 || n>3)) return;
                if (j==76 && (t.mode!=8 || !s.marked)) return;
                if (j==100 && (e.page>=25 || e.page==20 || n!=lim.cells)) return;
                if (j!=24 && j!=52 && j!=76 && j!=100) return;
            }
#endif
#ifdef QR_LAYOUT112
            // Before S, the only viable detour at 112 is a complete
            // B/K pair on 20, followed by a direct S to C exit.
            if (!reverse && lim.headers==112 && lim.d<20 && !marked) {
                if (t.mode==13 && e.page!=30) return;
                if (j==48 || j==60) {
                    if (e.page!=20 || lim.d-d<(lim.words<87 ? 3 : 2)) return;
                }
            }
#endif
#ifdef QR_FOUR116
            if (!reverse && lim.headers==112 && lim.d<=1 && !lim.ascii) {
                // F, G or T; then S, both modes on 20 and one C.
                if (j==24 && !e.byte) return;
                if (j==52 && e.page!=30) return;
                if ((j==76 || j==88) && (e.page!=20 || !marked)) return;
                if (j==112 && (e.page==20 || e.page>=25)) return;
                if (j!=24 && j!=52 && j!=76 && j!=88 && j!=112) return;
            }
#endif
#ifdef QR_FOUR116
            if (!reverse && lim.headers==116 && !lim.t && lim.cells<=24 && !lim.ascii &&
                    lim.words<87 && lim.d==4 && lim.u<=2) {
                // Induction over the compressed label word. Only HSBKC,
                // HSKBC, (H or S)BKSC and (H or S)KBSC survive.
                if (change || s.mode!=t.mode) {
                    if (j==52 && (e.page!=20 || d>1)) return;
                    if (j==56 && e.page!=30) return;
                    if (j==64 && (e.page!=20 || d>1)) return;
                    if (j==80 && (e.page!=20 || d!=3)) return;
                    if (j==92 && (e.page==30 ? d>1 : e.page!=20 || d!=3)) return;
                    if (j==116 && (e.page==20 || e.page==29 || e.page==30)) return;
                    if (j!=52 && j!=56 && j!=64 && j!=80 && j!=92 && j!=116) return;
                }
                if (j==56 && marked && d!=3) return;
                if ((j==52 || j==64 || (j==92 && e.page==30)) && d>1) return;
            }
#endif

#ifdef QR_DROP
            // With 24 bits remaining a final Kanji segment can retain
            // only one word. AF is its only possible lead in physical order.
            if (reverse && s.page==30 && s.marked && change && e.byte && e.page!=20
                    && room==24 && n+1<lim.minimum) return;
#endif
#ifdef QR_ONE
            if (!reverse && lim.headers==76 && s.headers==52 && s.page==30
                    && s.marked && change && lim.d-s.d<20) {
                // There is just one S in this three-group interval.
                int need=e.page==22 ? 2 : e.page==7 ? 4 :
                         e.page==21 ? 7 : e.page==23 ? 9 : 20;
                if (lim.d-s.d<need) return;
            }
#endif
            if (n<lim.minimum && e.byte && j+12>lim.headers) return;
            if (n<lim.minimum && e.byte && e.page!=20 && e.page!=29 && j+24>lim.headers) return;
            if (j==lim.headers && !reverse && (e.page==30 || e.page==26 || e.page==28 || t.mode==8)) return;
            auto z=r+e.y;
            if (e.x.size()>=z.size()) {
                if (!e.x.starts_with(z) || !marked || n<lim.minimum || (j!=lim.headers && e.page))
                    return;
#ifdef QR_REVPAIR
                if (!reverse && lim.full==1 && e.page==20 && e.x.size()>z.size()) return;
#endif
#ifdef QR_HANZI
                // Losing a 16-bit header alone leaves the associated
                // declaration at an endpoint of the retained interval.
                if (lim.full==3 && initialPage!=29 && initialPage!=30 &&
                        e.page!=29 && e.page!=30) return;
#endif
#ifdef QR_ROUND
                // Even if a 12-bit header was omitted at R=100, a Kanji
                // segment cannot adjoin these endpoint pages.
                if (lim.full!=3 && lim.headers==100 && n!=lim.cells &&
                        (e.page<=18 || (e.page>=21 && e.page<=24))) return;
#endif
#ifdef QR_REMAINDER
                // Every omitted non-ASCII Byte word contributes at most
                // three excess bytes. The precise cache matches both counts.
                if (precise && lim.t-extra>3*(lim.words-m)) return;
#ifdef QR_SIX
                if (!reverse && (e.page<=18 || (e.page>=21 && e.page<=24))) {
                    // A lone missing 12-bit opening cannot hide native
                    // cells outside these two Byte endpoints.
                    if (lim.full==6 && (initialPage==26 || initialPage==28)
                            && n!=lim.cells) return;
                    // One lost opening also allows a Latin-1 prefix.
                    // It cannot leave 83 before ordinary Hanzi. The
                    // omitted initial Hanzi therefore still form one run.
                    // A preceding Byte run on 29 uses exactly the
                    // same scalar pairs and cannot break that cover.
                    if (lim.full==6 && initialPage==29 && !lim.ascii &&
                            lim.cells-n>lim.u-s.u-bool(common)+1) return;
                    // All omitted initial ordinary Hanzi and trailing
                    // singletons align and save all but two openings.
                    if (precise && lim.full==1 && lim.headers==104 &&
                            initialPage==29 && !lim.t && !lim.ascii &&
                            lim.cells-n+lim.words-m>lim.u-s.u-bool(common)
                              +(n<lim.cells)+(m<lim.words))
                        return;
                }
#endif
#endif
                if (precise && (e.page<=18 || (e.page>=21 && e.page<=24))) {
#ifdef QR_REMAINDER
                    if (lim.full==1 && lim.t && !extra) return;
#endif
                    // Only a Byte start can omit multibyte Byte words.
                    // See NARROW_HIGH.md and WIDTHS.md.
#ifdef QR_WIDTH
                    if (e.x.size()>z.size()) return;
                    if ((lim.headers==100 || initialPage==26 || initialPage==28)
                            && n!=lim.cells) return;
#else
                    if (e.x.size()>z.size() || n!=lim.cells) return;
#endif
                    int omitted=0;
#ifdef QR_WIDTH
                    // Flag 4 permits an additional unmarked Latin-1 run.
                    omitted=lim.full==4;
#endif
                    if (lim.words-m>lim.t-extra+lim.u-s.u-bool(common)+1+omitted) return;
#ifdef QR_EXTEND
                    if (initialPage==26) {
                        if (lim.t-extra>lim.d-d) return;
                        if (lim.words-m>lim.u-s.u-bool(common)+2+omitted) return;
                    }
#else
                    if (initialPage==26 && d==lim.d && extra!=lim.t) return;
#endif
                }
#ifdef QR_ASCII104
                if (e.byte && e.x.size()==z.size() && costly104(d,k)) return;
#endif
#ifdef QR_MIDDLE
                // Omitted initial native cells and aligned singletons
                // contribute no Kanji. The middle price uses exact k.
                if (!reverse && full128() && lim.t<=1 &&
                        (e.page<=18 || (e.page>=21 && e.page<=24)) &&
                        8*58+32*42-5*(14+lim.t-d)-4*k-12*(n==14 && lim.t)>QR_MIDDLE) return;
                if (precise && !lim.ascii) {
                    // Exact h,b,t. The unobserved cells can only increase K
                    // by one each. R and U are relaxed in opposite directions.
                    int U=lim.cells+lim.t-d;
                    int K=min(U,k+lim.cells+lim.words-n-m);
                    int R=lim.cells+lim.words-lim.u;
                    int N=2*lim.cells+lim.words+lim.t;
                    int credit=(8*N+24*R>=QR_NARROW+12 ? 12:0);
#ifdef QR_SIX
                    if (!reverse && lim.full==1 && lim.headers==104 && initialPage==29 &&
                            !lim.t && (e.page<=18 || (e.page>=21 && e.page<=24))) {
                        // All missing Hanzi cells are aligned on 29.
                        K=min(U,k);
                        if (n<lim.cells) credit=0;
                    }
#endif
                    if (8*N+32*R-5*U-4*K-credit>QR_MIDDLE) return;
                }
#endif
#if QR_REVERSE82 == 451 && QR_NARROW == 1057
                if (!reverse && j==104 && initialPage==26 &&
                        ((3<=e.page && e.page<=18) || (21<=e.page && e.page<=24))) {
                    // The full order has the known 463-bit minimum. For
                    // the lost openings use aligned contacts only (Q451.md).
                    if (precise && lim.headers==104 && lim.full==1 && !lim.ascii) return;
                    if (lost24Q() && n<=12 && e.x.size()==z.size()) return;
                }
#endif
                throw Candidate{};
            } else if (z.starts_with(e.x) && (reverse || d<lim.d)) {
#ifdef QR_SPAN35
                if (!reverse && e.dot && j+24==lim.headers && s.ascii==lim.ascii &&
                        !span35::allows(z.substr(e.x.size()),lim.d-d,lim.words-m,true)) return;
#endif
#ifdef QR_SPAN37
                if (!reverse && e.dot && j+24==lim.headers && s.ascii==lim.ascii &&
                        lim.d-d<=3 && lim.words-m<=37 &&
                        !span37::allows(span37::after,z.substr(e.x.size()),lim.words-m)) return;
#endif
                follow(z.substr(e.x.size()),{common?common:e.mask,e.page,t.mode,j,n,m,d,
                       s.u+bool(common),extra,k,marked,s.ascii});
            }
        };
        // With exactly enough left for the dot and the required exit
        // there is no room for a third page before the dot.
        auto use=[&](const auto& exact,const auto& longer) {
            for (size_t i=1;i<=min(size_t(3),r.size());i++) {
                auto it=exact.find(r.substr(0,i));
                if (it!=exact.end()) for (auto& t:it->second) extend(t);
            }
            auto it=longer.find(r);
            if (it!=longer.end()) for (auto& t:it->second) extend(t);
        };
        if (s.headers==lim.headers) {
            use(fixed[s.page],partial[s.page]);
        } else if (!s.marked && s.headers+(s.page==30?0:28)+24==lim.headers) {
            use(fixed[s.page],partial[s.page]);
            if (s.page!=30) use(fixed[30],partial[30]);
        } else use(exact,longer);
        for (int n=2;n<=min(4,lim.t-s.t+1);n++) {
#ifdef QR_EXTEND
            // A UTF-8 scalar cannot overlap itself at a nonempty
            // proper suffix. One end is a lead, the rest are trails.
            if (int(r.size())<n) break;
            string word=r.substr(0,n);
            int a=(unsigned char)(reverse?word.back():word.front());
            if (!((n==2 && a>=0xc2 && a<=0xdf) || (n==3 && a>=0xe0 && a<=0xef)
                    || (n==4 && a>=0xf0 && a<=0xf4))) continue;
            bool valid=true;
            for(int i=1;i<n;i++)
                if (((unsigned char)word[reverse?n-1-i:i]&0xc0)!=0x80) valid=false;
            if (!valid) continue;
#else
            string word;
            for (int i=0;i<n;i++) word+=r[i%r.size()];
#endif
            extend({{word,word,1u<<26,26,true,false,0,n-1},4});
        }
    }

    void search(Pattern v) {
        cache.clear();
        cache.resize(1<<20);
        initialPage=-1;
        bool separate=precise || special551(82) || lost24Q();
#ifdef QR_HANZI
        separate=separate || v.full==3 || v.full==6;
#endif
        if (separate)
            stable_sort(start.begin(),start.end(),[](const Step& a,const Step& b) {
                return a.e.page<b.e.page;
            });
        for (auto& t:start) {
            auto& e=t.e;
            int cost=e.byte ? int(e.y.size())-1:0;
            if (cost>v.t || (v.headers==100 && !e.byte)) continue;
#if defined(QR_LATE_F) && defined(QR_FULL104)
            // Through one d only the two C endings remain even
            // with exterior ASCII. See LATE_F.md.
            if (reverse && v.full==1 && v.headers==104 && v.d<=1) continue;
#ifdef QR_FORWARD_M
            if (!reverse && v.full==1 && v.headers==104 && e.page==26 &&
                    v.d<=3 && 128*v.d+v.words<423) continue;
#endif
#endif
#ifdef QR_FULL76
            // Full opening F S C with any outer ASCII, see SHORT_LABELS.md.
#ifdef QR_RETAINED76
            // RETAINED_FORWARD.md. Exterior groups can be missing.
            if (!reverse && v.headers==76 && e.page==26 && v.d<20 && v.words+2*v.d<=42)
                continue;
#endif
            if (!reverse && complete76(v) && e.page==26 && v.d<20 &&
                    ((QR_NARROW==1457 && QR_FULL76<555) ||
                     (QR_NARROW==1057 && QR_FULL76<499) ||
                     (QR_NARROW==1857 && QR_FULL76<659)))
                continue;
#endif
#ifdef QR_OPENING120
            if (!reverse && v.headers==120 && e.page!=29 && e.page!=30) continue;
#endif
#ifdef QR_LAYOUT112
            if (v.headers==112 && !e.byte) continue;
#endif
#ifdef QR_SIX
            if (!reverse && v.headers==108 && e.byte) continue;
#endif
            if (separate && initialPage!=e.page) {
                initialPage=e.page;
                cache.clear();
                cache.resize(1<<20);
            }
            State init={e.mask,e.page,t.mode,t.mode==13?28:24,
                        int(!e.byte),int(e.byte),e.d,0,cost,e.k,e.dot};
            if (e.y.starts_with(e.x)) follow(e.y.substr(e.x.size()),init);
            if (e.y.size()==e.x.size()+2 && e.y.substr(1,1)==e.x) follow(e.y.substr(2),init);
        }
    }
#ifdef QR_FULL76
    static bool complete76(Pattern v) {
#if QR_FULL76 == 550 && QR_NARROW == 1457
        // ENDPOINTS.md. Only two original native cells are possible
        // by residue mod 4. Even a 12-bit loss would give X <= 1452.
        if (v.headers==76 && !v.full && !v.ascii && v.cells==2 &&
                v.minimum==1 && v.words==39 && v.t==17 && !v.u && v.d==7 && v.k==2)
            return true;
#endif
        // A flag-zero profile with at least two required native cells
        // cannot absorb the loss of 24 bits. See SHORT_LABELS.md.
        return v.headers==76 && (v.full==2 ||
            (!v.full && !v.ascii && v.minimum>1 && (QR_FULL76-13*v.cells-76)%8==0));
    }
#endif
    void run(Pattern v) {
        lim=v;
        visits=0;
        precise=false;
#ifdef QR_ISOLATED16
        // Under the driver's pressure ceiling a single lost Hanzi
        // header cannot pay for six native words, one extra Byte
        // word and six exterior joins. See ISOLATED16.md.
        if(v.full==3 && !v.ascii){
            cout<<"Headers "<<v.headers<<" reverse "<<int(reverse)<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_OPENING120
        // All pre-dot groups belong to 29 and 30 (OPENING120.md).
        if (!reverse && v.headers==120 && v.cells+v.t<=15 && v.d<=3) {
            cout<<"Headers 120 reverse 0 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_MARK34
        // The direct S C ending needs three d. Other endings at
        // 120 still need at least one d for the terminal.
        if (!reverse && v.t+v.cells<=34 &&
                ((v.headers==92 && v.d<=3 && v.words<87) ||
                 (v.headers==120 && v.d<=1))) {
            cout<<"Headers "<<v.headers<<" reverse 0 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_HS
        // With a single excess Byte and one d, a 116-bit prefix
        // must follow ordinary Hanzi and at most one G before S.
        if (!reverse && v.headers==116 && v.t<=1 && v.cells<=24 &&
                v.words<87 && v.d<=1) {
            cout<<"Headers 116 reverse 0 visits 0"<<endl;
            return;
        }
        // See HS_PRICE.md. At 112 the sole layout ends on 29.
        // At 116 a third d permits a direct singleton exit.
#ifdef QR_SIX
        if ((reverse && (v.headers==108 || v.headers==120)) ||
                (!v.t && (v.headers==100 || v.headers==124 ||
                 (v.headers==120 && v.d<=4 && v.cells<=24)))) {
            cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_ASCII_BK
        // ASCII rotations preserve high-byte order. The H/S, B/K, S
        // prefix still cannot reach the dot with zero d.
        if (!v.t && v.headers==116 && v.cells<=24 && v.words<87 &&
                v.d==3 && v.u<=2) {
            cout<<"Headers 116 reverse "<<reverse<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_GSC
        // Forward H S C with aligned endpoints, see GSC_PRICE.md.
        if (!reverse && v.headers==80 && v.d<20 &&
                80+13*v.cells+8*v.words<649) {
            cout<<"Headers 80 reverse 0 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_CYCLIC_G
        // With at most four d and fewer than 87 words, the final
        // singleton page needs three d. See CYCLIC_G.md.
        if (!reverse && (v.headers==80 || v.headers==92) &&
                v.d<=4 && v.words<87) {
            int n=v.cells+(v.headers==92 ? v.t:0);
            if ((!v.u && n<=21) || (v.u<=1 && n<=18)) {
                cout<<"Headers "<<v.headers<<" reverse 0 visits 0"<<endl;
                return;
            }
        }
#endif
#ifdef QR_FREE_G
        // A 92-bit forward exit must be G H S C or H G S C.
        // All three d go to C, leaving none to reach the dot.
        if (!reverse && v.headers==92 && v.d<=3 && v.words<87 &&
                v.t+v.cells<=18) {
            cout<<"Headers 92 reverse 0 visits 0"<<endl;
            return;
        }
#endif
        if (!v.t && (v.headers==112 ||
                (v.headers==116 && v.cells<=24 && v.words<87 &&
                 (v.d<=2 || (v.d==3 && !v.ascii && v.u<=2))))) {
            cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_88
        if (v.headers==84 || v.headers==96 ||
                (reverse && (v.headers==80 || v.headers==92)) ||
                (!reverse && v.d<20 &&
                    (v.headers==88 || (v.headers==92 && !v.t)))) {
            cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_FULL76
        // Flag 2 comes only from a full 76-bit opening. Reverse
        // layouts require C S F in physical order. See UTF8_76.md.
        if (reverse && v.headers==76) {
            // Flag 0 can also come from omitted openings. To lose
            // any costs at least 12 bits. Check every possible original
            // cell count and the all-Byte upper bound before ruling it out.
            bool lost=!complete76(v);
            if (lost && !v.ascii && !v.full) {
                lost=false;
                for(int h=v.cells;h<=v.cells+2;h++)
                    for(int j=88;j<=112;j+=4) {
                        int data=QR_FULL76-13*h-j;
                        if(data>=0 && data%8==0 &&
                            16*h+data+24*(h+v.words)>=QR_NARROW)lost=true;
                    }
            }
            if (!lost) {
                cout<<"Headers 76 reverse 1 visits 0"<<endl;
                return;
            }
        }
#endif
#ifdef QR_FULL104
        // At most three d excludes all non-C endings by the
        // AF and 82 tests. Only FSHC can remain. See SHORT_LABELS.md.
        if (reverse && v.full==1 && v.headers==104 && !v.ascii && v.d<=3) {
            cout<<"Headers 104 reverse 1 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_TERMINAL83
        // One possible join, see ONE83.md. Count the unmarked
        // terminal and at least one UTF-8 word in addition to C.
        if (reverse && v.headers==88 &&
                ((v.d<=4 && v.u<=1 && v.words<=57) ||
                 (v.d<=5 && !v.u && v.words<=32))) {
            cout<<"Headers 88 reverse 1 visits 0"<<endl;
            return;
        }
#ifdef QR_TURN112
        // With no intermediate label after S in physical order, even
        // a strict crossing is impossible at these budgets.
        if (reverse && v.headers==88 && v.d==3 && v.u<=2) {
            cout<<"Headers 88 reverse 1 visits 0"<<endl;
            return;
        }
#endif
        // Reverse F S C and an unmarked Latin-1 word. With at most
        // four d and no joins, C alone needs at least 71 words.
        if (reverse && v.headers==88 && v.d<=4 && !v.u && v.words<=72) {
            cout<<"Headers 88 reverse 1 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_RETAINED76
        // RETAINED76.md. Includes an initial UTF-8 crossing.
        if (reverse && v.headers==76 && v.words+2*v.d<=60) {
            cout<<"Headers 76 reverse 1 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_PREFIX76
        // A reverse F S C lead contained in S needs at least 39 C
        // words. An overflow also needs enough UTF-8 words to reach it.
        // Each pair of S words costs at least one unit of growth.
        int demand=v.minimum+v.minimum/2;
        if (reverse && v.headers==76 && v.words<40 &&
                (v.t<demand+1 || v.words<26+(demand+2)/2) &&
                (v.t<demand+2 || v.words<17+(demand+3)/2)) {
            cout<<"Headers "<<v.headers<<" reverse 1 visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_DROP
        if (v.headers<100 && v.d<=2 && v.words<87) {
            cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits 0"<<endl;
            return;
        }
#endif
#ifdef QR_EXIT
        // Closing the reverse interval requires a contiguous A1 A4
        // before S in physical order. See REVERSE_GATE.md.
        if (reverse && v.headers<124 && !v.d && !v.u && !v.ascii && v.cells+v.t<=13) {
            cout<<"Headers "<<v.headers<<" reverse 1 visits 0"<<endl;
            return;
        }
#endif
        try {
            search(v);
        } catch (Candidate&) {
#ifdef QR_HIGH
            // Only the flagged families have exact Byte and excess counts.
#ifdef QR_WIDTH
            if (v.full==1 || v.full==4) {
#else
            if (v.headers==100) {
#endif
                precise=true;
                try {search(v);}
                catch (Candidate&) {throw runtime_error("Unresolved refined interval");}
                cout<<"Rechecked exact Byte counts "<<v.cells<<" "<<v.words<<" "<<v.t<<endl;
            } else
#endif
            throw runtime_error("Unresolved short interval");
        }
        cout<<"Headers "<<v.headers<<" reverse "<<reverse<<" visits "<<visits<<endl;
        vector<Entry>().swap(cache);
    }
};

#ifndef QR_CONTROL
int main(int argc, char** argv) {
    if (argc!=3) return 2;
    Tight ft(false),rt(true);
    GBStart gb;
    ByteStart forward,backward;
    string x,y;
    int a,b,k;
    Mask m;
    size_t count=0;
    while (cin>>x>>y>>a>>b>>m>>k) {
        Edge e{unhex(x),unhex(y),m,a,b==4,bool(k)};
        if (a==20 && b==4 && e.y.size()==1 && e.x.find(char(0xa4))!=string::npos
            && (e.y[0]!=char(0xa4) || e.x.find(char(0xa4))!=e.x.size()-1))
            throw runtime_error("Unexpected Shift JIS singleton");
        if (a) ft.add(e,b);
        forward.add(e);
        gb.add(e);
        reverse(e.x.begin(),e.x.end());
        reverse(e.y.begin(),e.y.end());
        rt.add(e,b);
        backward.add(e);
        ++count;
    }
    if (!cin.eof() || count!=182170) return 3;
    for (int a=3;a<=24;a++){
        gb.rings[a].build(gb.last[a]);
        gb.bounds[a][0].build(gb.last[a],128,0);
        gb.bounds[a][1].build(gb.last[a],0,128);
        gb.bounds[a][2].build(gb.last[a],128,128);
    }
#ifdef QR_PRICE
    gb.prices();
#endif
    ft.finalPage=&gb;
#ifdef QR_REVPAIR
    rt.buildReversePrices();
    ft.buildMultiPrices(gb);
#endif
#ifdef QR_ROUND
    backward.rev=true;
    ft.prefix=&forward;
    rt.prefix=&backward;
#endif
    ifstream patterns(argv[2]);
    Pattern p;
    int total=0;
    while (patterns>>p.headers>>p.cells>>p.minimum>>p.words>>p.t>>p.u>>p.d>>p.k>>p.ascii) {
#ifdef QR_WIDTH
        if (!(patterns>>p.full)) return 6;
        if (p.full==1 && p.headers!=100 && p.headers!=104) return 6;
#ifdef QR_ROUND
        if (p.full==2 && (p.headers!=76 || p.cells<1 || p.minimum!=p.cells)) return 6;
#ifdef QR_EXTEND
#ifdef QR_88
#ifdef QR_SIX
        if (p.full==6) {
            if (p.headers!=104) return 6;
        } else
#endif
        if (p.full==5) {
            if (p.headers!=88 || p.ascii || p.minimum!=p.cells) return 6;
        } else
#endif
        if (p.full<0 || p.full>4 || (p.full==4 && p.headers!=100)) return 6;
#else
        if (p.full<0 || p.full>2) return 6;
#endif
#else
        if (p.full<0 || p.full>1) return 6;
#endif
#endif
        ft.run(p);
        rt.run(p);
        ++total;
    }
    if (!patterns.eof() || !total) return 5;
    backward.rev=true;
    forward.run();
    backward.run();
    ifstream tests(argv[1]);
    int cases=0;
    Limits v;
    while (tests>>v.cells>>v.t>>v.u>>v.d>>v.k>>v.omitted>>v.tail) {
        gb.run(v);
        ++cases;
    }
    if (!tests.eof() || cases==0) return 4;
    cout<<"All GB2312 cases excluded"<<endl;
    return 0;
}

#else
// Feed the same interval checker a small alphabet known to admit
// a 100- or 104-bit header plan. The Python driver checks the provenance
// of every edge and the physical symbol separately.
int main() {
    Tight forward(false);
    Pattern p;
    if (!(cin>>p.headers>>p.cells>>p.minimum>>p.words>>p.t>>p.u>>p.d>>p.k>>p.ascii>>p.full))
        return 2;
    int page,mode,hit;
    Mask mask;
    string first,second;
    while (cin>>first>>second>>page>>mode>>mask>>hit)
        forward.add({unhex(first),unhex(second),mask,page,mode==4,bool(hit)},mode);
    if (!cin.eof() || (p.headers!=104 && p.headers!=100) || !p.full || !p.d) return 3;
    forward.precise=true;
    forward.lim=p;
    try {
        forward.search(p);
        return 4;
    } catch (Tight::Candidate&) {
        cout<<"Terminal at "<<p.cells<<" native cells in "<<forward.visits<<" visits"<<endl;
    }
    // A forward terminal in this alphabet must spend positive d.
    p.d=0;
    forward.lim=p;
    try {forward.search(p);}
    catch (Tight::Candidate&) {return 5;}
    cout<<"No terminal with zero excess"<<endl;
    return 0;
}
#endif
