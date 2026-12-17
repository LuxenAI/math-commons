"""Cross-check the new optima at every raw offset and whole JS segment."""
from parallel_full import eci_blocks, live_scalar_graph, lower, segments
from native_dot import SAMPLES, rows
from native_peak import EXAMPLES, frame
from native_exact import shortest
from native_pair import cells
from native_limit import witness
from native_short import samples
from native_period import data as period
from paired import declared
from pathlib import Path


def cases():
    from native_fast import full
    from native_middle import RENDER as MIDDLE, OUT as MIDDLE_OUT
    yield 'L-9-fast',*full()
    for v,level,exact in MIDDLE:
        tag = f'{level}-{v}'
        text,h = (MIDDLE_OUT/f'{tag}.txt').read_text(encoding='utf8').splitlines()
        yield tag+'-middle',text,bytes.fromhex(h)
    from native_cut import RENDER as CUT, OUT as CUT_OUTPUT
    for v,level,exact in CUT:
        tag = f'{level}-{v}'+('-one' if exact else '')
        text,h = (CUT_OUTPUT/f'{tag}.txt').read_text(encoding='utf8').splitlines()
        yield tag+'-cut',text,bytes.fromhex(h)
    from native_residue import RENDER, OUT
    for v,level,exact in RENDER:
        tag = f'{level}-{v}'+('-one' if exact else '')
        text,h = (OUT/f'{tag}.txt').read_text(encoding='utf8').splitlines()
        yield tag+'-residue',text,bytes.fromhex(h)
    from native_boundary import cases as boundaries
    for tag,text,raw,*_ in boundaries():
        yield tag+'-boundary',text,raw
    for tag in ('native-five','native-five-middle','native-odd','native-tuned','native-tuned-short','native-even','native-four-short'):
        text,h = (Path(__file__).resolve().parent/'out'/tag/'input.txt').read_text(encoding='utf8').splitlines()
        yield tag,text,bytes.fromhex(h)
    for length,count in [(18,24),(78,4)]:
        pre,loop,end = period(length)
        table = pre+loop*count+end
        yield f'period-{length}',''.join(c for c,e,m,w in table),b''.join(w for c,e,m,w in table)
    for tag,_,_,_,_,_,t,r in samples():
        yield tag,t,r
    for e,n,turn,*_ in SAMPLES:
        data = rows(n,turn)
        yield e+'-dot',''.join(c for c,_,_,_ in data),b''.join(w for *_,w in data)
    for tag,e,n,adjust,v,u in EXAMPLES:
        yield e+'-'+tag,*frame(n,adjust)
    for n in (85,89):
        yield f'M-{n}',*witness(n)


def check():
    for tag,t,r in cases():
        blocks = eci_blocks(t,r,live_scalar_graph(t,r))
        scores = lower(t,r,blocks,segments(r,blocks))
        exact = tuple(map(min,zip(*(p for p,_ in scores.values()),strict=True)))
        seq = list(cells(t,r))
        assert exact==tuple(shortest(t,seq,b).bits for b in range(3))
        prior = tuple(declared(t,r,b).bits for b in range(3))
        assert prior==exact
        print(tag,'confirmed',exact,'earlier paired solver',prior)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
