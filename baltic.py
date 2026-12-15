"""Two pulse variants with ISO 8859-13 headings. See BALTIC.md."""
from fractions import Fraction
from pathlib import Path

from joint_floor import add, relax
from optimize import certify, capacity, solve
from orbit import version
from paired import declared, first
from projection import HEADER, units
from pulse import HEAD, BODY, TAIL
from pulse_exit import TAIL as Q_TAIL
from transfer_floor import join, window

OUT = Path(__file__).resolve().parent/'out'/'baltic'
EXPECTED = {
    'M':(24,(14391,15253,15941),(7781,7997,8205),38,25),
    'Q':(16,(10857,11510,12024),(6100,6286,6456),39,27),
}


def pieces(level):
    text,raw = HEAD[0][1:], HEAD[1][1:]
    assert HEAD[0][0]=='€' and HEAD[1][0]==128
    if level=='M':
        prefix = 'Labrīt, Rīga! '
        tail = TAIL
    else:
        assert level=='Q'
        prefix = 'Rīga '
        tail = Q_TAIL
        i = text.index('琥')+1
        assert raw[2*i-2:2*i]==bytes.fromhex('e0e6')
        text = text[:i]+'噫'+text[i:]
        raw = raw[:2*i]+raw[2*i-2:2*i]+raw[2*i:]
        cut = 2*(text.index('◆·↑')+1)
        assert raw[cut:cut+2]==bytes.fromhex('a1a4')
        raw = raw[:cut]+bytes.fromhex('a150')+raw[cut+2:]
    return (prefix+text,prefix.encode('iso8859_13')+raw), BODY, tail


def example(level):
    n = EXPECTED[level][0]
    return tuple(a+b*n+c for a,b,c in zip(*pieces(level)))


def unmarked(t,r):
    """Prices for the entirely ASCII text preceding the first declaration."""
    k = t.index('ī')
    assert t[:k] in ('Labr','R') and t[:k].encode()==r[:k]
    assert r[k]==0xee and 97<=r[k+1]<=122
    for i in range(k):
        assert all(n==1 for n,e in units(r[i:i+4])[t[i]])
    assert units(r[k:k+4])[t[k]]==[(1,15)]
    yield 0,(0,0,0)
    for j in range(1,k+1):
        byte = tuple(h+8*j for h in HEADER[4])
        # Only the first capital can be Alphanumeric. With any lowercase
        # character a single Byte segment beats splitting off the capital.
        if j==1:
            byte = tuple(min(x,h+6) for x,h in zip(byte,HEADER[2]))
        yield j,byte


def opening(piece,body=None):
    text,raw = piece
    states = {}
    peak = 0
    for j,price in unmarked(text,raw):
        ends,length = window((text[j:],raw[j:]),body=body)
        peak = max(peak,length)
        totals = {key:add(price,v) for key,v in ends.items()}
        for key,v in totals.items():
            relax(states,key,v)
        print('Initial ASCII',j,price,'window',totals,flush=True)
    return states,peak


def audit(level):
    n,x,y,v,w = EXPECTED[level]
    head,body,tail = pieces(level)
    text,raw = example(level)
    print('Level',level,'copies',n,'scalars',len(text),'bytes',len(raw),flush=True)
    starts,largest = opening(head,body)
    assert set(starts)=={(0,0),(2,0)}
    candidates = {}
    for state,initial in sorted(starts.items()):
        mid,a = window(body,state,body)
        end,b = window(join(body,tail),state)
        assert set(mid)=={state} and set(end)=={(0,0)}
        largest = max(largest,a,b)
        total = add(add(initial,end[0,0]),tuple((n-1)*v for v in mid[state]))
        candidates[state] = total
        print('State',state,'start',initial,'repeat',mid[state],
              'finish',end[0,0],'total',total,flush=True)
    assert candidates == {(0,0):x,(2,0):y}
    assert tuple(map(min,zip(*candidates.values()))) == y
    full,size = opening((text,raw))
    assert full == {(0,0):y}
    assert largest==size==22
    print('Maximum matching block',largest,'whole input',size,flush=True)
    assert tuple(solve(text,raw,b).bits for b in range(3)) == x
    assert tuple(declared(text,raw,b).bits for b in range(3)) == y
    for label,method,p,target in [('previous',certify,x,v),('paired',first,y,w)]:
        actual,plan,png = method(text,raw,level)
        assert actual==target==version(p,level)
        bits = p[(actual>=10)+(actual>=27)]
        assert plan.bits == bits <= capacity(actual,level)
        assert b''.join(row[2] for row in plan.segments) == raw
        tag = OUT/f'{level}-{label}'
        tag.with_suffix('.png').write_bytes(png)
        tag.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(label,'version',actual,'bits',bits,'previous capacity',
              capacity(actual-1,level),'remaining',capacity(actual,level)-bits,
              'first segment',plan.segments[0],'both readers',flush=True)
    print('Grid area saved',f'{float(100*(1-Fraction(17+4*w,17+4*v)**2)):.6f}%',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(parents=True,exist_ok=True)
    for level in EXPECTED:
        audit(level)
