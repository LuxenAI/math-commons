"""Certify the additional labels and a reader-specific U+9B72 encoding."""
from collections import Counter
from itertools import groupby
from pathlib import Path

from core_double import prices
from core_floor import copyable, js, labels
from core_scale import plan
from emit import stream
import extra_words
from joint_floor import whole
from optimize import capacity
import paired
from parallel_reverse import backward, prepare
import parallel_word
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'extra-words'


def coverage():
    native,_,extra = labels()
    expected = {(c,0,m,w) for c,m,w in native if (m,w) not in parallel_word.spellings(c)[1]}
    expected.update((c,e,4,w) for c,e,w in extra if parallel_word.spellings(c)[0].get(e)!=w)
    table = extra_words.table()
    assert len(table)==473 and len(expected)==sum(map(len,table.values()))==954
    assert {(c,*v) for c,values in table.items() for v in values}==expected
    counts = Counter((e,m) for c,e,m,w in expected)
    assert counts=={(0,8):89,(20,4):852,(28,4):11,(29,4):2}
    for c,e,m,w in expected:
        byte,universal = extra_words.spellings(c)
        assert (e==0 and (m,w) in universal) or (e and w in byte[e])
    print('Added labels by ECI and mode',sorted(counts.items()),'for 473 scalars')


def witness():
    OUT.mkdir(exist_ok=True,parents=True)
    rows = (ROOT/'extra_79.txt').read_text(encoding='utf8').splitlines()
    words = [(c,int(e),int(m),bytes.fromhex(h)) for c,e,m,h in (s.split() for s in rows)]
    text,raw,segments = plan(words)
    assert (len(text),len(raw))==(79,161) and '∥' not in text
    assert [i for i,(c,e,m,w) in enumerate(words) if not copyable(c,w)]==[31]
    assert ''.join(c for _,c in js([(m,e,w) for c,e,m,w in words]))==text
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    lead = []
    result = ''
    for e,run in groupby(words,key=lambda v:v[1]):
        group = list(run)
        before,p = result,b''
        for c,_,m,w in group:
            i = len(lead)
            if i==31:
                assert (c,e,m,w)==('魲',20,4,b'\xee\xe3')
                assert (p,result[i:])==(b'\xe0','魲ﾎ')
            out,p = read(e,p,w)
            result += out
            assert text.startswith(result)
            lead.append(len(result)-i-1)
            assert p or lead[-1] or i+1==len(text)
            if i==31:
                assert (p,result[i+1:])==(b'\xe3','ﾎ瑁')
        assert not p and before+whole(e,b''.join(w for c,e,m,w in group))==result
    assert result==text and min(lead)==0 and max(lead)==2
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/'input.segments').write_text(
        ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segments),encoding='utf8')
    blocks = backward(text,raw)
    valid = prepare({0:(text,raw,blocks)})
    bounds, = prices(text,raw,blocks,valid)
    assert bounds==(2510,2706,2798)
    for b,v in enumerate((9,10,27)):
        assert paired._search(text,raw,b,spellings=parallel_word.spellings) is None
        new = paired._search(text,raw,b,spellings=extra_words.spellings)
        assert new.bits==bounds[b]==len(stream(v,segments))
        assert tuple(segments)==new.segments
    print('C++ pending E0, JS EE E3 for 魲, C++ pending E3. Peak lead two.')
    print('Full fixed-input prices',bounds)
    for e,want in zip('LMQH',(12,14,17,19),strict=True):
        v,p,image = extra_words.first(text,raw,e)
        assert v==want and p.bits==bounds[1]
        assert capacity(9,e)<bounds[0] and capacity(v-1,e)<bounds[1]<=capacity(v,e)
        (OUT/f'{e}.png').write_bytes(image)
        print('Both readers verified',v,e,p.bits,'bits')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    coverage()
    witness()
