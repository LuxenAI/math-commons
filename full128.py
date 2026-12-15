"""Replay the 128-bit M550 rows. See FULL128.md."""
from pathlib import Path
from expanded_prices import arithmetic, cases


def check_counts():
    profiles=list(arithmetic('M',550,endpoints=True,tight=True))
    assert len(profiles)==42573 and max(r[0] for r in profiles)==136
    # A 128-bit retained interval has no room for a lost opening.
    tests,rows=cases('M',550,tight=True)
    assert len(rows)==4568 and len(tests)==458
    guarded=[(i,r) for i,r in enumerate(rows,1) if
             r[:2]==(128,14) and r[3]+r[4]==30 and r[4]+r[5]==2 and r[8:]==(0,0)]
    assert [i for i,r in guarded]==[5,8,12]
    for i,(price,h,n,B,T,U,D,K,a,flag) in guarded:
        compatible=[row for row in profiles
                    if row[:2]==(price,h) and row[2]<=T and row[3]<=U and
                    row[4]<=D and row[5]<=B and row[8]<=a and row[10]<=K]
        assert compatible==[(128,14,T,U,d,B,1472,1442+90*U+90*d,0,0,K)
                            for d in range(D+1)]
        print('Row',i,'compatible profiles',len(compatible),'(b,t,u)',(B,T,U))
    assert 8*58+12*44+16==1008<1457
    print('J max 136, only rows 5, 8, 12 use the endpoint test')


def check_rules(path):
    before=[0,0]
    after=[0,0]
    first=set()
    pages=set()
    hanzi=set()
    shared=set()
    for row in path.read_text().splitlines():
        a,b,p,m,mask,hit=row.split()
        p,m,mask=int(p),int(m),int(mask)
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        if p and (p<=18 or 21<=p<=24):
            pages.add(p)
            assert m==4 and len(y)==1
        if m==4 and p in (26,28,29):assert len(y)>1
        for rev in (0,1):
            if not rev and not p: continue
            if rev: x,y=x[::-1],y[::-1]
            for i in range(1,len(x)):
                before[rev]+=1
                size=min(len(x)-i,len(y))
                q=x[:i]
                overlap=x[i:i+size]==y[:size]
                assert overlap==(x.startswith(q+y) or (q+y).startswith(x))
                after[rev]+=overlap
            if not rev and any(y[i:i+len(x)]==x for i in range(len(y)-len(x))):
                first.add((p,m))
                if m==4: assert len(y)>1
            if not rev and m==13:
                assert len(y)==2 and len(x)<=3
                if x==y: assert mask&(1<<29) and not mask&(1<<20)
                assert p in (29,30)
                (hanzi if p==29 else shared).add((x,y))
    assert pages==(set(range(3,19))-{14})|set(range(21,25))
    assert before==[236348,236477] and after==[1410,1116]
    assert first=={(26,4),(28,4),(29,4),(29,13),(30,13)}
    print('Partial rule entries',before,'to',after)
    assert {x[2:] for x,y in hanzi if x.startswith(y) and x!=y}=={b'\x82'}
    assert all(y[:1]!=b'\x82' for x,y in hanzi)
    assert {y[1:] for x,y in hanzi if y.startswith(x) and x!=y}=={b'\xa6',b'\xae',b'\xb1'}
    incoming={x[:-2] for x,y in hanzi if x.endswith(y) and x!=y}
    seen=set()
    while incoming:
        q=incoming.pop()
        if q in seen:continue
        seen.add(q)
        incoming.update((x+q)[:-2] for x,y in hanzi if len(x+q)>2 and (x+q).endswith(y))
    assert seen=={b'\xe4',b'\xd1'}
    assert all(not x.startswith(y) or x==y for x,y in shared)
    assert {y[1:] for x,y in shared if y.startswith(x) and x!=y}=={b'\xae',b'\xb1'}
    assert all(x[0] not in (174,177) for x,y in shared)
    print('Initial H and S omitted native words align and have page 29')


