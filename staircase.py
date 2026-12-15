"""Sharp saving bounds for every narrow-width ceiling from 353 upward.

See STAIRCASE.md. The infinite part uses fixed width prices with count
limits relaxed. A fitting narrow symbol never overflows a count field.
"""
from pathlib import Path
from bound352 import write_index
from cases import cycle
from cuts import words,proofs
from frontier import maximum
from larger import build,solve,TMP
from midpoints import BASE,ROWS
from optimize import certify,capacity,solve as optimize
from projection import floor


def step_upper(t):
    if t<353:
        raise ValueError
    if t<369:
        return (max(x for y,x in BASE.items() if y<=t),
                max(x-y for y,x in BASE.items() if y<=t))
    n=(t-113)//8
    return 32*n-8,24*n-121


def small(terms):
    """Close the last sixteen budgets before the periodic formula."""
    assert len(terms)==29
    for t in range(353,369):
        a,d=step_upper(t)
        assert 4*t-a<=504 and 3*t-d<=504
        assert maximum(t)<=d and t+maximum(t)<=a
        for direction,p,g,first,last,end,start in terms:
            assert direction==start==end==1 and first==last==4 and 3*p-g>=472
            if p>t:
                continue
            # At most 31 score remains. Any extra header already costs
            # 48. Only continuation bytes are possible. If there is a
            # multibyte unit its extra overhead may be paid only once.
            for b in range((t-p)//8+1):
                for count in range(b+1):
                    # b raw bytes with count non-ASCII words. ASCII gets
                    # no declaration. Each extra byte costs 24 score.
                    if 3*p-g+24*(b-count)>503:
                        continue
                    u=8*b+24*count
                    if b==count and count>1:
                        # No leading page permits these singletons.
                        # All continue the same trailing assignment.
                        u=8*b+24
                    assert p+g+u<=a and g+u-8*b<=d,(t,p,g,b,count)
    print('Sharp pre-period prices and savings through 368')


def infinite(terms):
    assert terms and {3*p-g for _,p,g,*_ in terms}=={460,472,484}
    for direction,p,g,first,last,end,start in terms:
        assert direction==start==end==1 and first==last==4
        score=3*p-g
        if p>=369:
            assert p%8==1 and score>=460
            continue
        if p%8==1:
            continue  # Any affordable additions keep the same residue.
        assert score==472 and p<=342
        # No further header or even a second byte per scalar is affordable
        # with 15 units of score to spare. The trailing page copies at once.
        assert p+8<369 and g+24<647 and p+g+32<1016
    # At and after the first step, even the relaxed copying bound lies
    # below the targets. It grows by at most 3/5 of the ceiling in gain.
    for t in range(369,377):
        x,d=step_upper(t)
        assert max(4*t-x,3*t-d)<=488
        assert 5*d>=3*t and 5*x>=8*t
        assert step_upper(t+8)==(x+32,d+24)
    print('Positive intervals beyond 368 end in residue 1 modulo 8')
    print('All long ceilings proved by steps of 8 in Y and 32 in X')


def declared(s,raw,initial,excess=2,wide=False):
    # A base spelling of the cycle must start declared. The implicit
    # options for U+0637 and then U+00B7 fail the raw prefix.
    row={(0,initial,4 if initial else 0):0}
    for i,c in enumerate(s):
        nxt={}
        for (p,e,m),v in row.items():
            for word,offers in words(c,False,0).items():
                q=p+len(word)
                if q>i+1+excess or not raw.startswith(word,p):
                    continue
                for a,b in offers:
                    if not a:
                        continue
                    data=8*len(word) if b==4 else 13
                    head=({4:20,8:16,13:20} if wide else {4:12,8:12,13:16})[b]
                    price=v+data+12*(e!=a)+head*(e!=a or m!=b)
                    k=(q,a,b)
                    nxt[k]=min(nxt.get(k,10**9),price)
        row=nxt
    return row


def induction():
    start=cycle(32)
    prefix=start[0][:10]
    block='ˇŠˇĐ'
    b=bytes.fromhex('b7d0b7a9')
    tip=b[:2]
    assert prefix.startswith('ط·')
    assert not any(start[1].startswith(x) for x in words('ط',False,3))
    assert list(words('ط',False,26))==[bytes.fromhex('d8b7')]
    assert not any(start[1][2:].startswith(x) for x in words('·',False,26))
    head=declared(prefix,start[1][:10]+tip,0)
    repeat=declared(block,b+tip,12)
    assert head=={(10,12,4):296} and repeat=={(4,12,4):128},(head,repeat)
    for r in range(4):
        t,raw=cycle(32+r)
        tail=t[10:]
        assert raw[10:12]==tip and raw[:10]==start[1][:10]
        assert cycle(36+r)==(prefix+block+tail,raw[:10]+b+raw[10:])
        path=declared(tail,raw[10:],12)
        price=min(v for k,v in path.items() if k[0]==len(raw)-10)
        assert 296+price==32*(32+r)-8
        for n in (32+r,36+r):
            case=cycle(n)
            plan=optimize(*case,0,True)
            assert plan.bits==8*n+113
            assert [(a,m) for a,m,_ in plan.segments]==[(26,4),(30,13),(6,4),(22,4)]
    print('Four tail classes and 128-bit base repetition verified')


def examples():
    dest=Path('out/staircase')
    dest.mkdir(parents=True,exist_ok=True)
    assert dict((p,x) for p,x,_,_ in ROWS)==BASE
    for p,x,text,h in ROWS:
        if p>369:
            continue
        raw=bytes.fromhex(h)
        assert floor(text,raw,0)==p
        for flag in (False,True):
            v,plan,png=certify(text,raw,'M',flag)
            assert plan.bits==(p if flag else x)==next(proofs(text,raw,flag))['bits']
            (dest/f'{p}-{"expanded" if flag else "base"}.png').write_bytes(png)
    # At these two L witnesses even the base price fits at narrow widths.
    for n in (32,58):
        text,raw=cycle(n)
        for flag in (False,True):
            v,plan,png=certify(text,raw,'L',flag)
            assert plan.bits==(8*n+113 if flag else 32*n-8)
            (dest/f'cycle-{n}-{"expanded" if flag else "base"}.png').write_bytes(png)
            print('L',n,v,plan.bits)
    assert capacity(9,'L')==1856


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    induction()
    build()
    index=TMP/'tails.txt'
    write_index(index)
    small(solve(368,503,index))
    infinite(solve('fold',487,index))
    examples()
