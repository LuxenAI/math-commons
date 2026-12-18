"""Independent heap comparison for middle-width QR shifts."""
from native_bands import BIAS,budgets,check_bias,check_joins,prepare,table,thresholds
from native_carry_audit import LEFT,RIGHT,audit


def verify():
    rows = list(table())
    data = prepare(rows,'middle',1,1,export=True)
    check_bias(data,BIAS)
    check_joins(data,False,both=True)
    budgets()
    target = 43*(LEFT+RIGHT)-20
    right,flags = thresholds(target,LEFT,255)
    assert right==RIGHT and '-DTRIM_RIGHT=2960' in flags
    audit(rows,data,bias_path=BIAS,trim_right=2960,both=True,clip=255)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
