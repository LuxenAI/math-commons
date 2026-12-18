"""Positive and negative tests for the version-10 interval search.

Use only transition labels that occur in a verified fixed-payload example.
The relaxed search can combine them in any order and with repetitions.
Acceptance tests the pruning logic. It is not a certificate for a payload.
"""
from subprocess import check_output, run

from cuts import factors
from larger import TMP, tables
from mappings import HANZI, SHARED, units
from optimize import certify
import v10_further
import v10_qh
import v10_big5


def fixture(level, catalogue):
    big5 = level=='H350'
    if big5:
        level = 'H'
    source = v10_qh if level in 'QH' else v10_further
    if big5:
        text,raw = v10_big5.example()
        z,y = 973,350
    else:
        text,raw = source.example(level)
        block,tail,_,_,z,y = source.DATA[level]
    for expanded, expected in [(False,(10,z)), (True,(5,y))]:
        version,plan,_ = certify(text,raw,level,expanded)
        assert (version,plan.bits)==expected
    # Each of the four witnesses has a unique base factorization.
    [(_,chain)] = factors(text,raw,False)
    common = saved = excess = kanji = 0
    words,edges = [],[]
    for i,(c,(base,_)) in enumerate(zip(text,chain,strict=True)):
        opts = units(c)
        if i==0:
            page,mode,word = 26,4,opts[26]
        elif i==1:
            assert c=='·'
            page,mode,word = 30,13,SHARED[c]
        elif big5 and i==2:
            page,mode,word = 30,13,SHARED[c]
        elif big5 and i<6:
            page,mode,word = 28,4,opts[28]
        elif not big5 and i<2+len(block):
            page,mode,word = 29,13,HANZI[c]
        else:
            page,mode,word = 22,4,opts[22]
        words.append(word)
        mask = sum(1<<e for e,value in opts.items() if value==base)
        native = len(base)==2 and opts.get(20)==base
        kanji += native
        excess += len(base)-1-native-(HANZI.get(c)==base)
        saved += bool(common & mask)
        common = (common & mask) or mask
        edge = f'{base.hex()} {word.hex()} {page} {mode} {mask} {int(i==1)}'
        assert edge in catalogue
        edges.append(edge)
    assert b''.join(words)==raw
    if big5:
        headers,cells,count,t = 100,2,24,4
        assert (saved,excess,kanji)==(3,3,1)
    else:
        headers,cells,count,t = 104,len(block)+1,len(tail)+1,1
    assert y==headers+13*cells+8*(count+t)
    pattern = (headers,cells,cells,count,t,saved,excess,kanji,0,1)
    return ' '.join(map(str,pattern))+'\n'+'\n'.join(edges)+'\n'


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'control-transitions.txt'
    tables(path)
    catalogue = set(path.read_text().splitlines())
    exe = TMP/'control-interval'
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND','-DQR_EXTRA','-DQR_EXTEND','-DQR_SINGLE','-DQR_CONTROL']
    run(['g++','-O3','-std=c++20','-Wall','-Wextra',*flags,'narrow_l.cpp','-o',str(exe)],check=True)
    for level in [*'LMQH','H350']:
        output = check_output([str(exe)],input=fixture(level,catalogue),text=True)
        assert output.startswith('Terminal at ') and output.endswith('No terminal with zero excess\n')
        print(level,output.strip().replace('\n',', '),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
