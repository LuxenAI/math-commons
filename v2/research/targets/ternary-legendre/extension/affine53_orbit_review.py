"""Independent bounded controls for affine53_orbits and affine53_binary.

Run python3 -IB affine53_orbit_review.py /path/to/orbits /path/to/binary.
The full affine orbit search is unnecessary. The reference solver's unknowns
are individual F digits, with the first possible digit fixed to zero. Tests
use cut depth 16, IDs 0..7, and the complete nonzero-weight-4 control.
"""
from argparse import ArgumentParser
from collections import Counter
import fcntl
from itertools import combinations
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

P = 53
ALL = (1 << P) - 1
POW = tuple(pow(2, i, P) for i in range(P - 1))
KEYS = ('inputs', 'consistent', 'linear', 'odd', 'balanced', 'real', 'affine')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def indices(a):
    return [i for i in range(P) if a >> i & 1]


def transform(a, slope, offset=0):
    return sum(1 << ((slope * j + offset) % P) for j in indices(a))


def rotate(a, j):
    j %= P
    return (a << j & ALL) | (a >> (P - j))


def product(a, b):
    c = 0
    for j in indices(b):
        c ^= rotate(a, j)
    return c


def inverse(a):
    # Extended Euclidean algorithm in F_2[Z].
    x, y = a, (1 << P) | 1
    u, v = 1, 0
    while x != 1:
        require(x != 0, 'nonunit')
        shift = x.bit_length() - y.bit_length()
        if shift < 0:
            x, y, u, v = y, x, v, u
        else:
            x ^= y << shift
            u ^= v << shift
    while u >> P:
        u = u & ALL ^ u >> P
    require(product(a, u) == 1, 'wrong ring inverse')
    return u


def counts_at_lags(word):
    return [tuple(sum((word[j] - word[(j+s) % P]) % 3 == d for j in range(P))
                  for d in range(3)) for s in range(1, P)]


def all_f(e):
    # Solve for F itself. Reality mod 2 makes F*Ebar symmetric, and
    # F*Fbar=(Ebar/E)*F^2, a linear function of the 53 individual bits.
    er = transform(e, -1)
    a, ratio = product(e, er), product(er, inverse(e))
    ad, rd, ed = (transform(x, 23) for x in (a, ratio, er))
    residual = (a ^ ad) << P
    pivots, null = {}, []
    for j in indices(ALL ^ e)[1:]:  # choose one orientation per F/G pair
        xy = rotate(er, j)
        reality = xy ^ rotate(e, -j)
        en = xy ^ rotate(ratio, 2*j)
        edec = rotate(ed, 23*j) ^ rotate(rd, 46*j)
        s = reality | (en ^ edec) << P | 1 << (2*P)
        w = 1 << j
        while s and s.bit_length() in pivots:
            t, z = pivots[s.bit_length()]
            s ^= t
            w ^= z
        if s:
            pivots[s.bit_length()] = s, w
        else:
            null.append(w)
    f = 0
    while residual:
        if residual.bit_length() not in pivots:
            return
        s, w = pivots[residual.bit_length()]
        residual ^= s
        f ^= w
    solutions = [f]
    for h in null:
        solutions += [g ^ h for g in solutions]
    for f in solutions:
        yield f, a ^ product(er, f) ^ product(f, transform(f, -1))


def stats(sets, show=False):
    out = Counter(dict.fromkeys(KEYS, 0))
    pairs = set()
    for e in sets:
        out['inputs'] += 1
        consistent = False
        for f, q in all_f(e):
            consistent = True
            require(not (f & e) and bin(f).count('1') % 2 == 0 and q == transform(q, 23),
                    'invalid digit-level linear solution')
            out['linear'] += 1
            if q == ALL:
                continue
            out['odd'] += 1
            if bin(f).count('1') != 18:
                continue
            out['balanced'] += 1
            word = [0 if e >> j & 1 else 1 if f >> j & 1 else 2 for j in range(P)]
            counts = counts_at_lags(word)
            if any(c[1] != c[2] for c in counts):
                continue
            out['real'] += 1
            copy = counts_at_lags([word[23*j % P] for j in range(P)])
            ok = all(tuple(x+y for x,y in zip(c, d)) == (34,36,36)
                     for c,d in zip(counts, copy))
            out['affine'] += ok
            if show:
                pairs.add((e, min(f, ALL ^ e ^ f), ok))
        out['consistent'] += consistent
    return out, pairs


def is_maximum(bits):
    return all(bits >= bits[j:] + bits[:j] for j in range(1, len(bits)))


def direct_orbits(w, prefix=()):
    """All exact balanced completions of the given ordinary (unpruned) prefix."""
    k = len(prefix)
    positions = [i for i in range(k) if prefix[i]]
    for suffix in combinations(range(k, 52), w-len(positions)):
        columns = positions + list(suffix)
        if sum(POW[i] for i in columns) % P:
            continue
        flag = [0] * 52
        for i in columns:
            flag[i] = 1
        if is_maximum(flag):
            yield sum(1 << POW[i] for i in columns) | int(w == 16)


def invoke(exe, args, data=None, good=True):
    proc = run([str(exe), *args], capture_output=True, text=True, input=data)
    require((proc.returncode == 0) == good, (args, proc.returncode, proc.stderr))
    return proc.stdout, proc.stderr


def parse_stats(text):
    fields = text.split()
    return Counter({k: int(fields[fields.index(k)+1]) for k in KEYS if k in fields})


