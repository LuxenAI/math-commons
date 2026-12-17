"""Exercise the sharp free-text destination for each UTF-8 source version."""
from csv import writer

import prefixed
import text_qr
from utf8_floor import LEVELS, MAXIMAL, OUT, area, byte_limit, first_possible, kana


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    total = 0
    with (OUT/'destinations.csv').open('w',newline='') as fh:
        rows = writer(fh)
        rows.writerow(('level','utf8_version','smallest_version','utf8_bytes',
                       'scalars','old_bits','new_bits','area_saved_percent'))
        for level,max_drop in zip(LEVELS,(18,18,18,19),strict=True):
            records = []
            for src in range(1,41):
                old = byte_limit(src-1,level) if src>1 else 0
                dst = next(v for v in range(1,41) if 3*byte_limit(v,level)>old)
                u = 3*(old//3+1)
                assert old<u<=byte_limit(src,level)
                assert first_possible(u,level)==dst
                text,raw = kana(u)
                # Raw UTF-8 is mandatory in the first solve only.
                v,plan,_ = prefixed.first(text,text.encode(),level)
                assert v==src
                qr = text_qr.first(text,level)
                assert qr.version==dst and qr.raw==raw
                share = area(src,dst)
                records.append((share,src,dst))
                rows.writerow((level,src,dst,u,len(text),plan.bits,qr.plan.bits,
                               f'{100*float(share):.6f}'))
                total += 1
                print(level,src,'to',dst,u,'UTF-8 bytes, both images passed',flush=True)
            assert max(records)[1:]==MAXIMAL[level]
            assert max(x-y for _,x,y in records)==max_drop
    assert total==160
    print(total,'pairs, all 320 images passed both pinned readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
