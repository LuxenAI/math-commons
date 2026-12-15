// The generated include contains the checked Q traversal before its main,
// with only the two capacity constants and the Hanzi array length changed.
#include "forward_m.inc"

int main(int argc,char**argv){
    assert(argc==8);
    static_assert(X==1457 && Z==1728 && H==35);
    Y=stoi(argv[1]);
    int biggest=stoi(argv[2]);
    order=stoi(argv[5]);
    assert(USGC<=order && order<=UGSC);
    assert((Y==553 && biggest==(order==MORE?14:24)) ||
           (Y==554 && biggest==2 && order==USGC));
    if(order==MORE)Y-=28;
    string ceilings=argv[6];
    istringstream combined(argv[7]);
    assert(ceilings.size()==17);
    for(int m=9;m<=25;m++){
        emax[m]=ceilings[m-9]-'0';
        combined>>eplus[m];
        assert(0<=emax[m] && emax[m]<=9);
        assert(combined && eplus[m]>=emax[m] && eplus[m]<2*m);
    }
    pairs.load(argv[3]);
    read();
    uIndex.index();gIndex.index();sIndex.index();
    readpot(argv[4]);
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    controls();
    gu.add(U);gs.add(S);
    if(order!=USGC)gs.add(G);
    plan(biggest);

    // Split expensive U G S C tails at the first crossing of 17 U
    // bytes. This only forgoes merging equivalent states across parts.
    int parts=order==UGSC?6:1;
    for(int part=0;part<parts;part++){
        cout<<"Partition "<<part+1<<" of "<<parts<<endl;
        Layer work[bmax+1][bmax/2+1];
        work[0][0][{"",0,0,0,0}]=0;
        for(int b=0;b<=biggest;b++)for(int s=(b+3)/4;s<=b/2;s++){
            auto &cur=work[b][s];
            if(cur.empty())continue;
            B=b;
            if((b || order!=USGC) && (b>=17 || part==0))check(cur,s);
            if(b+2<=biggest)while(!cur.empty()){
                auto node=cur.extract(cur.begin());
                const auto&k=node.key();
                int z=node.mapped();
                if(b)assert(!k.q.empty() && k.q.size()<=size_t(b-s));
                auto take=[&](const Edge &e){
                    int u=b+int(e.y.size());
                    assert(e.x.size()<=3 && 2<=e.y.size() && e.y.size()<=3);
                    if(parts>1 && b<17 && u>=17){
                        // Do not allocate successors assigned to another part.
                        string joined=k.q+e.y;
                        if(!joined.starts_with(e.x))return;
                        string q=joined.substr(e.x.size());
                        unsigned digest=0;
                        for(Byte c:q)digest=(digest*257u)^c;
                        if(int(digest%unsigned(parts))!=part)return;
                    }
                    if(u<=biggest)put(work[u][s+1],k,z,e,0,false,u,s+1);
                };
                // An unlisted UTF-8 identity could only rotate a whole
                // previously emitted word. Such a word is already listed.
                if(!b)for(auto &row:U)for(auto &e:row)take(e);
                else uIndex.visit(k.q,take);
            }
            Layer().swap(cur);
        }
    }
}
