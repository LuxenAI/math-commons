"""Sharp bound with adjacent Numeric and Alphanumeric segments. See NEUTRAL_BLOCKS.md."""
from pathlib import Path

from optimize import HEADER, capacity, certify, solve
from reprice import rounded


def mixed_width(n, eligible, g, x, changes, alpha5=0):
    """Bound 4x-3Z under the conditions of NEUTRAL_BLOCKS.md."""
    r = (g-x) % 3
    return rounded(n, eligible, g, x, alpha5) - 24*changes + 3*(changes>0 and r==2)


def numeric(n):
    return (10*n+2)//3


def alpha(n):
    return (11*n+1)//2


def block_bounds():
    assert HEADER[1][:2] == (14,16) and HEADER[2][:2] == (13,15)
    for digits in range(1, 16):
        # Merging with one or two Alphanumeric neighbours never needs
        # more than alpha(digits) additional packed data bits.
        for left in (1,2):
            assert alpha(left+digits)-alpha(left) <= alpha(digits)
            for right in (1,2):
                assert alpha(left+digits+right)-alpha(left)-alpha(right) <= alpha(digits)
        assert (alpha(digits) < 16+numeric(digits)) == (digits < 8)
        assert (alpha(digits) < 31+numeric(digits)) == (digits < 15)
    # Negated narrow excess. The minima follow by monotonicity.
    dig = lambda n: 8*n-14-numeric(n)
    alp = lambda n: 8*n-13-alpha(n)
    assert (dig(8),dig(15),alp(1)) == (23,56,-11)
    assert dig(9)-dig(8) >= 3 and alp(2)-alp(1) >= 3
    # The minimal extra above 18k-24 for the three alternating shapes
    # with k = 2p, 2p+1, 2p+1. Each step p -> p+1 adds nine.
    for p in range(1, 101):
        even = dig(8)+(p-1)*dig(15)+p*alp(1) - (36*p-24)
        outer_a = p*dig(15)+(p+1)*alp(1) - (36*p-6)
        outer_n = 2*dig(8)+(p-1)*dig(15)+p*alp(1) - (36*p-6)
        assert (even,outer_a,outer_n) == (9*p-9,9*p-5,9*p-4)
    # For surplus >=3 the effect falls by one every three units.
    for r in range(3):
        penalty = lambda d: d+4*((r-d)//3)
        assert penalty(0) == 0
        assert max([0]+[penalty(d) for d in (3,4,5)]) == int(r==2)
        assert all(penalty(d+3)==penalty(d)-1 for d in range(6))
    print('Mixed blocks checked for both endpoint types and all three residues')


def shape(plan):
    assert any(e > 0 for e, _, _ in plan.segments)
    modes = [m for _, m, _ in plan.segments]
    switches = sum(a in (1,2) and b in (1,2) for a,b in zip(modes, modes[1:]))
    singles = sum(m == 2 and len(data) == 5
                  and (not i or modes[i-1] not in (1,2))
                  and (i+1 == len(modes) or modes[i+1] not in (1,2))
                  for i,(_,m,data) in enumerate(plan.segments))
    return switches, singles


def payload(prefix, copies, suffix=''):
    text = prefix + '駅ط'*copies + ('駅'+suffix if suffix else '')
    raw = prefix.encode() + b'\x89\x77\xd8'*copies
    if suffix:
        raw += b'\x89\x77'+suffix.encode()
    return text, raw


def evaluate(prefix, copies, suffix=''):
    text,raw = payload(prefix,copies,suffix)
    x,z = (solve(text,raw,w,False) for w in (0,1))
    assert x and z
    # Every high word is forced on the stated byte stream, with alternating
    # assignments 20 and 24. Check the middle plan directly as well.
    high = [(e,m,b) for e,m,b in z.segments if not b.isascii()]
    expected = [(20,8,b'\x89w'),(24,4,b'\xd8')]*copies
    if suffix:
        expected.append((20,8,b'\x89w'))
    assert high == expected
    g = 8*len(raw)+24*len(high)
    native = copies+bool(suffix)
    j, singles = shape(z)
    tight = []
    for threshold in range(x.bits-2,x.bits+1):
        value = mixed_width(len(raw),native,g,threshold,j,singles)
        assert 4*threshold-3*z.bits <= value
        if 4*threshold-3*z.bits == value:
            tight.append((g-threshold)%3)
    return x.bits,z.bits,j,(g-x.bits)%3,tight


def profiles():
    # Apply even if nothing is known about adjacency in the base.
    # A five-character correction can occur at most floor(a/5) times.
    from expanded_prices import arithmetic

    for level,y,count,expected in (
        ('Q',443,23067,840), ('Q',444,27322,1112),
        ('M',544,21795,974), ('M',545,25362,1225),
        ('L',656,17910,1819), ('L',657,21132,2331),
    ):
        x,z = capacity(9,level)+1,capacity(10,level)
        rows = list(arithmetic(level,y,endpoints=True))
        rejected = 0
        for _,h,t,_,d,b,g,_,a,_ in rows:
            n = 2*h+b+t+a
            eligible = h+t-d
            if 8*n+12*(h+b+a)+eligible >= x:
                continue
            rejected += mixed_width(n,eligible,g,x,0,a//5) < 4*x-3*z
        assert (len(rows),rejected) == (count,expected)
        print('Additional exclusions',level,y,rejected,'of',count)


def verify():
    block_bounds()
    out = Path('out/mixed-width')
    out.mkdir(parents=True,exist_ok=True)
    # Sharpness at the actual version boundary, preserving text, bytes and H.
    controls = (
        ('A00000000',11,'',819,933,1,0),
        ('ABC00000000',11,'',830,944,1,2),
        ('A00000000',10,'00000000A',847,957,2,0),
        ('ABC00000000',10,'00000000A',858,968,2,2),
    )
    equalities = set()
    for pre,copies,post,x,z,j,r in controls:
        text,raw = payload(pre,copies,post)
        a,b,c,d,tight = evaluate(pre,copies,post)
        assert (a,b,c,d) == (x,z,j,r) and r in tight
        equalities.update((j,t) for t in tight)
        assert capacity(9,'H') < x and z <= capacity(10,'H')
        version,plan,png = certify(text,raw,'H',False)
        assert (version,plan.bits) == (10,z)
        assert shape(plan) == (j,0)
        (out/f'J{j}-r{r}.png').write_bytes(png)
        print('10-H switches',j,'residue',r,'X',x,'Z',z,'bytes',len(raw),'equality',tight)
    assert equalities == {(j,r) for j in (1,2) for r in range(3)}
    # One block with two switches, then the separate five-letter exception.
    assert evaluate('00000000A00000000',1)[:4] == (170,186,2,2)
    assert evaluate('ABCDE',1)[:4] == (110,122,0,2)
    assert evaluate('ABCDE',1)[4] == [2]
    print('Both readers verified four equality controls, all residues covered')
    profiles()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
