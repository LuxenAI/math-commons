"""Physical witnesses for PULSE_FINISH.md."""
from pathlib import Path

from cuts import proofs
from emit import render, stream
from five_versions import sample
from optimize import band_of, capacity, certify, offers, solve
from paired import declared, first, js_options
from projection import js, units
from pulse import BODY
from queue_cost import read
from transfer_floor import window
from tuned import HEAD, TAIL

OUT = Path('out/pulse-finish')
ROWS = (('L',34,39,25,21624,9996),('M',27,40,26,17729,8439),
        ('Q',14,37,25,10844,5680),('H',9,37,26,8438,4722))
SHORT = ('·⊥”¤￥”↑膏§∥詮∫♂酆臧■舫媛←舫娟∩舫樽℃陟愚⊥陟大￥蠑偏蠑ぇ蠑之蠑裂蠑蹊蠑琰蠑梧弌星邯漯崖豈比亥',
         bytes.fromhex('a1a4a1cda1b1a1e8818fa1b1a1fcb8e0a1eca1ce914681e7a1e1dbbaeab0a1f6afe9e6c2'
                       'a1fbafe9beeaa1c9f4b3e9d7a1e6d446d3dea1cde8a091e5818ff4c6c6abf4c6a4a7f4c6'
                       'd6aef4c6c1d1f4c6e6fce5bce7fce5bc8ce6989f90afbaaae4f0d1c2e6af94e4baa5'))


def pieces(level):
    t,r = HEAD[0][1:],HEAD[1][1:]
    u,v = TAIL
    if level in 'LM':
        t,r = t[:5]+'琥'+t[6:],r[:8]+bytes.fromhex('e7fa')+r[10:]
    if level=='Q':
        t,r = t[:7]+'每'+t[7:],r[:14]+bytes.fromhex('a843')+r[14:]
    if level in 'LQ':
        u,v = u[:52]+'漯'+u[52:],v[:103]+bytes.fromhex('baaa')+v[103:]
    if level=='M':
        v = v[:89]+bytes.fromhex('e5bc')+v[91:]
    if level=='H':
        u = '·⊥·￥·＄·←·∩”¤℃”↑℃§∥⊥∫∥⊥臧♂￥媛■膏娟■詮樽←酆愚∩舫大℃陟大⊥'+u[31:]
        v = bytes.fromhex('a1a4a1cda1a4a3a4a1a4a1e7a1a4a1fba1a4a1c9a1b1a1e8a24aa1b1a1fca1e6a1eca1fca1e6'
                          '81e7a1cea1cdeab0a1e1818fe6c2a1bdb8e0beeaa1f69146e9d7a1fbdbbad3dea1c9f4b3a46a'
                          'a1e6d446a46aa1cd')+v[63:]
    return (t,r),BODY,(u,v)


def membership(head,n,tail,plan):
    """Check each scalar, queue and label of the proposed plan."""
    t,r = sample((head,BODY,tail),n)
    assert len(tail[0])<=68 and b''.join(w for e,m,w in plan.segments)==r
    i,q,p,prev = 0,'',b'',None
    last = len(t)-len(tail[0])
    for e,m,w in plan.segments:
        assert not p or e==prev
        while w:
            c = t[i]
            byte,other = js_options(c)
            x = byte[e] if m==4 else dict(other)[m]
            assert w.startswith(x) and any(a>0 for a,b in offers(c,True)[x])
            if len(head[0])<=i<last:
                j = (i-len(head[0]))%12
                assert (e,m,x)==(30 if j<11 else 28,13,BODY[1][2*j:2*j+2])
            out,p = read(e,p,x)
            assert (q+out).startswith(c)
            q = (q+out)[1:]
            w = w[len(x):]
            prev = e
            i+=1
            if i<=len(head[0]):
                assert not p
            if i in (len(head[0]),last):
                assert q=='·⊥' and not p
            assert len(q)<=3 and (q or p or i==len(t))
    assert i==len(t) and not q and not p


def render_pair(label,head,n,tail,level,a,b,x,y):
    text,raw = sample((head,BODY,tail),n)
    assert js(text,raw)['implicit'] is None and (1,3) not in units(raw[:4])[text[0]]
    joint = window((text,raw))[0][0,0]
    aligned = tuple(r['bits'] for r in proofs(text,raw))
    assert aligned==tuple(solve(text,raw,i).bits for i in range(3))
    assert joint==tuple(declared(text,raw,i).bits for i in range(3))
    membership(head,n,tail,declared(text,raw,1))
    print(label,n,len(text),'scalars',len(raw),'bytes',aligned,joint,flush=True)
    for name,build,v,prices,amount in (
            ('previous',certify,a,aligned,x),('paired',first,b,joint,y)):
        got,plan,png = build(text,raw,level)
        assert all(prices[band_of(w)]>capacity(w,level) for w in range(1,v))
        assert (got,plan.bits)==(v,amount) and amount==prices[band_of(v)]
        dest = OUT/f'{label}-{name}'
        dest.with_suffix('.png').write_bytes(png)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {z.hex()}\n' for e,m,z in plan.segments))
        print(name,got,level,amount,'spare',capacity(v,level)-amount,'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    for level,n,a,b,x,y in ROWS:
        h,_,f = pieces(level)
        render_pair(level,h,n,f,level,a,b,x,y)
    head = pieces('H')[0]
    t,r = SHORT
    assert (len(t),len(r))==(53,106)
    cases = ((r,(1509,1627,1681)),(r[:5]+r[6:],(1556,1684,1740)))
    for raw,prices in cases:
        end = t,raw
        got = window(end,(2,0))[0][0,0]
        print('Exit',len(t),len(raw),got,flush=True)
        assert got==prices
        text,body = sample((head,BODY,end),1)
        for i,p in enumerate(prices):
            candidate = declared(text,body,i)
            membership(head,1,end,candidate)
            parts = candidate.segments
            k = next(k for k in range(len(parts)) if sum(len(x) for _,_,x in parts[k:])==len(raw))
            assert parts[k-1][0]==28 and parts[k][0]==15
            v = (1,20,27)[i]
            assert len(stream(v,parts[k:]))==p
            if i:
                render(text,body,'H',v,parts)
        print('One pulse with this exit, widths 1 and 2, both readers',flush=True)
    render_pair('short',head,35,SHORT,'L',39,25,21837,10099)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
