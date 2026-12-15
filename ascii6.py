"""M 550, flag six with one ASCII, original row 419."""
from pathlib import Path
from expanded_prices import arithmetic,cases
from mappings import HANZI,SHARED,CODECS
from optimize import certify,solve
from cuts import proofs


def catalogue(path):
    starts=set()
    negative=set()
    latin=set()
    for line in path.read_text().splitlines():
        a,b,p,m,mask,hit=line.split()
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        p,m=int(p),int(m)
        if p==0:
            assert len(y)==1
            latin.add(y)
            if x.startswith(y) and len(x)>1:negative.add(x[1:])
        if p in (29,30):
            assert y[:1]!=b'\x83'
        if p and (m!=4 or len(y)==1):
            if any(y[i:i+len(x)]==x for i in range(len(y)-len(x))):
                starts.add((p,m))
    assert starts=={(29,13),(30,13)}
    assert negative=={b'\x83'} and b'\x83' not in latin
    print('No excess, only H and S can start. A Latin-1 lead of 83 cannot reach H or S.')


def profiles():
    allowed=[r for r in arithmetic('M',550,endpoints=True,tight=True)
             if r[:3]==(116,18,0) and r[3]<=1 and r[4]<=7 and
             r[5]<=24 and r[8]<=1 and r[10]<=7]
    assert allowed==[(116,18,0,1,d,24,1472,854+90*d,1,0,7) for d in range(8)]
    _,rows=cases('M',550,tight=True)
    affected=[i for i,r in enumerate(rows,1) if
              r[:2]==(104,18) and r[3:6]==(24,0,1) and r[8:]==(1,6)]
    assert affected==[419]
    print('Only row 419. Eight compatible profiles.')


def example():
    first=[(29,'a1b1 b1b1 a1c0 a1c0 a1b1 c0a1 a1c0 c0a1 a1ae c0c0 a1b1'),
           (4,'b7 ae a1 c0 a7'),(30,'a1a4'),(22,'a1 a1 c0 c0 88 a1 b1 d0 88 a7 a3 c2 c2 a0')]
    text=''
    raw=b''
    for p,words in first:
        for word in words.split():
            y=bytes.fromhex(word)
            if p in (29,30):
                table=HANZI if p==29 else SHARED
                c,=(s for s,v in table.items() if v==y)
            else:c=y.decode(CODECS[p])
            text+=c
            raw+=y
    assert (len(text),len(raw))==(31,43)
    for exp,price in [(False,[1064,1274,1286]),(True,[412,432,436])]:
        assert [solve(text,raw,i,exp).bits for i in range(3)]==price
        assert [c['bits'] for c in proofs(text,raw,exp)]==price
        v,plan,_=certify(text,raw,'M',exp)
        assert plan.bits==price[0]
        print('Expanded' if exp else 'Strict',price,'both readers at',v,'M')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    import sys
    catalogue(Path(sys.argv[1]))
    profiles()
    example()
