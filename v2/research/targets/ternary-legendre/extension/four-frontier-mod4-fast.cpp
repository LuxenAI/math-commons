// Enumerate the very same paths as four-frontier-mod4.cpp in short consecutive blocks.
#define main straight_mod4_main
#include "four-frontier-mod4.cpp"
#undef main

namespace mod4 {
struct Block {
    struct Choice {
        Vec remainder;
        Vec value;
        U zero=0, one=0;
    };
    struct Bucket {
        unsigned begin=0,end=0,nodes=0;
    };
    int offset,width;
    unsigned mask;
    std::vector<Choice> entries;
    std::vector<Bucket> buckets;

    unsigned key(Vec v) const {
        return (unsigned(v.lo>>offset)&mask) | ((unsigned(v.hi>>offset)&mask)<<width);
    }

    Block(const System& s,const Arm& arm,size_t start,size_t stop) {
        if(stop<=start || stop>arm.site.size())throw std::logic_error("invalid block extent");
        offset=start ? count(arm.cutoff[start-1]) : 0;
        width=count(arm.cutoff[stop-1])-offset;
        if(width<0 || width>7)throw std::logic_error("invalid block width");
        mask=(1u<<width)-1;
        buckets.resize(1u<<(2*width));
        // Counts after each partial assignment reconstruct the exact unblocked node counter.
        std::vector<std::vector<unsigned>> partial(stop-start);
        std::vector<unsigned> active;
        for(size_t i=start;i<stop;i++){
            int w=count(arm.cutoff[i])-offset;
            auto m=(1u<<w)-1;
            active.push_back(m|(m<<width));
            partial[i-start].resize(buckets.size());
        }
        std::vector<Choice> temp;
        // Later sites vanish on all earlier characters. Thus a block matches
        // its final cutoff iff it also matches every cutoff inside the block.
        auto expand=[&](auto&& self,size_t j,Choice a)->void {
            if(j!=start)++partial[j-start-1][key(-a.remainder)&active[j-start-1]];
            if(j==stop){
                temp.push_back(a);
                ++buckets[key(-a.remainder)].end;
                return;
            }
            int i=arm.site[j];
            for(int d=0;d<3;d++)
                self(self,j+1,{a.remainder+arm.residue[i][d],a.value+s.col[i][d],
                              a.zero|(d==0?bit(i):0),a.one|(d==1?bit(i):0)});
        };
        expand(expand,start,{});
        unsigned cursor=0;
        for(unsigned j=0;j<buckets.size();j++){
            auto &b=buckets[j];
            b.begin=cursor;cursor+=b.end;b.end=b.begin;
            for(size_t i=0;i<partial.size();i++) b.nodes+=partial[i][j&active[i]];
        }
        entries.resize(temp.size());
        for(auto &a:temp)entries[buckets[key(-a.remainder)].end++]=a;
    }
};

struct BlockSearch:Search {
    std::vector<Block> blocks[2];
    explicit BlockSearch(System &sys):Search(sys){}
    void pack(int side) {
        const auto &arm=arms[side];
        for(size_t begin=0;begin<arm.site.size();){
            const int offset=begin?count(arm.cutoff[begin-1]):0;
            size_t end=begin;
            while(end<arm.site.size() && end<begin+8 && count(arm.cutoff[end])-offset<=7)++end;
            if(end==begin)throw std::logic_error("oversize increment");
            blocks[side].emplace_back(s,arm,begin,end);
            begin=end;
        }
    }
    template<int side>void visit(size_t i,Vec want,Vec total,U zero,U one){
        auto &arm=arms[side];
        if(i==blocks[side].size()){
            // Reuse the original leaf and collision checks. walk counts the
            // leaf itself, already included by the final bucket (or root).
            --arm.nodes;
            walk<side>(arm.site.size(),want,total,zero,one);
            return;
        }
        auto &b=blocks[side][i];
        const auto &row=b.buckets[b.key(want)];
        arm.nodes+=row.nodes;
        for(unsigned j=row.begin;j<row.end;j++){
            const auto &v=b.entries[j];
            visit<side>(i+1,want+v.remainder,total+v.value,zero|v.zero,one|v.one);
        }
    }
    void solve(U a) {
        mask=a;
        if(s.basis(s.free).contains(s.target)){
            arms[0]=prepare(a);arms[1]=prepare(s.free^a);
            size_t length=1;double size=std::min(double(cap),std::max(1024.,1.5*layout(a).left));
            while(length<size)length*=2;
            heads.resize(length);entries.reserve(size_t(size));
            pack(0);pack(1);
            arms[0].nodes=arms[1].nodes=1;
            visit<0>(0,arms[0].initial,{},0,0);
            visit<1>(0,arms[1].initial,{},0,0);
        }
        std::cout<<"complete "<<s.p<<" "<<s.original.pattern<<" "<<s.original.phases<<" "<<mask<<" "<<full
                 <<" "<<arms[0].nodes<<" "<<arms[1].nodes<<" "<<arms[0].leaves<<" "<<arms[1].leaves
                 <<" "<<joins<<" "<<balanced<<" "<<hits<<"\n";
    }
};
}
#ifndef FOUR_FRONTIER_MOD4_FAST_LIBRARY
int main(int argc,char**argv){
    try{
        if(argc<5)throw std::invalid_argument("length shape phases MASK [site=digit ...]");
        int p=number(argv[1]);Solver solver(p,argv[2],argv[3],p/4,true);
        U mask;std::string arg=argv[4];auto r=std::from_chars(arg.data(),arg.data()+arg.size(),mask);
        if(r.ec!=std::errc() || r.ptr!=arg.data()+arg.size())throw std::invalid_argument("invalid mask");
        for(int i=5;i<argc;i++){
            std::string pin=argv[i];auto split=pin.find('=');
            if(split==std::string::npos)throw std::invalid_argument("missing pin value");
            int j=number(pin.substr(0,split).c_str()),d=number(pin.substr(split+1).c_str());
            if(j<0 || j>=p || d<0 || d>2 || solver.xfixed[j]>=0)throw std::invalid_argument("invalid pin");
            solver.xfixed[j]=solver.yfixed[j]=d;
        }
        mod4::System s(solver);mod4::BlockSearch engine(s);
        if(mask&~s.free)throw std::invalid_argument("mask contains an edit");
        engine.solve(mask);
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
    return 0;
}
#endif
