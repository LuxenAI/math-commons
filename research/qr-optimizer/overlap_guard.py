"""Audit all partial matches in both scan directions. See ENDPOINTS.md."""
from pathlib import Path

from larger import tables


def verify():
    path = Path('.tmp/overlap-transitions.txt')
    path.parent.mkdir(exist_ok=True)
    tables(path)
    before = [0,0]
    after = [0,0]
    rules = 0
    with path.open() as source:
        for line in source:
            a,b,page,*_ = line.split()
            rules+=1
            for r,step in enumerate((1,-1)):
                if not r and not int(page):
                    continue
                x,y = bytes.fromhex(a)[::step],bytes.fromhex(b)[::step]
                for i in range(1,len(x)):
                    before[r]+=1
                    n = min(len(x)-i,len(y))
                    match = x[i:i+n]==y[:n]
                    z = x[:i]+y
                    assert match==(x.startswith(z) or z.startswith(x))
                    after[r]+=match
    print('Rules',rules,'splits',before,'compatible',after)
    assert rules==182170
    assert before==[236348,236477] and after==[1410,1116]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
