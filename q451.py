"""Three local tests in the Q451 search. See DIRECT31.md and Q451.md."""
from itertools import product
from pathlib import Path

import direct31
import expanded_prices as ep
from cuts import factors, proofs
from m551 import sources
from narrow_l import traverse
from optimize import HEADER, capacity, certify, solve

ROWS = {
    302:(112,7,5,23,8,0,3,7,0,0),
    711:(104,15,8,18,1,5,6,7,0,1),
    731:(104,15,1,15,1,1,4,3,0,0),
}

EXAMPLES = {
    711: ('ط·”ぁ堡§ぁ欷∫ぁ窑÷ぁ瞻≌°Ёе°ЈеАЈхАЃхР†ІВ\u00a0Ё',
          'd8b7a1a4a1b1a4a1b1a4a1eca4a1eca4a1d2a4a1d2a4a1c2a4a1d5b0'
          'a1d5a1e3a8e5b0a3e5c0a3f5c081f5d086b2c2a0a8',
          ((1055,1240,1254),(451,471,475)), (9,5)),
    731: ('ط·”ぁ惜ЎЯАпАяА’Р’ВВ\u00a0',
          'd8b7a1a4a1b1a4a1cfa7a1dfc0efc0ffc092d092c2c2a0',
          ((592,723,725),(276,296,300)), (6,4))
}


def labels(text,raw):
    # Exhaust the label products of both factorizations to recover the
    # single bit missed by disjoint cuts in the narrow expanded case.
    least = 10**6
    count = 0
    for guess,chain in factors(text,raw,True):
        assert not guess
        for choices in product(*(labels for x,labels in chain)):
            count+=1
            bits,page,mode = 0,0,0
            for (e,m),(x,_) in zip(choices,chain):
                assert m in (4,8,13)
                if e!=page:
                    if e==0:
                        break
                    bits+=12
                if (e,m)!=(page,mode):
                    bits+=HEADER[m][0]
                bits+=8*len(x) if m==4 else 13
                page,mode=e,m
            else:
                least=min(least,bits)
    assert (count,least)==(3952,276)
    print('Expanded narrow label enumeration',count,'minimum',least)


def examples():
    dest = Path('out/q451')
    dest.mkdir(parents=True,exist_ok=True)
    for i,(text,data,checks,versions) in EXAMPLES.items():
        raw = bytes.fromhex(data)
        if i==731:
            labels(text,raw)
        for expanded,name in enumerate(('strict','expanded')):
            costs=tuple(solve(text,raw,b,bool(expanded)).bits for b in range(3))
            assert costs==checks[expanded]
            cuts=tuple(row['bits'] for row in proofs(text,raw,bool(expanded)))
            assert cuts==((275,296,300) if i==731 and expanded else costs)
            v,plan,png=certify(text,raw,'Q',bool(expanded))
            assert v==versions[expanded] and plan.bits==costs[0]
            (dest/f'{i}-{name}.png').write_bytes(png)
            print(i,len(text),'scalars',len(raw),'bytes',name,costs,v,'Q both readers')


def verify(slow):
    direct31.verify()
    examples()
    assert capacity(9,'Q')==1056 and capacity(10,'Q')==1232
    assert 8*46+24*30-3*27+24==1031
    starts=list(ep.arithmetic('Q',451,endpoints=True,tight=True))
    assert sources(ROWS[731],starts)=={(128,15,15,1,1):5}
    tests,rows=ep.cases('Q',451,tight=True)
    assert (len(rows),len(tests))==(7144,178)
    assert all(rows[i-1]==r for i,r in ROWS.items())
    print('Row 731 original openings 128, 15 native cells and five possible profiles')
    flags=ep.flags_for('Q',451)
    if slow:
        flags.remove('-DQR_DIRECT31')
        traverse(tests[:1],[ROWS[302]],'expanded-Q451-control',flags)
    else:
        traverse(tests[:1],list(ROWS.values()),'expanded-Q451-three',flags)
    print('Selected rows only, with one GB control')


if __name__=='__main__':
    from argparse import ArgumentParser
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--slow',action='store_true',help='Replay row 302 without the new suffix test')
    verify(parser.parse_args().slow)
