// Out-of-core version of the two searches in native_carry.cpp.
//
// The label table of each search is the least fixpoint of the same
// relaxation that the in-memory bucket search computes. Any order of
// relaxation reaches it, so this program stores the table in hash
// partitions on disk and repeats sweeps over the partitions until no
// candidate is left. Crossings and joins are then read off the final
// prices in one pass. Transitions, windows, biases and join prices
// are the functions of native_carry.cpp, included unchanged.
//
// A marked join or a long fingerprint match below the cutoff does not
// abort. The program reports the least such score instead, which gives
// the largest cutoff this run certifies.
#define main carry_main
#include "native_carry.cpp"
#undef main
#include <atomic>
#include <fcntl.h>
#include <mutex>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <thread>
#include <unistd.h>
#ifndef COVER
#error The disk search needs the history flag
#endif

namespace disk {
string dir;
int bits=6, parts=64, threads=8;
D limit_forward;

struct Map {
    int fd=-1;
    I* base=nullptr;
    size_t cap=0;
    void map(){
        if(!cap){base=nullptr;return;}
        void* p=mmap(nullptr,cap*4,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
        assert(p!=MAP_FAILED);
        base=static_cast<I*>(p);
    }
    void open(const string& path){
        fd=::open(path.c_str(),O_RDWR|O_CREAT,0644);
        assert(fd>=0);
        struct stat st;
        assert(!fstat(fd,&st));
        cap=st.st_size/4;
        map();
    }
    void resize(size_t words){
        if(base)munmap(base,cap*4);
        assert(!ftruncate(fd,off_t(words)*4));
        cap=words;
        map();
    }
    void close(){
        if(base)munmap(base,cap*4);
        base=nullptr;
        if(fd>=0)::close(fd);
        fd=-1;
    }
};

struct Meta { U words=1, count=0, slots=0; };
vector<Meta> meta;

inline int length(I tag){return (tag&0x7fffffff)>>16;}
inline I size_of(I tag){return 2+(length(tag)+1)/2;}
// Same value as Q::hash on the stored queue.
inline U hash_record(const I* t){
    I tag=t[1];
    int n=length(tag), p=(tag>>7)&511;
    const C* a=reinterpret_cast<const C*>(t+2);
    U h=p+1024;
    for(int z=0;z<n;z++)h=h*65537+a[z];
    return mix(h);
}
string name(const char* kind,int i,int parity=-1){
    string s=dir+"/"+kind+"_"+to_string(i);
    if(parity>=0)s+="_"+to_string(parity);
    return s;
}
vector<I> slurp(const string& path,bool erase){
    vector<I> data;
    int fd=::open(path.c_str(),O_RDWR);
    if(fd<0)return data;
    struct stat st;
    assert(!fstat(fd,&st) && st.st_size%4==0);
    data.resize(st.st_size/4);
    size_t done=0, total=st.st_size;
    char* p=reinterpret_cast<char*>(data.data());
    while(done<total){
        ssize_t r=read(fd,p+done,min<size_t>(total-done,1<<30));
        assert(r>0);
        done+=r;
    }
    if(erase)assert(!ftruncate(fd,0));
    ::close(fd);
    return data;
}

// Shared append-only files, one per destination partition.
struct Outbox {
    vector<int> fd;
    unique_ptr<mutex[]> lock;
    void open(const char* kind,int parity){
        fd.assign(parts,-1);
        lock.reset(new mutex[parts]);
        for(int i=0;i<parts;i++){
            fd[i]=::open(name(kind,i,parity).c_str(),O_WRONLY|O_CREAT|O_APPEND,0644);
            assert(fd[i]>=0);
        }
    }
    void put(int i,const char* p,size_t bytes){
        lock_guard<mutex> g(lock[i]);
        while(bytes){
            ssize_t w=write(fd[i],p,bytes);
            assert(w>0);
            p+=w;bytes-=w;
        }
    }
    void close(){for(int f:fd)::close(f);fd.clear();}
};
template<class T>
struct Buffers {
    Outbox* out;
    vector<vector<T>> buf;
    explicit Buffers(Outbox* o):out(o),buf(parts){}
    void flush(int i){
        if(buf[i].empty())return;
        out->put(i,reinterpret_cast<const char*>(buf[i].data()),buf[i].size()*sizeof(T));
        buf[i].clear();
    }
    void add(int i,const T* p,size_t n){
        buf[i].insert(buf[i].end(),p,p+n);
        if(buf[i].size()*sizeof(T)>=(1<<16))flush(i);
    }
    void finish(){for(int i=0;i<parts;i++)flush(i);}
};
void send(Buffers<I>& out,const Q& v,D cost){
    assert(v.n<Max && cost>=0 && cost<4294967296LL);
    I t[2+Max/2]={};
    t[0]=cost;t[1]=v.tag();
    memcpy(t+2,v.a,2*v.n);
    out.add(hash_record(t)>>(64-bits),t,size_of(t[1]));
}

struct Table {
    int id;
    bool rev;
    Map rec,slot;
    Meta& m;
    Table(int i,bool r):id(i),rev(r),m(meta[i]){
        rec.open(name(rev?"rrec":"frec",i));
        slot.open(name(rev?"rslot":"fslot",i));
        assert(slot.cap==m.slots && rec.cap>=(m.count?m.words:0));
    }
    ~Table(){rec.close();slot.close();}
    void place(I at){
        const I* t=rec.base+at;
        U mask=m.slots-1;
        U z=mix(hash_record(t)^t[1])&mask;
        while(slot.base[z])z=(z+1)&mask;
        slot.base[z]=at;
    }
    void reserve(U candidates,U words){
        if(rec.cap<m.words+words)rec.resize(max<U>(m.words+words,rec.cap+rec.cap/2+4096));
        if((m.count+candidates)*10<=7*m.slots)return;
        U want=max<U>(m.slots,1024);
        while((m.count+candidates)*10>7*want)want*=2;
        slot.close();
        string path=name(rev?"rslot":"fslot",id);
        assert(!unlink(path.c_str()));
        slot.open(path);
        slot.resize(want);
        m.slots=want;
        for(U at=1;at<m.words;at+=size_of(rec.base[at+1]))place(at);
    }
    // Returns the record offset if the price is new or lower, else zero.
    I relax(const I* t){
        I tag=t[1];
        int n=length(tag);
        U h=hash_record(t), mask=m.slots-1;
        assert(int(h>>(64-bits))==id);
        U z=mix(h^tag)&mask;
        while(I at=slot.base[z]){
            I* r=rec.base+at;
            if(r[1]==tag && !memcmp(t+2,r+2,2*n)){
                if(r[0]<=t[0])return 0;
                r[0]=t[0];
                return at;
            }
            z=(z+1)&mask;
        }
        I words=size_of(tag);
        assert(m.words+words<=rec.cap && m.words+words<(1ULL<<32));
        I at=m.words;
        memcpy(rec.base+at,t,4*words);
        m.words+=words;
        slot.base[z]=at;
        ++m.count;
        assert(m.count*10<=7*m.slots);
        return at;
    }
};

// Successors that stay inside the window, exactly as reach() selects them.
template<class Fun>
void inside(const Q& q,D price,bool rev,D limit,Fun fun){
    next(q,rev,[&](Q& v,D w){
        v.outside=q.outside || !contained(v);
        assert(w>=0);
        D cost=price+w;
        D window=limit+(rev?-1:1)*bias(v);
#ifdef GAIN_COVER
        if(!rev)window-=lower_join(v);
#endif
        if(rev){
            if(cost>=window || !possible_past(v))return;
        }else if(!possible_future(v))return;
        fun(v,cost,cost<window);
    });
}

// Remove one search's tables and queues once nothing reads them again.
void discard(bool rev){
    for(int i=0;i<parts;i++){
        for(const char* kind:{"rec","slot"})
            unlink(name((string(rev?"r":"f")+kind).c_str(),i).c_str());
        for(int parity=0;parity<2;parity++)
            unlink(name(rev?"rin":"fin",i,parity).c_str());
    }
}
struct Totals { U applied=0, changed=0, sent=0; int peak=0; };

Totals sweep(bool rev,D limit,int parity){
    Outbox out;
    out.open(rev?"rin":"fin",parity^1);
    atomic<int> turn{0};
    vector<Totals> part(threads);
    vector<thread> pool;
    for(int w=0;w<threads;w++)pool.emplace_back([&,w]{
        Buffers<I> buf(&out);
        Totals& s=part[w];
        vector<I> dirty;
        Q q;
        for(int i;(i=turn++)<parts;){
            vector<I> in=slurp(name(rev?"rin":"fin",i,parity),true);
            if(in.empty())continue;
            U count=0;
            for(size_t at=0;at<in.size();at+=size_of(in[at+1]))++count;
            Table table(i,rev);
            table.reserve(count,in.size());
            if(count*64>table.m.count){
                madvise(table.rec.base,table.rec.cap*4,MADV_WILLNEED);
                madvise(table.slot.base,table.slot.cap*4,MADV_WILLNEED);
            }
            dirty.clear();
            for(size_t at=0;at<in.size();at+=size_of(in[at+1])){
                if(I r=table.relax(in.data()+at))dirty.push_back(r);
            }
            s.applied+=count;
            sort(dirty.begin(),dirty.end());
            dirty.erase(unique(dirty.begin(),dirty.end()),dirty.end());
            s.changed+=dirty.size();
            for(I at:dirty){
                const I* t=table.rec.base+at;
                q.read(t);
                s.peak=max(s.peak,q.n);
                if(!rev)assert(q.n || q.p);
                inside(q,t[0],rev,limit,[&](const Q& v,D cost,bool keep){
                    if(keep){send(buf,v,cost);++s.sent;}
                });
            }
        }
        buf.finish();
    });
    for(auto& t:pool)t.join();
    out.close();
    Totals all;
    for(auto& s:part){
        all.applied+=s.applied;all.changed+=s.changed;all.sent+=s.sent;
        all.peak=max(all.peak,s.peak);
    }
    return all;
}

// Compute the whole table. Returns the largest queue length stored.
int closure(bool rev,D threshold,D& limit){
    limit=threshold-(rev?last_cost:0);
    assert(limit>radius && limit+radius<(1LL<<32));
    meta.assign(parts,Meta());
    discard(rev);
    Q q{};
    if(!rev){q.n=1;q.a[0]=177;q.k=start_label;}
    q.outside=!contained(q);
    {
        Outbox out;
        out.open(rev?"rin":"fin",0);
        Buffers<I> buf(&out);
        send(buf,q,0);
        buf.finish();
        out.close();
    }
    int peak=0;
    U expansions=0;
    for(int round=0;;round++){
        Totals s=sweep(rev,limit,round&1);
        peak=max(peak,s.peak);
        expansions+=s.changed;
        U labels=0;
        for(auto& m:meta)labels+=m.count;
        cerr<<(rev?"R":"F")<<" sweep "<<round<<" applied "<<s.applied<<" changed "<<s.changed
            <<" sent "<<s.sent<<" labels "<<labels<<endl;
        if(!s.sent)break;
    }
    U labels=0;
    for(auto& m:meta)labels+=m.count;
    cout<<(rev?"Reverse ":"Forward ")<<threshold<<" labels "<<labels<<" visits "<<labels
        <<" maximum lead "<<peak<<endl;
    cout<<"Expansions "<<expansions<<" in sweeps"<<endl;
    return peak;
}

// Scan one partition's records in storage order.
template<class Fun>
void records(bool rev,int i,Fun fun){
    if(!meta[i].count)return;
    Map rec;
    rec.open(name(rev?"rrec":"frec",i));
    madvise(rec.base,rec.cap*4,MADV_SEQUENTIAL);
    U seen=0;
    for(U at=1;at<meta[i].words;at+=size_of(rec.base[at+1])){fun(rec.base+at);++seen;}
    assert(seen==meta[i].count);
    rec.close();
}

U crossings(D limit){
    for(int i=0;i<parts;i++)unlink(name("cut",i,0).c_str());
    Outbox out;
    out.open("cut",0);
    atomic<int> turn{0};
    vector<vector<Contact>> found(threads);
    vector<thread> pool;
    for(int w=0;w<threads;w++)pool.emplace_back([&,w]{
        Buffers<U> buf(&out);
        Q q;
        for(int i;(i=turn++)<parts;)records(false,i,[&](const I* t){
            q.read(t);
            inside(q,t[0],false,limit,[&](const Q& v,D cost,bool keep){
                if(keep)return;
                if(v.n<=3){
                    assert(cost<(1LL<<32));
                    found[w].push_back({short_key(v),I(v.k)|(I(v.outside)<<6),I(cost)});
                }else{
                    U h=v.hash();
                    buf.add(h>>(64-bits),&h,1);
                }
            });
        });
        buf.finish();
    });
    for(auto& t:pool)t.join();
    out.close();
    for(auto& f:found)contact.insert(contact.end(),f.begin(),f.end());
    U count=contact.size();
    sort(contact.begin(),contact.end());
    auto same=[](const Contact& u,const Contact& v){return u.key==v.key && u.label==v.label;};
    contact.erase(unique(contact.begin(),contact.end(),same),contact.end());
    cout<<"Short crossings "<<count<<" retained "<<contact.size()<<endl;
    // Sort each fingerprint file and drop duplicates.
    atomic<U> total{0};
    turn=0;
    pool.clear();
    for(int w=0;w<threads;w++)pool.emplace_back([&]{
        for(int i;(i=turn++)<parts;){
            string path=name("cut",i,0);
            vector<I> raw=slurp(path,true);
            assert(raw.size()%2==0);
            U* p=reinterpret_cast<U*>(raw.data());
            size_t n=raw.size()/2;
            sort(p,p+n);
            n=unique(p,p+n)-p;
            for(size_t j=0;j<n;j++)assert(int(p[j]>>(64-bits))==i);
            int fd=::open(path.c_str(),O_WRONLY);
            assert(fd>=0);
            size_t done=0,bytes=8*n;
            while(done<bytes){
                ssize_t r=write(fd,reinterpret_cast<char*>(p)+done,min<size_t>(bytes-done,1<<30));
                assert(r>0);
                done+=r;
            }
            ::close(fd);
            total+=n;
        }
    });
    for(auto& t:pool)t.join();
    cout<<"Crossing fingerprints "<<total<<endl;
    return total;
}

struct Joins {
    U comparisons=0, covered=0, marked=0, longs=0;
    D smallest=1LL<<60, smallest_marked=1LL<<60, smallest_long=1LL<<60;
    void merge(const Joins& o){
        comparisons+=o.comparisons;covered+=o.covered;marked+=o.marked;longs+=o.longs;
        smallest=min(smallest,o.smallest);
        smallest_marked=min(smallest_marked,o.smallest_marked);
        smallest_long=min(smallest_long,o.smallest_long);
    }
};
// The comparison of check_contact, recording marked joins instead of aborting.
void compare(const Q& q,D suffix,Joins& s){
    U k=short_key(q);
    auto next=lower_bound(contact.begin(),contact.end(),Contact{k,0,0});
    int f=k&3;
    for(;next!=contact.end() && next->key==k;++next){
        I j=next->label&63;
        D rebate=q.k? weight[0][q.k]-weight[j][q.k]:0;
        D correction=L[j][f]-rebate-H[q.k][f];
        assert(correction>=0);
        D score=next->price+suffix+correction;
        ++s.comparisons;
        s.smallest=min(s.smallest,score);
        if(q.outside || next->label>>6){
            s.smallest_marked=min(s.smallest_marked,score);
            if(score<target)++s.marked;
        }else if(score<target)++s.covered;
    }
}
Joins meetings(){
    atomic<int> turn{0};
    vector<Joins> part(threads);
    vector<thread> pool;
    for(int w=0;w<threads;w++)pool.emplace_back([&,w]{
        Joins& s=part[w];
        Q q;
        for(int i;(i=turn++)<parts;){
            vector<I> raw=slurp(name("cut",i,0),false);
            const U* lo=reinterpret_cast<const U*>(raw.data());
            const U* hi=lo+raw.size()/2;
            records(true,i,[&](const I* t){
                q.read(t);
                if(q.n<=3){
                    compare(q,D(t[0])+last_cost,s);
                    return;
                }
                if(!binary_search(lo,hi,q.hash()))return;
                // A long crossing here has forward price at least its
                // window before the join correction. Either reader flag
                // may apply to the stored fingerprint.
                Q v=q;
                D low=1LL<<60;
                for(v.i=0;v.i<2;v.i++)low=min(low,bias(v));
                D score=limit_forward+low+D(t[0])+last_cost;
                ++s.longs;
                s.smallest_long=min(s.smallest_long,score);
            });
        }
    });
    for(auto& t:pool)t.join();
    Joins all;
    for(auto& s:part)all.merge(s);
    return all;
}
}

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    using namespace disk;
    const char* e;
    assert((e=getenv("QR_DISK_DIR")) && *e);
    dir=e;
    if((e=getenv("QR_DISK_BITS")))bits=atoi(e);
    if((e=getenv("QR_DISK_THREADS")))threads=atoi(e);
    assert(bits>=1 && bits<=12 && threads>=1 && threads<=64);
    parts=1<<bits;
    rlimit files{8192,8192};
    setrlimit(RLIMIT_NOFILE,&files);
#ifdef GAIN_COVER
    assert(argc==5 && string(argv[4])=="joins");
    cout<<"Mark any lead above three"<<endl;
#else
    assert(argc==6 && string(argv[4])=="joins");
    load_candidate(argv[5]);
#endif
    joins=true;
    load_bias(argv[3]);
    int count;
    cin>>start_label>>last_cost>>count;
    assert(count==113 && start_label>0 && start_label<K);
    while(count--){int n;cin>>n;dual[n]=true;}
    for(int k=0;k<K;k++){
        for(int t=0;t<4;t++)cin>>L[k][t]>>H[k][t];
        for(int j=1;j<K;j++)cin>>update_label[k][j]>>weight[k][j];
    }
    Rule a; C p,c,r,x,y;
    count=0;
    while(cin>>p>>c>>r>>x>>y>>a.k>>a.cflag){
        ++count;
        for(int&d:a.delta)cin>>d;
        assert(cin && p<369 && r<369 && a.k>0 && a.k<K && a.cflag<=2);
        a.p=r;a.x=x;a.y=y;rules[0][key(p,c)].push_back(a);
        a.p=p;a.x=c;a.y=0;rules[1][key(r,x,y)].push_back(a);
    }
    assert(cin.eof() && count==128960);
    target=(stoll(argv[1])+stoll(argv[2]))*PRICE_SCALE;
    D right=stoll(argv[2])*PRICE_SCALE;
#ifdef TRIM_RIGHT
    static_assert(TRIM_RIGHT>0 && TRIM_RIGHT<PRICE_SCALE);
    target-=TRIM_RIGHT;
    right-=TRIM_RIGHT;
#endif
#ifdef GAIN_COVER
    prepare_outgoing();
#endif
    D limit;
    closure(false,stoll(argv[1])*PRICE_SCALE,limit);
    limit_forward=limit;
    crossings(limit);
    discard(false);
    closure(true,right,limit);
    Joins s=meetings();
    discard(true);
    for(int i=0;i<parts;i++)unlink(name("cut",i,0).c_str());
    cout<<"Short comparisons "<<s.comparisons;
    if(s.comparisons)cout<<" minimum "<<s.smallest<<" threshold "<<target;
    cout<<endl;
    cout<<"Cheaper joins covered "<<s.covered<<endl;
    cout<<"Marked joins below threshold "<<s.marked;
    if(s.smallest_marked<(1LL<<60))cout<<" least marked score "<<s.smallest_marked;
    cout<<endl;
    cout<<"Long matches "<<s.longs;
    if(s.longs)cout<<" least score bound "<<s.smallest_long;
    cout<<endl;
    D certified=min(target,min(s.smallest_marked,s.smallest_long));
    cout<<"Certified strict cutoff "<<certified<<endl;
}
