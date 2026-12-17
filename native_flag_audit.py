"""Check the three flag-dependent cut formulas against a direct heap search."""
from native_carry_audit import audit
from native_flag import BOTH,SPLIT,WIDE,check,prepare,table


def verify():
    local = list(table())
    data = prepare(local,'wide',2,2,export=True)
    check(data,WIDE)
    audit(local,data,wide=True,bias_path=WIDE,trim_right=1211,clip=255,flag_price=True)
    for both,path,trim in [(False,SPLIT,3552),(True,BOTH,2960)]:
        data = prepare(local,'middle',1,1,export=True) if both else prepare(local)
        check(data,path)
        audit(local,data,bias_path=path,trim_right=trim,both=both,clip=255,flag_price=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