def check_contact(out=None):
    from cuts import proofs
    from mappings import CODECS, HANZI, SHARED
    from optimize import solve,certify
    first=[
        (29,'a1b1 b1b1 a1c0 a1c0 a1b1 c0a1 a1c0 c0a1 a1a6'),
        (6,'c0 a1 a1 b7 a1'),
        (30,'a1a1 a1a4 a1a1'),
        (15,'c0 a1 ce a1 b1 a1'),
        (22,'ce a7 a1 de c0 ee c0 fe c0 a2 c0 92 d0 92 c2 c2 a0')]
    second=[
        (29,'a1b1 b1b1 a1c0 a1c0 a1b1 c0a1 a1c0 c0a1 a1b1 c0c0'),
        (6,'a1 a7 a1 c0 a8 a1 a1 a6 b7 b7'),
        (30,'a1a4'),
        (21,'a1 a5 80 a1 84'),
        (22,'88 a1 f6 a1 b3 a1 c3 a1 d3 b1 c1 c1 d1 9f')]
    third=[
        (26,'d8b7'),
        (30,'a1a4 a1b1'),
        (22,'aa'),
        (29,'a1b1 b1aa a1b1 b1b1 a1c1 a1b1 a1c0 b1a1 b1a1 a1c0 a1c0 a1c0'),
        (15,'a1 a1 b1 a1 c2 b1 a1 a1 c0 b1 a1 b1 b1 a1 b1 a1 a1 c0 c0 c2 c2 a0')]
    fourth=[
        (29,'a1b1 b1b1 a1c0 a1c0 a1b1 c0a1 a1c0 c0a1 a1a6 c0c0 a1b1 a1a6'),
        (6,'c0 a1 a7 b7 c0 a8 b7 a1 a6'),
        (30,'a1a4'),
        (21,'a1 a5 80 a1 84'),
        (22,'88 a1 f6 a1 b3 a1 c3 a1 d3 a1 e3 b0 c0 c0 d0 8f')]
    for parts,count,size,price in [(first,40,52,[[1376,1656,1672],[508,536,540]]),
                                   (second,40,51,[[1341,1612,1628],[503,531,535]]),
                                   (third,38,53,[[1312,1548,1572],[510,538,542]]),
                                   (fourth,43,56,[[1429,1701,1723],[537,565,569]])]:
        text=''
        raw=b''
        for p,words in parts:
            for word in words.split():
                spelling=bytes.fromhex(word)
                if p in (29,30):
                    table=HANZI if p==29 else SHARED
                    c,=(c for c,v in table.items() if v==spelling)
                else:
                    c=spelling.decode(CODECS[p])
                text+=c
                raw+=spelling
        assert len(text)==count and len(raw)==size
        for expanded,expected in zip([False,True],price):
            assert [solve(text,raw,i,expanded).bits for i in range(3)]==expected
            assert [cert['bits'] for cert in proofs(text,raw,expanded)]==expected
            version,plan,png=certify(text,raw,'M',expanded)
            assert plan.bits==expected[0]
            print('Expanded' if expanded else 'Strict','solve and cuts',expected,'both readers',version,'M')


    # Attain the rejected middle price by one more initial Hanzi cell.
    text='我'+text
    raw=HANZI['我']+raw
    for expanded,v,expected in [(False,11,[1469,1744,1768]),(True,5,[550,578,582])]:
        assert [solve(text,raw,i,expanded).bits for i in range(3)]==expected
        assert [cert['bits'] for cert in proofs(text,raw,expanded)]==expected
        version,plan,png=certify(text,raw,'M',expanded)
        assert (version,plan.bits)==(v,expected[int(v>=10)])
        name='expanded' if expanded else 'strict'
        if out is not None:(out/(name+'.png')).write_bytes(png)
        print('Completed',name,'version',version,'bits',plan.bits,'M, both readers')
    return text[1:],raw[2:]


def check_cache():
    tests=0
    for U in range(3):
        T=2-U
        for n in range(15):
            for e in range(T+1):
                for earlier_e in range(e+1):
                    if bool(e)!=bool(earlier_e):continue
                    for v in range(U+1):
                        for earlier_v in range(v+1):
                            for add_n in range(15-n):
                                for add_e in range(T-e+1):
                                    for add_v in range(U-v+1):
                                        if T and not (e+add_e):continue
                                        if 14-n-add_n>U-v-add_v+1:continue
                                        assert not T or earlier_e+add_e
                                        assert 14-n-add_n<=U-earlier_v-add_v+1
                                        tests+=1
    print(tests,'dominating endpoint budgets checked')
    def price(T,n,d,k):
        return 8*58+32*42-5*(14+T-d)-4*k-12*(n==14)
    assert price(1,14,3,0)==1736
    assert price(0,13,2,1)==1744
    tests=0
    for T in (0,1):
        for n in range(15):
            for d in range(3+T):
                for earlier_d in range(d+1):
                    for k in range(8-T):
                        assert price(T,n,earlier_d,k)<=price(T,n,d,k)
                        tests+=1
    print(tests,'middle-price comparisons checked')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    import sys
    check_counts()
    check_rules(Path(sys.argv[1]))
    check_cache()
    out=Path("out/full128")
    out.mkdir(parents=True,exist_ok=True)
    check_contact(out)
