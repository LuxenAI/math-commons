"""Check the combined Shift JIS and recovery minimum at all count widths."""
from pathlib import Path

from emit import render, stream
from optimize import certify, solve
from projection import floor
from shift_witness import example


def verify():
    folder=Path('out/recovery')
    folder.mkdir(exist_ok=True,parents=True)
    text,raw,base,start,narrow,wide,stop=example(True)
    print(text,raw.hex(),len(text),'scalars',len(raw),'bytes')
    assert (len(text),len(raw))==(56,90)
    for band,v in enumerate((9,10,27)):
        tail=narrow if band==0 else wide
        final=stop.copy()
        if band:
            assert final[1]==(29,4,bytes.fromhex('dddf'))
            final[1]=(29,13,final[1][2])
        recovery=len(stream(v,final))
        local=len(stream(v,tail+final))
        assert recovery==(120,139,141)[band]
        assert local==(546,579,581)[band]
        direct=start+tail+final
        for name,plan in [('matched-base',base),('direct',direct)]:
            (folder/f'v{v}-{name}.png').write_bytes(render(text,raw,'L',v,plan))
        price=solve(text,raw,band,True).bits
        print('At',v,'after crossing',recovery,'combined',local,'direct',len(stream(v,direct)),
              'optimized',price,'projection',floor(text,raw,band),'two readers passed',flush=True)
        assert price==floor(text,raw,band)==len(stream(v,direct))==(1051,1158,1162)[band]
    for level,base_case,new_case in zip('LMQH',[(9,1599),(11,1852),(13,1852),(16,1852)],
                                        [(6,1051),(8,1051),(9,1051),(12,1158)],strict=True):
        for flag,name in [(False,'base'),(True,'expanded')]:
            v,plan,png=certify(text,raw,level,flag)
            assert (v,plan.bits)==(new_case if flag else base_case)
            (folder/f'{level}-{name}.png').write_bytes(png)
            print(level,name,v,plan.bits,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
