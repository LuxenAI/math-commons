"""All ordinary Hanzi prefixes of a 550-bit near miss."""
from collections import defaultdict
from cuts import ALPHANUMERIC, factors, words, proofs
from mappings import HANZI,SHARED,clean
from optimize import solve,certify
from full128 import check_contact


def family(text,raw):
    assert text[0]=='”' and raw[:2]==bytes.fromhex('a1b1')
    assert len(HANZI)==7104
    for expanded in (False,True):
        # An implicit-only plan already has no factorization in the suffix.
        suffix=list(factors(text,raw,expanded))
        assert [g for g,chain in suffix]==[0]*(1+expanded)
        classes=defaultdict(list)
        for c,y in HANZI.items():
            assert clean(c) and c not in ALPHANUMERIC and c!='\ufeff'
            choices=words(c,expanded,0)
            # A factorization must start with these two words.
            b=y+raw
            for guess in ((0,3,26,20) if expanded else (0,3,26)):
                starts={x for x in words(c,expanded,guess) if b.startswith(x) and
                        any(b.startswith(w,len(x)) for w in words(text[0],expanded,guess))}
                assert starts<={y}
                if not guess:assert starts=={y}
            assert len(y)==2 and (29,13) in choices[y]
            classes[frozenset(choices[y])].append(c)
        assert sorted(map(len,classes.values()))==([113,6991] if expanded else [7104])
        expected=[550,578,582] if expanded else [1469,1744,1768]
        for key,letters in classes.items():
            c=letters[0]
            s,b=c+text,HANZI[c]+raw
            assert [solve(s,b,i,expanded).bits for i in range(3)]==expected
            assert [p['bits'] for p in proofs(s,b,expanded)]==expected
            print('Expanded' if expanded else 'Strict',sorted(key),len(letters),expected)
    for c in ('我','”'):
        s,b=c+text,HANZI[c]+raw
        for exp in (False,True):
            v,plan,_=certify(s,b,'M',exp)
            assert (v,plan.bits)==((5,550) if exp else (11,1744))
        print(c,HANZI[c].hex(),'both readers at M')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    family(*check_contact())