def observed(binary, es):
    text, _ = invoke(binary, ['--stdin', '--show'], ''.join(f'{e}\n' for e in es))
    lines = text.splitlines()
    pairs = set()
    for line in lines[:-1]:
        _, e, _, f, _, result = line.split()
        e, f = int(e), int(f)
        pairs.add((e, min(f, ALL ^ e ^ f), bool(int(result))))
    return parse_stats(lines[-1]), pairs


def check_checkpoint(orbits):
    with TemporaryDirectory() as td:
        ck = Path(td) / 'cut.ck'
        opts = ['--solve', '--cut', '16', '--range', '0:8', '--slice', '1/3']
        _, initial = invoke(orbits, [*opts, '--checkpoint', str(ck)])
        saved = ck.read_bytes()
        _, resumed = invoke(orbits, [*opts, '--checkpoint', str(ck)])
        require(ck.read_bytes() == saved and initial.split('seconds_this')[0] ==
                resumed.split('seconds_this')[0], 'finished checkpoint replay')
        # The same search prefix processed as a narrower range yields an authentic
        # intermediate subtotal. Rewrap it under the original option signature.
        partial = Path(td) / 'partial'
        invoke(orbits, ['--solve', '--cut', '16', '--range', '0:2', '--slice', '1/3',
                        '--checkpoint', str(partial)])
        header, _, _ = saved.splitlines()
        data = partial.read_bytes().splitlines()[1]
        joined = header + b'\n' + data
        checksum = 14695981039346656037
        for b in joined:
            checksum = (checksum ^ b) * 1099511628211 % (1 << 64)
        ck.write_bytes(joined + b'\n' + str(checksum).encode() + b'\n')
        invoke(orbits, [*opts, '--checkpoint', str(ck)])
        require(ck.read_bytes() == saved, 'interrupted checkpoint replay')
        invoke(orbits, ['--count', *opts[1:], '--checkpoint', str(ck)], good=False)
        with Path(str(ck) + '.lock').open('r+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            invoke(orbits, [*opts, '--checkpoint', str(ck)], good=False)
        ck.write_bytes(saved[:-9])
        invoke(orbits, [*opts, '--checkpoint', str(ck)], good=False)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('orbits', type=Path)
    parser.add_argument('binary', type=Path)
    args = parser.parse_args()
    orbit, binary = args.orbits.resolve(), args.binary.resolve()
    # A maximal necklace prefix must be at least each suffix on the overlap.
    # Enumerate all 2^15 initial-one prefixes literally, in lexical order.
    cuts = []
    for i in range(65535, 32767, -1):
        digits = tuple(map(int, f'{i:016b}'))
        if all(digits[:16-j] >= digits[j:] for j in range(1, 16)):
            cuts.append(digits)
    output, _ = invoke(orbit, ['--list', '--cut', '16'])
    listed = [(int(i), int(v)) for i, v, bound in map(str.split, output.splitlines())]
    require(listed == [(i, sum(d << j for j, d in enumerate(c))) for i,c in enumerate(cuts)],
            'production cut table differs')
    es = []
    for i in range(8):
        expected = set(direct_orbits(16, cuts[i])) | set(direct_orbits(17, cuts[i]))
        out, _ = invoke(orbit, ['--emit', '--cut', '16', '--range', f'{i}:{i+1}'])
        emitted = list(map(int, out.splitlines()))
        require(set(emitted) == expected and len(emitted) == len(expected), ('production cut', i))
        es += emitted
    smaller = list(direct_orbits(4))
    hist = Counter(sum(transform(e, u) == e for u in POW) for e in smaller)
    mass = sum(52//u * count for u, count in hist.items())
    for cut in ('8', '20'):
        out, details = invoke(orbit, ['--emit', '--cut', cut, '--weight', '4'])
        require(sorted(smaller) == sorted(map(int, out.splitlines())), 'wrong weight-4 orbits')
        require(f'centered {mass} ' in details, 'wrong center mass')
    expected, pairs = stats(es, show=True)
    require(observed(binary, es) == (expected, pairs), 'production word-stage mismatch')
    _, details = invoke(orbit, ['--solve', '--cut', '16', '--range', '0:8'])
    integrated = parse_stats(details)
    require(all(integrated[k] == expected[k] for k in KEYS[1:]), 'integrated word test')
    print('prefixes',len(cuts),'weight-4 stabilizers',dict(sorted(hist.items())))
    print('production', len(es), {k: expected[k] for k in KEYS})
    # Symmetric real partitions and asymmetric examples, in translated and
    # dilated coordinates including 0/52 wraparound and a nonresidue slope.
    sym = 1 | sum(1 << (s*u%P) for s in (1,2,4,8) for u in (1,23,-1,-23))
    even_e, even_f = 246847664832961, 6476321058000954
    qr = sum(1 << j for j in {i*i % P for i in range(1, P)})
    require(product(even_e, qr) == even_f and not (even_e & even_f) and
            bin(even_f).count('1') == 18, 'explicit even-energy partition')
    even_parts = [f for f,q in all_f(even_e) if q == ALL]
    require(len(even_parts) == 1 and even_parts[0] in (even_f, ALL ^ even_f ^ even_e),
            'even-energy orientation')
    for e in (sym, 4235657058781184, 5390356364828696, even_e):
        masks = [transform(e,s,t) for s,t in ((1,0),(2,52),(-1,1),(23,26),(37,38))]
        golden = stats([e])[0]
        data, pairs = stats(masks, show=True)
        require(all(data[k] == 5*golden[k] for k in KEYS), 'affine covariance')
        require(observed(binary, masks) == (data,pairs), 'transformed word tests')
        print('mask',e,{k:golden[k] for k in KEYS})
    check_checkpoint(orbit)
    print('checkpoint controls passed')


if __name__ == '__main__':
    main()
