"""Enter and close the attaining constant-lead periods for every q >= 1."""
from functools import cache
from pathlib import Path

from native_even import cycle
from native_lift import Machine, OPENER, identity, transition
from native_limit import DOT, table
from native_parity import period

ROOT = Path(__file__).resolve().parent


@cache
def blocks():
    parts = {}
    for line in (ROOT/'native_parity.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            i,c,e,m,w = line.split()
            parts[name].append((int(i),(c,int(e),int(m),bytes.fromhex(w))))
    return parts


class Closed(Machine):
    def write(self,rows):
        for c,e,m,w in rows:
            assert (c,m,w) in self.words
            self.rows.append((c,e,m,w))
            t,self.p = transition(e,self.p,w)
            assert (self.q+t).startswith(c)
            self.q = (self.q+t)[1:]
            self.peak = max(self.peak,len(self.q))
        assert not self.p

    def rotate(self,n):
        assert 0<=n<=len(self.q)
        q = self.q
        self.write([('·',30,13,DOT) if c=='·' else identity(c) for c in q[:n]])
        assert self.q==q[n:]+q[:n]

    def replace(self,name,pos):
        for i,row in blocks()[name]:
            at = i+pos
            tail = len(self.q)-at-1
            assert tail>=0
            self.rotate(at)
            self.write([row])
            self.rotate(tail)


def check_blocks(words):
    expected = {'split':('±','±±'),'pair':('±','·←'),'arrow':('±','←'),
                'head':('·','±怫怫'),'dot':('·','怫怫'),'left':('←','怫怫'),
                'first':('±','怫')}
    assert set(blocks())==set(expected)|{'finish'}
    for name,(a,b) in expected.items():
        m = Closed(words)
        m.q = a
        m.replace(name,0)
        assert m.q==b and m.peak==len(b)
        print(name,a,'to',b,'rows',len(m.rows))


def build(words,q,repeats=1):
    assert q>=1 and repeats>=1
    m = Closed(words)
    m.write([OPENER])
    if q==1:
        m.replace('first',0)
        seed = '怫'
        loop = cycle(seed)
    else:
        k,odd = divmod(q,2)
        for i in range(k+odd-1):
            m.replace('split',0)
        if odd:
            m.replace('arrow',k)
        for i in range(k):
            m.replace('pair',2*i)
        seed = '·←'*k+'←'*odd
        loop = period(q)
    assert m.q==seed and m.peak==q
    first = len(m.rows)
    for _ in range(repeats):
        for row in loop:
            m.write([row])
            assert len(m.q)==q
        assert m.q==seed
    last = len(m.rows)
    if q==1:
        m.write([row for _,row in blocks()['finish']])
        assert m.peak==4
    else:
        m.replace('head',0)
        for i in range(1,q):
            m.replace('dot' if seed[i]=='·' else 'left',2*i+1)
        assert m.q=='±'+'怫'*(2*q)
        m.apply('enter')
        m.rotate(2)
        cap = 2*q+4
        assert m.q=='圉圉'+'怫'*(cap-2)
        m.apply('first')
        m.apply('second')
        m.apply('third')
        for _ in range(cap-6):
            m.apply('repeat')
        assert m.q=='枸菀怫'
        m.apply('exit6')
        assert m.peak==cap
    assert not m.p and not m.q
    return m.rows,first,last,m.peak


def alphabet():
    words = {(chr(c),m,w) for p,c,r,t,e,m,w in table() if c}
    assert len(words)==13977
    return words


def verify():
    words = alphabet()
    check_blocks(words)
    for q in (*range(1,13),21,32):
        rows,start,end,peak = build(words,q,2)
        assert rows[start:end]==(cycle('怫') if q==1 else period(q))*2
        print('Fixed lead',q,'entry',start,'period',(end-start)//2,
              'exit',len(rows)-end,'whole peak',peak)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
