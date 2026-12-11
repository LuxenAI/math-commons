"""Small exhaustive controls for the projective reduction and the lag comparison."""
from itertools import combinations
from pathlib import Path
import runpy


def require(ok, why):
    if not ok:
        raise ValueError(why)


def support(mask, p):
    return frozenset(i for i in range(p) if mask >> i & 1)


def singular(a,p):
    # Direct differences, with no binary mask multiplication or bit rotations.
    h = (p+1)//3
    squares = {i*i % p for i in range(1,p)}
    odd = frozenset(j for j in range(p) if sum((j-i)%p in squares for i in a) % 2)
    if not a <= odd or len(odd) != 2*h-1:
        return None
    return frozenset((a | {p}, frozenset(range(p))-odd, odd-a))


def image(partition, permutation):
    return frozenset(frozenset(permutation[j] for j in block) for block in partition)


def punctures(partition,p):
    for t in range(p+1):
        if t == p:
            result = partition
        else:
            permutation = [p if x == t else pow(x-t,-1,p) for x in range(p)] + [0]
            result = image(partition,permutation)
        a = next(block for block in result if p in block) - {p}
        require(singular(a,p) == result, "projective reconstruction")
        yield a


def affine_images(a,p):
    return {frozenset((d*j+b)%p for j in a) for d in range(1,p) for b in range(p)}


def profile(word):
    p = len(word)
    values = []
    for j in range((p-1)//2):
        lag = pow(2,j,p)
        diff = [(word[(i+lag)%p]-word[i])%3 for i in range(p)]
        values.append((diff.count(0),diff.count(1+j%2)))
    return tuple(values)


def normalized(seq):
    return min(seq[k:]+seq[:k] for k in range(len(seq)))


def exact(x,y):
    p = len(x)
    for d in range(1,p):
        diff = [(w[(i+d)%p]-w[i])%3 for w in (x,y) for i in range(p)]
        if [diff.count(i) for i in range(3)] != [(2*p-4)//3,(2*p+2)//3,(2*p+2)//3]:
            return False
    return True


def directed_control():
    x,y = (tuple(map(int,w)) for w in ("00202111221","02201121012"))
    require(exact(x,y), "period-11 control pair")
    target = tuple((6-e,8-f) for e,f in profile(x))
    for k in range(10):
        for b in range(11):
            # Move the sites and conjugate at nonsquare multipliers.
            z = tuple(((-1)**k * y[((i-b)*pow(2,-k,11))%11])%3 for i in range(11))
            expected = target[-(k%5):] + target[:-(k%5)]
            require(profile(z) == expected, "twisted rotation")
            require(normalized(profile(z)) == normalized(target), "period-11 mate missed")
            require((profile(z) == target) == exact(x,z), "integer lag comparison")
    require(normalized(profile(x)) != normalized(target), "negative control")


def small():
    p = 11
    data = runpy.run_path(str(Path(__file__).with_name("primitive-zero-colors59.py")))
    one,u,v = data["alphabet"](p)
    literal, derived = {}, {}
    count = 0
    for triples in combinations(range(p),3):
        a = frozenset(triples)
        partition = singular(a,p)
        if partition:
            derived[a] = partition
        free = frozenset(range(p))-a
        for four in combinations(free,4):
            b = frozenset(four)
            c = free-b
            if min(b) > min(c):
                continue
            count += 1
            masks = tuple(sum(1 << j for j in block) for block in (a,b,c))
            if any(data["evaluate"](masks,letters,p)==0 for letters in ((one,u,v),(one,v,u))):
                require(a not in literal, "ambiguous reconstruction")
                literal[a] = frozenset((a|{p},b,c))
    require(count == 5775 and literal == derived and len(derived) == 55, "small field census")
    anchored = {a for a in derived if {0,1} <= a}
    recovered = set()
    for a, partition in derived.items():
        for puncture in punctures(partition,p):
            require(puncture in literal, "lost projective image")
            if a in anchored:
                recovered.update(affine_images(puncture,p))
    require(recovered == literal.keys(), "small anchored expansion")
    print("period 11:",count,"balanced partitions,",len(literal),"singular,",
          len(anchored),"anchored,",len(recovered),"recovered")


def target():
    p = 59
    fixture = (570831255185130367,1118844439888000,4510652678405120)
    a,b,c = (support(m,p) for m in fixture)
    expected = frozenset((a|{p},b,c))
    require(singular(a,p) == expected, "singular fixture")
    points = list(punctures(expected,p))
    require(len(points) == 60, "all punctures")
    for d,t in ((2,0),(1,1),(-1,0)):
        part = image(expected,[(d*j+t)%p for j in range(p)] + [p])
        require(singular(next(block for block in part if p in block)-{p},p)==part, "affine generator")
    print("period 59: all 60 punctures of the fixture reconstruct all three blocks")


if __name__ == "__main__":
    directed_control()
    print("directed comparison: all 110 affine images of a known period-11 mate passed")
    small()
    target()
