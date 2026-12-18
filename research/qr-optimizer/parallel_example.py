"""Replay a fixed-text and fixed-payload saving with one additional Kanji word."""
import json
from pathlib import Path

import emit
import paired
import parallel_bound
import parallel_word
import prefixed
from optimize import capacity

OUT = Path('out/parallel-word')


def example(choice='tight'):
    fixture = json.loads(Path(__file__).with_name('parallel_case.json').read_text())
    k = fixture['repetitions']
    start,core,end = (fixture[name] for name in ('start','middle','end'))
    left,a,b,right = (bytes.fromhex(fixture[name]) for name in ('left','first','second','right'))
    assert len(core)==49 and core[8:10]=='∥‖' and len(a)==94 and len(b)==93
    assert a[16:18]==b'\x81a'
    assert start[0]=='ط' and left[0]==0xd8
    if choice=='tight':
        insert,body = fixture['connector'],bytes.fromhex(fixture['pairing'])
    elif choice=='repeat':
        insert = 'ЗĒŠ'+'ŠĐ'*k+'ŠĒЗ'
        body = bytes.fromhex('c7aaa9'+'d0a9'*k+'aac7b7')
    elif choice=='base':
        insert,body = '',b''
    else:
        raise ValueError(choice)
    # The two paths consume one and two initial bytes, respectively.
    t = start[:1]+insert+start[1:]+core+end
    assert len(insert)==len(body) and (not body or body[-1]==0xb7)
    prefix = left+a
    raw = prefix[:2]+body+prefix[2:]+b+right
    return t,raw


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    for tag,n,m,x,y in [('repeat',645,783,22568,15346),('tight',642,780,22512,15258)]:
        out = OUT/'repeat' if tag=='repeat' else OUT
        out.mkdir(exist_ok=True)
        t,raw = example(tag)
        assert (len(t),len(raw))==(n,m)
        verify_one(out,t,raw,x,y)


def verify_one(out,t,raw,x,y):
    (out/'input.txt').write_text(t+'\n'+raw.hex()+'\n',encoding='utf8')
    print('Scalars',len(t),'bytes',len(raw))
    for b in range(3):
        for extended in (False,True):
            lower,peak = parallel_bound.price(t,raw,extended,b)
            plan = next(parallel_word.extra(t,raw,b)) if extended else paired.declared(t,raw,b)
            assert lower==plan.bits
            if b<2:
                assert lower>capacity((9,26)[b],'L')
            print('Extra word',extended,'band',b,'minimum',lower,'peak states',peak,flush=True)
    for tag,first,target,bits in [('old',prefixed.first,40,x),('new',parallel_word.first,32,y)]:
        version,plan,png = first(t,raw,'L')
        assert version==target and plan.bits==bits
        assert capacity(target-1,'L')<bits<=capacity(target,'L')
        assert len(emit.stream(version,plan.segments))==bits
        assert b''.join(x for e,m,x in plan.segments)==raw
        if tag=='new':
            assert (20,8,parallel_word.PAIR) in plan.segments
        emit.verify(png,t,raw,'L',version)
        (out/f'{tag}.png').write_bytes(png)
        (out/f'{tag}.txt').write_text(''.join(f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(tag,'version',version,'bits',bits,'segments',len(plan.segments),'both readers passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
