"""Check exact thresholds independently in both native QR price bands."""
from native_bias import ROOT, check_bias, split
from native_carry import prepare,table
from native_carry_audit import LEFT, RIGHT, audit


def verify():
    rows = list(table())
    for wide,unit,scale in [(False,5,4440),(True,27,4671)]:
        base = (LEFT+RIGHT)*unit
        for step in range(unit):
            # Exact arithmetic for all residues and the earlier rounded option.
            target = base-step
            assert split(target,LEFT,wide)==(RIGHT,scale,0,base)
            assert split(target,LEFT,wide,True)==(RIGHT,scale,(scale//unit)*step,target)
        name,band,file = ('wide',2,'native_bias_wide.txt') if wide else ('weights',1,'native_bias.txt')
        data = prepare(rows,name,2,band,export=True)
        path = ROOT/file
        check_bias(data,path)
        target = base-(14 if wide else 2)
        _,_,trim,proved = split(target,LEFT,wide,True)
        assert proved==target and (base-target)*scale==trim*unit
        print('Residues',unit,'exact score',target,'reverse threshold',RIGHT*scale-trim)
        audit(rows,data,wide=wide,bias_path=path,trim_right=trim)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
