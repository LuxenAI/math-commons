"""Small H witnesses just outside the version-10 question."""
from pathlib import Path

from optimize import capacity, certify, solve
from projection import floor


def digit_example():
    return ('ط·”Ī”ĪĄĪАЮАоАюАўА’Р’ВВ\u00a0123456789',
            bytes.fromhex('d8b7a1a4a1b1cea1cec0cec0dec0eec0fec0a2c092d092c2c2a0')+b'123456789')


def middle_example():
    return ('ط·ˇぁ忖ˇ忖”Івт§ІтђРђђАђРђАРЏ',
            bytes.fromhex('d8b7a1a4a1a6a4a1e2e2a1a6e2e2a1b1b2e2f2a7b2f290d09090c090d090c0d08f'))


def verify():
    output=Path('out/edges')
    output.mkdir(parents=True,exist_ok=True)
    for fn,x,z,y,v in [(digit_example,780,953,346,9), (middle_example,816,990,347,11)]:
        text,raw=fn()
        assert [solve(text,raw,w,False).bits for w in (0,1)]==[x,z]
        assert floor(text,raw,0)==y
        vb,base,b=certify(text,raw,'H',False)
        ve,expanded,e=certify(text,raw,'H',True)
        assert (vb,base.bits,ve,expanded.bits)==(v,x if v<10 else z,5,y)
        if v<10:
            assert x==808-8*9+(14+30)<=capacity(9,'H')
            for plan in (base,expanded):
                _,mode,data=plan.segments[-1]
                assert mode==1 and data==b'123456789'
        else:
            assert x>capacity(9,'H') and z>capacity(10,'H')
        (output/f'{y}-base.png').write_bytes(b)
        (output/f'{y}-expanded.png').write_bytes(e)
        print('H',x,z,y,'versions',vb,ve)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
