"""Check the two flag-dependent cut formulas against a direct heap search."""
from native_carry_audit import audit
from native_flag import BOTH,SPLIT,check,prepare,table


def verify():
    local = list(table())
    for both,path,trim in [(False,SPLIT,3552),(True,BOTH,2960)]:
        data = prepare(local,'middle',1,1,export=True) if both else prepare(local)
        check(data,path)
        audit(local,data,bias_path=path,trim_right=trim,both=both,clip=255,flag_price=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
