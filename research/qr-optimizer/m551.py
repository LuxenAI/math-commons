"""Check the three M551 endpoint refinements in M551.md."""
from collections import Counter
from narrow_l import traverse

import expanded_prices as ep

ROWS = {
    7:(128,15,1,27,0,0,2,2,0,0),
    11:(128,11,8,32,3,1,1,3,0,0),
    82:(116,15,11,28,2,2,5,4,0,0)
}


def sources(row,all_rows):
    j,h,_,b,t,u,d,k,ascii_count,flag = row
    assert not flag and not ascii_count
    # Match the losses of 12-bit and 16-bit openings in additional.cases.
    # With no neutral separator only a lost 16-bit opening removes a cell.
    missing = {0:0,12:0,16:1,24:0,28:1,32:2,36:0}
    result = Counter()
    for J,H,T,U,D,B,_,s,a,mode,K in all_rows:
        loss = J-j
        if a or mode or loss not in missing:
            continue
        if s<50*loss or H!=h+missing[loss]:
            continue
        if max(B-b,T-t,U-u,D-d,K-k)<=0:
            result[J,H,B,T,U]+=1
    return result


def chosen(tests,patterns,tag,flags):
    assert (len(tests),len(patterns))==(539,4938)
    assert all(patterns[i-1]==row for i,row in ROWS.items())
    starts = list(ep.arithmetic('M',551,endpoints=True,tight=True))
    expected = {7:{(140,15,27,0,0):3},11:{(128,11,32,3,1):2},
                82:{(116,15,28,2,2):6,(140,15,27,0,0):3}}
    for i,row in ROWS.items():
        data = sources(row,starts)
        assert data==expected[i],(i,data)
        print('Retained row',i,'possible sources',dict(data),flush=True)
    traverse(tests,list(ROWS.values()),tag+'-three',flags)


def verify():
    tests,patterns = ep.cases('M',551,tight=True)
    chosen(tests,patterns,'expanded-M551',ep.flags_for('M',551))
    print('Only the three selected header rows and GB checks were tested.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
