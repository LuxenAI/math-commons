// Recover every bridge at equality from the compressed queue layers.
#include "core_four.cpp"
#include <set>

namespace {
using Arc = void (*)(U32,U32,U32,U32,U32,U32,U32);
using Point = std::pair<U32,Queue>;
Arc report;

struct Trace : Cubes {
    using Cubes::Cubes;
    std::set<Point> tips[2];
    std::vector<Rows> history[2];
    int total=0;

    // Both products are in search order, so reverse the second one.
    // Add all concrete intersections, including multiple common letters.
    template<class F>
    void matches(Queue a,Queue b,int n,F send) {
        Queue q{};
        auto visit=[&](auto&& self,int j)->void {
            if(j==n){send(q);return;}
            const auto& u=sets[a[j]];
            const auto& v=sets[b[n-1-j]];
            for(U16 c:u)if(std::binary_search(v.begin(),v.end(),c)){
                q[j]=one(c);
                self(self,j+1);
            }
        };
        visit(visit,0);
    }

    U64 letters(const Point& state) const {
        U64 x=0;
        for(int j=0;j<int(state.first&7);j++){
            const auto& v=sets[state.second[j]];
            assert(v.size()==1);
            x|=U64(v[0])<<(16*j);
        }
        return x;
    }

    void edge(int d,const Point& from,const Point& to) const {
        U64 a=letters(from), b=letters(to);
        report(d,g.codes[from.first>>4],U32(a),U32(a>>32),
                 g.codes[to.first>>4],U32(b),U32(b>>32));
    }

    void trace(bool back) {
        auto& h=history[back];
        auto& live=tips[back];
        for(int d=int(h.size());d>=1;--d) {
            std::set<Point> next;
            const auto& prior=h.back();
            for(const auto& v:live) {
                U32 n=v.first&7;
                Rows pivot;
                Queue w=v.second;
                // Concrete states are always in forward order. Reverse
                // for an inverse move on the forward half.
                if(!back)std::reverse(w.begin(),w.begin()+n);
                pivot[v.first].push_back(w);
                auto choices=step(pivot,!back);
                bool hit=false;
                for(const auto& [k,row]:choices) {
                    int m=k&7;
                    // Undo the peak flag by trying each old value.
                    for(auto z:{k&~8u,k|8u}){
                        if(bool(v.first&8)!=bool((z&8)||n==4))continue;
                        auto it=prior.find(z);
                        if(it==prior.end())continue;
                        for(auto a:row)for(auto b:it->second)if(compatible(a,b,m)){
                            matches(a,b,m,[&](Queue q){
                                if(!back)std::reverse(q.begin(),q.begin()+m);
                                Point u{z,q};
                                next.insert(u);
                                hit=true;
                                if(back)edge(total-d,v,u);
                                else edge(d-1,u,v);
                            });
                        }
                    }
                }
                assert(hit);
            }
            live.swap(next);
            h.pop_back();
        }
    }
};
}

extern "C" void callback(Arc f) { report=f; }

extern "C" int all_cuts(int l,int r,int cap,int approach,Supply f,
                         const U32* data,int count,U32* out) {
    assert((l==37 || l==41) && r==35 && cap==4 && !approach && report);
    Trace x(f,data,count,cap);
    x.total=l+r;
    auto back=x.explore(true,r,false,nullptr,&x.history[1]);
    x.clean();
    auto front=x.explore(false,l,false,nullptr,&x.history[0]);
    x.clean();
    x.on_contact=[&](U32 k,Queue a,U32 h,Queue b){
        x.matches(a,b,k&7,[&](Queue q){
            x.tips[0].emplace(k,q);
            x.tips[1].emplace(h,q);
        });
    };
    x.join(front,back);
    if(l==37){
        assert(x.tips[0].size()==1 && x.tips[1].size()==1);
        const auto& a=*x.tips[0].begin();
        const auto& b=*x.tips[1].begin();
        assert(a.first==11 && b.first==3 && a.second==b.second);
        assert(x.letters(a)==0x60df201896efULL);
    }else{
        assert(x.tips[0].size()==36 && x.tips[1].size()==36);
    }
    front.clear();
    back.clear();
    x.trace(false);
    x.clean();
    x.trace(true);
    *out=U32(x.tips[0].size()+x.tips[1].size());
    return x.total;
}
