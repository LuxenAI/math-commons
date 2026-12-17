"""Compare queue-dependent cuts against an independent Python heap search."""
from native_bias import ROOT, check_bias
from native_carry import prepare,table
from native_carry_audit import audit


def verify():
    rows = list(table())
    for name,band,file in [('weights',1,'native_bias.txt'),('wide',2,'native_bias_wide.txt')]:
        data = prepare(rows,name,2,band,export=True)
        path = ROOT/file
        check_bias(data,path)
        audit(rows,data,wide=band==2,bias_path=path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
