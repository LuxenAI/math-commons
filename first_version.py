"""First paired bit prices for actual version improvements. See FIRST_VERSION.md."""
from pathlib import Path
from subprocess import run

from cuts import proofs
from earliest import lead
from earliest_dp import frontier
import multi_lead
from optimize import band_of, capacity, certify, solve
from paired import declared, first
from projection import js, units
from transfer_floor import window

ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'first-version'
OUT = ROOT/'out'/'first-version'
CASES = (
    ('L',9,8,1442,
     '”±±÷≤●●♂♂｡癸癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f18189a1e1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4'
     'dbd69486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b69a7ccdd5baaa'
     'baaae4f0d1c2e6af94e4baa5',
     (1553, 1703, 1757), (1442, 1583, 1643)),
    ('M',10,9,1388,
     '”±±÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4dbd6'
     '9486c5e3c5bb42f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6e3b69a7ccdd5baaabaaae4f0'
     'd1c2e6af94e4baa5',
     (1458, 1612, 1656), (1388, 1538, 1592)),
    ('Q',13,12,1559,
     'Æ”±±÷≤●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯漯漯崖豈比亥',
     'afa1b1b1a1c0a1c2a1dca1f18189a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4dbd694'
     '86c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b69a7ccdd5baaabaaae4'
     'f0d1c2e6af94e4baa5',
     (1502, 1649, 1701), (1418, 1559, 1619)),
    ('H',15,14,1515,
     '”±±÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
     'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4dbd6'
     '94869486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6e3b69a7ccdd5baaabaaae4f0'
     'd1c2e6af94e4baa5',
     (1431, 1577, 1621), (1373, 1515, 1569)),
)


def multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    binary = TMP/'crossing'
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    for b,left,right,ceiling in [(0,665,818,1456),(1,676,913,1558)]:
        multi_lead.dominance(b)
        duplicate = 12+max(h[b] for h in multi_lead.HEADER.values())
        assert left+right+1-duplicate>=ceiling
        run([binary,str(left),str(right),str(b),ROOT/'lead_potential.txt',TMP],check=True)
        print('Band',b,'through',ceiling,'multi-lead excluded',flush=True)


def single():
    limits = [1442,1559]
    for b,limit in enumerate(limits):
        ends = frontier(b,limit)
        for level,old,v,T,*_ in CASES:
            if band_of(v)!=b:
                continue
            def top(d):
                return max(y+gap for y,gap in ends.items() if y<T-d)
            def gain(d):
                return max(gap for y,gap in ends.items() if y<T-d)
            prices = (top(0),T-1+gain(18),T-1+gain(36)+24,
                      *(top(d)+d+12 for d in range(20+8*b,36,8)))
            assert T<=limit and max(prices)<=capacity(v,level)
            assert all(capacity(i,level)<(1329,1457)[band_of(i)] for i in range(1,v))
            print('Below',T,level,'aligned upper bounds',prices,
                  'capacity',capacity(v,level),flush=True)


def witness(level,old,v,T,text,hex_data,x,y):
    raw = bytes.fromhex(hex_data)
    assert js(text,raw)['implicit'] is None
    assert (1,3) not in units(raw[:4])[text[0]]
    assert x==tuple(d['bits'] for d in proofs(text,raw))
    assert x==tuple(solve(text,raw,b).bits for b in range(3))
    assert y==tuple(declared(text,raw,b).bits for b in range(3))
    ends,largest = window((text,raw))
    assert ends=={(0,0):y}
    assert y[band_of(v)]==T<=capacity(v,level)<x[band_of(v)]
    print(level,len(text),'scalars',len(raw),'bytes',x,y,'largest block',largest)
    for name,emit,want,prices in (('previous',certify,old,x),('paired',first,v,y)):
        actual,plan,png = emit(text,raw,level)
        assert actual==want and prices[band_of(actual)]==plan.bits<=capacity(actual,level)
        assert all(prices[band_of(i)]>capacity(i,level) for i in range(1,actual))
        if name=='paired':
            lead(text,plan)
        out = OUT/f'{level}-{name}'
        out.with_suffix('.png').write_bytes(png)
        out.with_suffix('.txt').write_text(text+'\n'+hex_data+'\n'+''.join(
            f'{e} {m} {data.hex()}\n' for e,m,data in plan.segments))
        print(name,actual,plan.bits,'spare',capacity(actual,level)-plan.bits,'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    multiple()
    single()
    for case in CASES:
        witness(*case)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
