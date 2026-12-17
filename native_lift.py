"""Return to the empty queue after a sharp fixed-lead period at every q >= 5."""
from functools import cache
from math import gcd
from pathlib import Path

from mappings import HANZI, reversible
from native_even import check_chains
from native_period import graph
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OPENER = ('”',15,13,b'\xa1\xb1')


@cache
def scripts():
    blocks = {}
    for line in (ROOT/'native_lift.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            blocks[name] = []
        else:
            i,c,e,m,h = line.split()
            blocks[name].append((int(i),(c,int(e),int(m),bytes.fromhex(h))))
    return blocks


@cache
def identity(c):
    if c in HANZI:
        return c,29,13,HANZI[c]
    return c,20,8,reversible(c)


@cache
def transition(e,p,w):
    assert not p or e==26
    return read(e,p,w)


class Machine:
    def __init__(self,words):
        self.words = words
        self.rows = []
        self.q = ''
        self.p = b''
        self.peak = 0

    def write(self,rows):
        for row in rows:
            c,e,m,w = row
            assert (c,w) in self.words and w!=bytes.fromhex('815c')
            assert m==(13 if HANZI.get(c)==w else 8)
            self.rows.append(row)
            t,self.p = transition(e,self.p,w)
            assert (self.q+t).startswith(c)
            self.q = (self.q+t)[1:]
            self.peak = max(self.peak,len(self.q))
        assert not self.p

    def rotate(self,n):
        assert 0<=n<=len(self.q)
        q = self.q
        self.write([identity(c) for c in q[:n]])
        assert self.q==q[n:]+q[:n]

    def apply(self,name):
        block = scripts()[name]
        if name.startswith('exit'):
            assert all(i==-2 for i,row in block)
            self.write([row for i,row in block])
            return
        for j,(i,row) in enumerate(block):
            if i==-1:
                assert j+3==len(block) and all(k==-1 for k,t in block[j:])
                pending = len(self.q)-3
                self.write([t for k,t in block[j:]])
                self.rotate(pending)
                return
            # Replace one character at position i by its C++ output.
            # Rotate the unprocessed tail through identical spellings.
            pending = len(self.q)-i-1
            self.rotate(i)
            self.write([row])
            self.rotate(pending)


def check_scripts(words):
    # With no passive tail these are the full substitutions. Non-exit
    # scripts manipulate only the indicated local positions.
    expected = {
        'expand':('±','±怫'),
        'enter':('±','怫怫圉圉'),
        'first':('圉圉怫','衽◇'),
        'second':('衽◇怫','瘁菀'),
        'third':('瘁菀怫','枸菀'),
        'repeat':('枸菀怫','枸菀'),
        'exit5':('瘁菀怫',''),
        'exit6':('枸菀怫',''),
    }
    assert set(scripts())==set(expected)
    for name,(source,target) in expected.items():
        m = Machine(words)
        m.q = source
        m.apply(name)
        assert m.q==target and m.peak<=max(len(source),len(target))
        print(name,source,'->',target or 'empty',len(m.rows),'cells without passive tail')


def build(words,q,repeats=1):
    assert q>=5 and repeats>=1
    m = Machine(words)
    m.write([OPENER])
    assert m.q=='±'
    for i in range(q-4):
        m.apply('expand')
        assert m.q=='±'+'怫'*(i+1)
    m.apply('enter')
    m.rotate(2)
    seed = '圉圉'+'怫'*(q-2)
    assert m.q==seed
    start = len(m.rows)
    # One page pair rotates the mixed queue. A multiple returns it in order.
    k = 4*q if q%2 else 2*q
    size = 8*q+2 if q%2 else 8*q+4
    turns = q//gcd(q,size)
    for _ in range(turns*repeats):
        for e in (20,29):
            first = 8 if e==20 else 13
            steps = [first,21-first]*(2*q if q%2 else q)+[first]
            if q%2==0:
                steps *= 2
            for mode in steps:
                c = m.q[0]
                w = HANZI[c] if mode==13 else reversible(c)
                m.write([(c,e,mode,w)])
                assert len(m.q)==q
    assert m.q==seed
    period = m.rows[start:]
    assert len(period)==size*turns*repeats
    # Normalized for several page pairs, with all page changes at mode changes.
    changes = sum(r[2]!=s[2] for r,s in zip(period,period[1:]+period[:1]))
    boundaries = sum(r[1]!=s[1] for r,s in zip(period,period[1:]+period[:1]))
    assert boundaries==2*turns*repeats
    assert all(r[2]!=s[2] or r[1]==s[1] for r,s in zip(period,period[1:]+period[:1]))
    saved = 12*(changes-boundaries)
    assert saved*(k+1)==12*k*len(period)
    m.apply('first')
    assert m.q=='衽◇'+'怫'*(q-3)
    m.apply('second')
    assert m.q=='瘁菀'+'怫'*(q-4)
    if q==5:
        m.apply('exit5')
    else:
        m.apply('third')
        assert m.q=='枸菀'+'怫'*(q-5)
        for i in range(q-6):
            m.apply('repeat')
            assert m.q=='枸菀'+'怫'*(q-6-i)
        m.apply('exit6')
    assert m.peak==q and not m.q and not m.p
    return m.rows,start,len(period),saved


def tariffs(rows):
    # A change of native mode forces an aligned declaration.
    x,y = [0,0],[0,0]
    runs = pages = delta = 0
    e0 = m0 = 0
    extra = [0,0]
    for c,e,m,w in rows:
        runs += m!=m0
        pages += e!=e0
        if m!=m0:
            delta += 1 if m==13 else -1
        for i in (0,1):
            header = 14+2*i+4*(m==13)
            if m==m0 and e!=e0:
                extra[i] += header
            x[i] += 13+(12+header)*(m!=m0)
            y[i] += 13+header*((e,m)!=(e0,m0))+12*(e!=e0)
        m0,e0 = m,e
    assert abs(delta)<=1
    for i,a in enumerate((41,43)):
        for j,b in enumerate((29,31)):
            bound = (a-b)*(13*(len(rows)-runs)+2*delta)+a*(12*pages+extra[j])
            assert a*y[j]-b*x[i]==bound


def check():
    words = graph()
    check_chains(words)
    check_scripts(words)
    for q in range(5,33):
        rows,start,n,s = build(words,q)
        tariffs(rows)
        print('Lead',q,'entry',start,'period',n,'saved',s,'exit',len(rows)-start-n)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
