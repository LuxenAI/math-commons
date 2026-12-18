"""Check the combined Shift JIS and recovery minimum at all count widths."""
from pathlib import Path

from emit import render, stream
from optimize import certify, solve
from projection import floor
from shift_witness import example


def check(shorter, sizes, prices, base_rows, optimized_rows, *, high=False, grouped=False):
    folder=Path('out/grouped' if grouped else 'out/high' if high else 'out/shorter' if shorter else 'out/recovery')
    folder.mkdir(exist_ok=True,parents=True)
    text,raw,base,start,narrow,wide,stop=example(not (shorter or high or grouped),shorter=shorter,high=high,grouped=grouped)
    print(text,raw.hex(),len(text),'scalars',len(raw),'bytes')
    assert (len(text),len(raw))==sizes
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
        opening=start.copy()
        if shorter and band:
            assert opening[0]==(29,4,bytes.fromhex('a1a6'))
            opening[0]=(29,13,opening[0][2])
        direct=opening+tail+final
        for name,plan in [('matched-base',base),('direct',direct)]:
            (folder/f'v{v}-{name}.png').write_bytes(render(text,raw,'L',v,plan))
        price=solve(text,raw,band,True).bits
        print('At',v,'after crossing',recovery,'combined',local,'direct',len(stream(v,direct)),
              'optimized',price,'projection',floor(text,raw,band),'two readers passed',flush=True)
        assert price==floor(text,raw,band)==len(stream(v,direct))==prices[band]
    for level,base_case,new_case in zip('LMQH',base_rows,optimized_rows,strict=True):
        for flag,name in [(False,'base'),(True,'expanded')]:
            v,plan,png=certify(text,raw,level,flag)
            assert (v,plan.bits)==(new_case if flag else base_case)
            (folder/f'{level}-{name}.png').write_bytes(png)
            print(level,name,v,plan.bits,'two readers passed',flush=True)


def verify():
    check(False,(56,90),(1051,1158,1162),
          [(9,1599),(11,1852),(13,1852),(16,1852)],
          [(6,1051),(8,1051),(9,1051),(12,1158)])
    check(True,(57,89),(1043,1145,1151),
          [(9,1594),(11,1858),(13,1858),(16,1858)],
          [(6,1043),(8,1043),(9,1043),(12,1145)])
    check(False,(55,89),(1014,1107,1113),
          [(9,1594),(11,1858),(13,1858),(16,1858)],
          [(6,1014),(8,1014),(9,1014),(11,1107)],high=True)
    check(False,(57,91),(1011,1102,1106),
          [(8,1487),(10,1710),(13,1710),(15,1710)],
          [(6,1011),(8,1011),(9,1011),(11,1102)],grouped=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
