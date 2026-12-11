"""Binary image of the period-59 reciprocal code and its minimum-word neighbor test."""
from argparse import ArgumentParser
from collections import Counter
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path

HERE=Path(__file__).resolve().parent
MASK=(1<<29)-1
CHECK=spec_from_file_location("centered_check",HERE/"reciprocal59-code.py")
CENTERED=module_from_spec(CHECK);CHECK.loader.exec_module(CENTERED)


def need(x,why):
    if not x: raise ArithmeticError(why)


def pc(x):return bin(x).count("1")


def echelon(words):
    basis={}
    for w in words:
        while w:
            i=w.bit_length()-1
            if i not in basis:
                basis[i]=w;break
            w^=basis[i]
    return basis


def image(x):
    a=x&MASK;b=(x>>29)&MASK;c=(x>>58)&1
    par=c^(pc(b)&1)
    # Coefficient a+omega*b = (a+b)*omega + a*omega^2.
    return (a^b)|(a<<29)|(c<<58)|(par<<59)


def inverse(z):
    a=(z>>29)&MASK;b=(z&MASK)^a;c=(z>>58)&1
    x=a|(b<<29)|(c<<58)
    need(image(x)==z,"parity coordinate")
    return x


def minimum_words(data,checks):
    found=set()
    for s in data:
        if not s.startswith("rep "):continue
        _,c,a,b,orbit=map(int,s.split()[1:])
        x=a|(b<<29)|(c<<58);z=image(x)
        if pc(z)>10:continue
        letters=[c]+[((a>>j)&1)+2*((b>>j)&1) for j in range(29)]
        letters += [(0,1,3,2)[v] for v in reversed(letters[1:])]
        local=set()
        for h in (pow(4,k,59) for k in range(29)):
            ar=[letters[(j*h)%59] for j in range(1,30)]
            u=sum((q&1)<<j for j,q in enumerate(ar))
            v=sum((q>>1)<<j for j,q in enumerate(ar))
            w=u|(v<<29)|(c<<58)
            need(all(not (pc(w&r)&1) for r in checks),"invalid short codeword")
            local.add(image(w))
        need(len(local)==orbit and not found&local,"short orbit mismatch")
        found.update(local)
    return found


def main():
    ap=ArgumentParser(description=__doc__);ap.add_argument("--basis",type=Path)
    args=ap.parse_args()
    cols=CENTERED.source().col_table();rows=CENTERED.dual_rows(cols)
    basis=echelon(rows);gen=[]
    for i in range(59):
        if i in basis:continue
        w=1<<i
        for j,row in sorted(basis.items()):
            if pc(w&row)&1:w^=1<<j
        need(not any(pc(w&r)&1 for r in rows),"generator violates parity check")
        gen.append(image(w))
    need(len(echelon(gen))==30 and all(not (pc(x&y)&1) for x in gen for y in gen),"self-duality")
    direct,dual=HERE/"reciprocal59-code-data.txt",HERE/"reciprocal59-code-dual.txt"
    CENTERED.verify(direct,dual,21,cols)
    short=minimum_words(direct.read_text().splitlines(),rows)
    hist=Counter(map(pc,short))
    need(hist=={10:58},"binary minimum")
    r=len(echelon(short))
    need(r==30 and all(pc(x>>58)==1 for x in short),"minimum hyperplane")
    crossed={(z&((1<<58)-1))|((z>>59)<<58)|(((z>>58)&1)<<59) for z in short}
    need(not crossed&short and all(pc(z)==10 for z in crossed),"exchange of last two coordinates")
    if args.basis:args.basis.write_text("".join(str(v)+"\n" for v in gen))
    print("dimension",len(gen),"weights through 10",dict(hist),"span of minimum words",r)
    print("two remaining neighbor distances",2,10)


if __name__=="__main__":main()
