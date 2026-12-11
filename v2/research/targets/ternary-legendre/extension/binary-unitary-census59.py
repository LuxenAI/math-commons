"""Check the binary norm-one weight census against small literal autocorrelations."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import subprocess


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rotate(word, k, p):
    return ((word << k) & ((1 << p) - 1)) | (word >> (p-k))


def dilate(word, u, p):
    return sum(1 << (u*i % p) for i in range(p) if (word >> i) & 1)


def unit(word, p):
    return word.bit_count() % 2 and all(
        (word & rotate(word,k,p)).bit_count() % 2 == 0 for k in range(1,(p+1)//2))


def low_orders(p):
    squares = {j*j % p for j in range(1,p)}
    nonsquares = set(range(1,p)) - squares
    bases = [1] + [sum(1 << j for j in s) for s in (squares,nonsquares)]
    orbit = {rotate(b,k,p) for b in bases for k in range(p)}
    require(len(orbit)==3*p and all(unit(w,p) for w in orbit),"alignment subgroup")
    return orbit


def total_weight(p):
    # K_m(1) from the Frobenius trace of y^2 + xy = x^3 + 1 over F_2.
    m=(p-1)//2
    previous,current=-2,1
    for _ in range(2,m+1):
        previous,current=current,-current-2*previous
    return ((1 << m)+1-current)//2


def small(p):
    # Every binary word is checked by direct parity at every lag. Classify survivors
    # by literal translation and affine permutation in position space.
    low = low_orders(p)
    found = {w for w in range(1 << p) if unit(w,p)}
    rotations = {min(rotate(w,k,p) for k in range(p)) for w in found}
    admissible = rotations - low
    all_counts = Counter(w.bit_count() for w in rotations)
    require(sum(w*n for w,n in all_counts.items())==total_weight(p),"trace checksum")
    counts = Counter(w.bit_count() for w in admissible)
    output = [f"p {p} rotations {len(rotations)}"]
    output += [f"weight {w} all {all_counts[w]} admissible {counts[w]}" for w in sorted(all_counts)]
    if admissible:
        least = min(counts)
        masks = [w for w in admissible if w.bit_count()==least]
        classes = Counter(min(rotate(dilate(w,u,p),j,p) for u in range(1,p) for j in range(p))
                          for w in masks)
        output += [f"minimum {least} mask {w} rotations {classes[w]}" for w in sorted(classes)]
    return "\n".join(output)+"\n"


def run(binary, p):
    def invoke(mode):
        return subprocess.check_output([binary,str(p),mode],text=True)
    cyclic = invoke("cyclic")
    require(cyclic==invoke("field"),f"period {p}: subgroup traversals disagree")
    return cyclic


def validate59(raw):
    lines = raw.splitlines()
    require(lines[0]=="p 59 rotations 9099507","wrong transversal size")
    counts, allowed, minima = {}, {}, {}
    for line in lines[1:]:
        tokens = line.split()
        require(len(tokens)==6,"unexpected row")
        if tokens[0]=="weight":
            require(tokens[2::2]==["all","admissible"],"weight fields")
            w,total,ok = map(int,tokens[1::2])
            require(w not in counts and 0<w<=49 and w%4==1,"weight range")
            require(0<=ok<=total and ok%58==0,"admissible affine orbits")
            require(total-ok=={1:1,29:2}.get(w,0),"removed subgroup weights")
            counts[w],allowed[w] = total,ok
        else:
            require(tokens[::2]==["minimum","mask","rotations"],"minimum fields")
            w,m,n = map(int,tokens[1::2])
            require(m not in minima and m.bit_count()==w and unit(m,59) and n==58,"minimum orbit")
            require(m==min(rotate(dilate(m,u,59),j,59) for u in range(1,59) for j in range(59)),
                    "noncanonical mask")
            minima[m]=w
    least=min(w for w,num in allowed.items() if num)
    require(set(minima.values())=={least} and 58*len(minima)==allowed[least],"minimum mass")
    require(sum(counts.values())==9099507 and sum(allowed.values())==9099504,"group mass")
    require(sum(w*n for w,n in counts.items())==total_weight(59),"trace checksum")


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--compare",type=Path,help="compare the full text with an existing receipt")
    args=parser.parse_args()
    binary=str(args.binary.resolve())
    for p in (11,19):
        require(run(binary,p)==small(p),f"period {p}: literal control differs")
    if args.full or args.compare:
        raw=run(binary,59)
        validate59(raw)
        if args.compare:
            require(raw==args.compare.read_text(),"deposited census mismatch")
        print(raw,end="")
    else:
        print("Checks passed on every binary word at periods 11 and 19.")


if __name__=="__main__":
    main()
