"""Rational Fourier certificates and fixed-class controls for even-windings53.cpp."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
import json
from functools import cache
from pathlib import Path
import re
import subprocess

P = 53
RING = (1 << P) - 1
if not __debug__:
    raise RuntimeError("run certificates without Python optimization")
DEFAULT_MASKS = [2357782523308306, 1163876566152201, 738923795482386,
                 845032982716805, (1 << 17) - 1]


def atan_interval(q, bits):
    total = Fraction(0)
    for j in range(bits + 1):
        term = Fraction((-1)**j, (2*j+1) * q**(2*j+1))
        other = total + term
        if abs(term) < Fraction(1, 1 << (bits + 10)):
            return min(total, other), max(total, other)
        total = other
    raise ArithmeticError("atan enclosure")


def pi_interval(bits):
    a, b = atan_interval(5, bits)
    c, d = atan_interval(239, bits)
    den = 1 << (bits + 8)
    lo = (16*a - 4*d) * den
    hi = (16*b - 4*c) * den
    return Fraction(lo.__floor__(), den), Fraction(hi.__ceil__(), den)


def taylor(x, sine, bits):
    term = x if sine else Fraction(1)
    total = term
    n = int(sine)
    while True:
        term *= -x*x / ((n+1)*(n+2))
        if abs(term) < Fraction(1, 1 << (bits + 8)):
            return min(total, total+term), max(total, total+term)
        total += term
        n += 2


@cache
def root_table(bits):
    """Round roots on an integer grid, using rational monotone enclosures."""
    precision = bits + 4
    while True:
        table = rounded_at(bits, precision)
        if table is not None:
            return table
        precision *= 2


def rounded_at(bits, precision):
    lo, hi = pi_interval(precision)
    scale = 1 << bits
    half = []
    for j in range(80):
        reflected = 4*j > 159
        r = Fraction(159-2*j if reflected else 2*j, 159)
        # Both angular endpoints are in [0,pi/2]. Cos decreases, sin increases.
        cmin = taylor(r*hi, False, precision)[0]
        cmax = taylor(r*lo, False, precision)[1]
        smin = taylor(r*lo, True, precision)[0]
        smax = taylor(r*hi, True, precision)[1]
        x, y = round(cmin*scale), round(smin*scale)
        if x != round(cmax*scale) or y != round(smax*scale):
            return None
        half.append((-x if reflected else x, y))
    return tuple(half + [(x, -y) for x, y in reversed(half[1:])])


def weight(mask):
    return bin(mask).count("1")


def positions(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length() - 1
        mask ^= b


def digits(e, f):
    if (e | f) & ~RING or e & f or weight(e) != 17 or weight(f) != 18:
        raise ValueError("invalid class masks")
    return [0 if e >> j & 1 else 1 if f >> j & 1 else 2 for j in range(P)]


def psd(e, f):
    """Exact ceiling decision using the original three-digit DFT, independent of the lens."""
    w = digits(e, f)
    pending = list(range(1, P))
    bits = 24
    while pending:
        scale = 1 << bits
        roots = root_table(bits)
        remaining = []
        # 53 grid vectors incur Euclidean error at most 53/sqrt(2) < 38.
        # Compare (||rounded|| +/- 38)^2 with 108*scale^2, without sqrt.
        target = 108 * scale * scale
        for k in pending:
            x = y = 0
            for j, color in enumerate(w):
                a, b = roots[(3*j*k+53*color) % 159]
                x += a
                y += b
            norm = x*x+y*y
            diff = norm + 38**2 - target
            if norm >= 38**2 and diff > 0 and diff*diff > 4*38**2*norm:
                return False
            if diff >= 0 or diff*diff <= 4*38**2*norm:
                remaining.append(k)
        pending = remaining
        bits *= 2
    return True


def fixed_class(e):
    """Eliminate literal site variables with one forced zero to quotient color exchange."""
    sites = list(positions(RING ^ e))[1:]
    assert len(sites) == 35
    rows = [(1 << 35) - 1]  # even F
    for s in range(1, 27):
        row = sum(((((e >> ((j+s) % P)) ^ (e >> ((j-s) % P))) & 1) << i)
                  for i, j in enumerate(sites))
        rows.append(row)
    pivots = {}
    for row in rows:
        while row:
            j = row.bit_length()-1
            if j not in pivots:
                pivots[j] = row
                break
            row ^= pivots[j]
    free = [j for j in range(35) if j not in pivots]
    if len(free) > 12:
        raise ValueError("literal control exceeds bounded dimension")
    output = {}
    for mask in range(1 << len(free)):
        v = sum(((mask >> i) & 1) << j for i, j in enumerate(free))
        for j, row in sorted(pivots.items()):
            if weight(v & row) % 2:
                v |= 1 << j
        if weight(v) != 18:
            continue
        f = sum(1 << sites[j] for j in positions(v))
        if psd(e, f):
            w = digits(e, f)
            delta = []
            for s in range(1, 27):
                steps = [(w[(j+s) % P]-w[j]) % 3 for j in range(P)]
                winding, rem = divmod(steps.count(1)-steps.count(2), 3)
                assert rem == 0 and winding % 2 == 0
                delta.append(winding)
            output[min(f, RING ^ e ^ f)] = sum(d != 0 for d in delta)
    return output


def oriented_profile(e, f):
    return profile_digits(digits(e, f))


def profile_digits(w):
    n = len(w)
    out = [(n, 0)]
    for s in range(1, n):
        steps = [(w[(i+s) % n]-w[i]) % 3 for i in range(n)]
        winding, rem = divmod(steps.count(1)-steps.count(2), 3)
        assert not rem and not winding % 2
        out.append((steps.count(0), winding))
    return out


RESIDUES = sum(1 << (j*j % P) for j in range(1,27))


def primitive_zero(profile, e, f):
    parity = all((m-17-d) % 4 == 0 for m,d in profile[1:27])
    # The quadratic-residue period is a nontrivial cube root in F_(2^52).
    # Q and its nonresidue conjugate add to J+1 and have even augmentation.
    q_times_e = 0
    for j in positions(e):
        q_times_e ^= ((RESIDUES << j) & RING) | (RESIDUES >> (P-j))
    independent = q_times_e in (f, RING ^ e ^ f)
    assert parity == independent, "primitive-zero tests disagree"
    return parity


def canonical(profile):
    # Extending by the negatives of the winding picks up all 52 unit dilations.
    # Two-byte tokens keep agreement and signed winding together under rotation.
    n = len(profile)  # 2 generates the units for both supported control and target primes.
    tokens = bytes(value for i in range(n-1)
                   for m, d in [profile[pow(2, i, n)]] for value in (m, d+17))
    doubled = tokens+tokens
    return min(doubled[2*j:2*j+n-1] for j in range(n-1))


def direct_pair(e, f, other_e, other_f, multiplier):
    a = digits(e, f)
    raw_b = digits(other_e, other_f)
    b = [raw_b[multiplier*i % P] for i in range(P)]
    direct_digits(a, b)
    return ["".join(map(str, w)) for w in (a,b)]


def direct_digits(a,b):
    n = len(a)
    h = (n+1)//3
    for s in range(1, n):
        counts = [0, 0, 0]
        for w in (a, b):
            for i in range(n):
                counts[(w[(i+s) % n]-w[i]) % 3] += 1
        if counts != [2*h-2, 2*h, 2*h]:
            raise ValueError("signed-profile join fails literal word replay")


class Join:
    def __init__(self):
        self.known = {}
        self.pairs = {}
        self.real = 0
        self.primitive_zero = 0
        self.count = 0

    def add(self, e, f, profile):
        self.count += 1
        self.real += all(d == 0 for _, d in profile)
        self.primitive_zero += primitive_zero(profile,e,f)
        if any(m > 34 for m, _ in profile[1:]):
            return
        key = canonical(profile)
        self.known.setdefault(key, (e, f))
        dual = [(34-m, -d) for m, d in profile]
        opposite = canonical(dual)
        other = self.known.get(opposite)
        if other is not None:
            pair_key = min(key, opposite)
            if pair_key in self.pairs:
                return
            partner = oriented_profile(*other)
            multiplier = next(u for u in range(1, P)
                              if all(partner[u*s % P] == dual[s] for s in range(1, P)))
            self.pairs[pair_key] = direct_pair(e, f, *other, multiplier)


def mates(file):
    join = Join()
    for raw in Path(file).read_text().splitlines():
        label, es, fs, winding_count = raw.split()
        e, f = int(es), int(fs)
        assert label in ("pass", "boundary")
        if not psd(e, f):
            assert label == "boundary"
            continue
        profile = oriented_profile(e, f)
        assert sum(d != 0 for _, d in profile[1:27]) == int(winding_count)
        join.add(e,f,profile)
    print("individual PSD passes checked", join.count, "matched profile pairs", len(join.pairs))
    for witness in join.pairs.values():
        print(*witness)


HERE = Path(__file__).resolve().parent
RUNNER_SHA = "07ef425414cffba8e10448f50e6b6dc638f812eff1f91e75b5488a0c91ae420f"
CHECKER_SHA = "fa82d867fd0bb65705ed770639a2d103e60503e2702c4771c008b48498145401"
COUNTERS = ("inputs","symmetric_skipped","E_pass","kernel","balanced","paired_probes",
            "certified","boundary","zero_winding")


@cache
def prior():
    path = HERE / "skew-coverage.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != CHECKER_SHA:
        raise ValueError("unexpected prior checker")
    spec = importlib.util.spec_from_file_location("even53_skew_reference", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frames(path, kind, partial, seen, receipts):
    ref = prior().base
    need = ref.require
    stdout, data = ref.snapshot(path.with_suffix(".words")), ref.snapshot(path)
    pos = data.find(b"\n")
    need(pos >= 0, "truncated header")
    header = data[:pos].split(b" ")
    tags = {"even":"even-windings-psd-v1", "real":"unrestricted-v1", "skew":"single-skew-v1"}
    need(len(header) == 8 and header[:4] ==
         [b"real53-catalog-v1",tags[kind].encode(),b"16",b"-1"], "invalid journal signature")
    lo,hi,i,n = map(ref.number, header[4:])
    need(n > 0 and i < n and lo <= hi <= 8799, "invalid declared range")
    ids = ref.prefix_slices(lo,hi,i,n)
    need(seen.isdisjoint(ids), "overlapping shard declarations")
    seen.update(ids)
    if lo == 0 and hi == 8799 and n == 8:
        need(path.name == f"{kind}-{i}.journal", "filename disagrees with slice")
    count = {"even":9,"real":5,"skew":7}[kind]
    start = read = pos+1
    committed = out = 0
    words = []
    prev_orbit, prev_stats = (0,)*6, (0,)*count
    while read < len(data):
        end = data.find(b"\n", read)
        if end == -1:
            break
        line = data[read:end]
        read = end+1
        if line.startswith(b"word "):
            words.append(line)
            continue
        parts = line.split(b" ")
        need(len(parts) == 18+count and parts[0] == b"cut", "malformed cut")
        need(committed < len(ids) and ids[committed] == ref.number(parts[1]), "wrong cut order")
        need(ref.fnv(data[start:end-1-len(parts[-1])]) == ref.number(parts[-1]), "invalid frame checksum")
        values = tuple(map(ref.number, parts[2:-1]))
        need(not any(values[6:15]), "unexpected legacy solve counters")
        orbit, stats = values[:6],values[15:]
        delta = ref.orbit_delta(orbit,prev_orbit)
        diff = tuple(x-y for x,y in zip(stats,prev_stats))
        cid = ids[committed]
        reflected, fourth = ref.reflected_by_cut()
        need(all(x>=0 for x in diff) and delta[0] == 1 and delta[1] >= delta[2] == diff[0] and
             diff[1] == reflected[cid] and delta[3] == 52*diff[0]-26*diff[1]-13*fourth[cid],
             "invalid orbit or monotone counts")
        for row in words:
            # Live stdout can have flushed only part of a committed transaction.
            chunk = row+b"\n"
            if out < len(stdout):
                ncompare = min(len(chunk), len(stdout)-out)
                need(stdout[out:out+ncompare] == chunk[:ncompare], "stdout/journal divergence")
            out += len(chunk)
        yield cid, delta, diff, words
        words = []
        start = read
        prev_orbit, prev_stats = orbit, stats
        committed += 1
    need(out >= len(stdout), "stdout ahead of committed frames")
    need(partial or (committed == len(ids) and out == len(stdout) and start == len(data)),
         "unfinished cut coverage or stdout")
    receipts[path.name] = {"cuts":committed, "configured":len(ids), "pending_stdout_bytes":out-len(stdout),
                           "uncommitted_tail":len(data)-start, "committed_sha256":ref.digest(data[:start]),
                           "stdout_sha256":ref.digest(stdout)}


def audit(directory, partial, reference):
    sk = prior()
    ref, need = sk.base, sk.require
    historical, _, _, _, _, old_reps = ref.old_reference(directory)
    need(ref.digest((HERE/"even-windings53.cpp").read_bytes()) == RUNNER_SHA, "runner source changed")
    manifest = {}
    for key in ("even-master", "even-source.txt"):
        if (directory/key).exists():
            manifest[key] = ref.digest((directory/key).read_bytes())
    if (directory/"even-source.txt").exists():
        lines = [row.split() for row in (directory/"even-source.txt").read_text().splitlines()]
        need(all(len(x)==2 for x in lines), "malformed build manifest")
        entries = {Path(file).name:sha for sha,file in lines}
        expect = {k:ref.SOURCES[k] for k in ("affine53_binary.cpp","affine53_orbits.cpp",
                                             "real53_catalog.hpp","real53_all.cpp")}
        expect["even-windings53.cpp"] = RUNNER_SHA
        if "even-master" in manifest:
            expect["even-master"] = manifest["even-master"]
        need(len(lines)==len(entries) and expect == entries,"build manifest mismatch")
    seen, cuts, receipts = set(), {}, {}
    emitted, low, histogram = set(), {}, Counter()
    totals = Counter()
    join = Join()
    for path in sorted(directory.glob("even-*.journal")):
        for cid,orbit,stats,rows in frames(path,"even",partial,seen,receipts):
            cuts[cid] = orbit
            inputs, skipped, allowed, linear, balanced, probes, certified, boundary, zero = stats
            need(allowed<=inputs-skipped and 512*allowed<=linear<= (1<<25)*allowed and linear%512==0 and
                 certified+boundary<=balanced<=linear and balanced<=probes<=26*balanced and
                 certified+boundary ==len(rows) and zero<=len(rows), "invalid spectral counters")
            if cid in old_reps:
                need(old_reps[cid]==inputs, "historical per-cut representative count differs")
            actual_cert = actual_real = 0
            checked_low = set()
            for row in rows:
                fields = row.split(b" ")
                need(len(fields)==5 and fields[0]==b"word", "bad candidate row")
                e,f,support,settled = map(ref.number,fields[1:])
                need(ref.cut_for_e(e)==cid and f<=RING and not e&f and weight(f)==18 and
                     sk.gauge(e,f)==0 and settled<=1, "bad masks, gauge, cut or certificate tag")
                need((e,f) not in emitted, "duplicate candidate word")
                emitted.add((e,f))
                profile = oriented_profile(e,f)
                h = sum(d!=0 for _,d in profile[1:27])
                need(h==support, "winding count mismatch")
                actual_cert += settled
                actual_real += h==0
                passed = psd(e,f)
                need(passed or not settled, "incorrectly certified PSD pass")
                if passed:
                    join.add(e,f,profile)
                    histogram[h]+=1
                    if h<=1:
                        checked_low.add((e,f))
            need((actual_cert, actual_real)==(certified,zero), "emitted counters disagree")
            if checked_low:
                low[cid]=checked_low
            totals.update(dict(zip(COUNTERS,stats)))
    need(receipts, "no PSD journals")
    checked_shards = 0
    for i,expected in enumerate(historical):
        acc = (0,)*6
        for cid in range(i,8799,8):
            if cid in cuts:
                acc=ref.orbit_add(acc,cuts[cid])
        if acc[0]==expected[0]:
            need(acc==expected, "historical eight-way orbit digest differs")
            checked_shards+=1
    complete = len(seen)==len(cuts)==8799 and checked_shards==8
    need(partial or complete, "incomplete orbit census")
    common = {}
    if reference:
        for kind in ("real","skew"):
            checked = configured = 0
            others, detail = set(), {}
            for path in sorted(reference.glob(f"{kind}-*.journal")):
                for cid,orbit,stats,rows in frames(path,kind,partial,others,detail):
                    configured+=1
                    if cid not in cuts:
                        continue
                    need(orbit==cuts[cid], "independent catalog cut/hash differs")
                    expected = set()
                    for row in rows:
                        fields = row.split(b" ")
                        need(len(fields)==(5 if kind=="skew" else 3) and fields[0]==b"word",
                             "malformed prior candidate row")
                        e,f=map(ref.number,fields[1:3])
                        if psd(e,f):
                            expected.add((e,f))
                    actual = low.get(cid,set())
                    if kind == "real":
                        actual = {r for r in actual if all(d==0 for _,d in oriented_profile(*r))}
                    need(actual==expected, f"independent {kind} signed-word subset differs on cut {cid}")
                    checked+=1
            if configured:
                common[kind] = checked
                need(partial or checked==8799, "incomplete reference cross-check")
        need(common, "reference directory contains no real or skew journal")
    word_hash=hashlib.sha256()
    for e,f in sorted(emitted):
        word_hash.update(f"{e} {f}\n".encode())
    return {"status":"partial snapshot; no global conclusion" if partial else "complete",
            "cuts":len(cuts), "historical_shards_verified":checked_shards, "prior_common_cuts":common,
            "historical_per_cut_counts_available":len(old_reps), "candidates_sha256":word_hash.hexdigest(),
            "source_sha256":RUNNER_SHA, "artifacts":manifest, "shards":receipts, "counters":dict(totals),
            "PSD_passes":join.count, "primitive_zero_PSD_passes":join.primitive_zero, "support_histogram":dict(sorted(histogram.items())),
            "observed_complementary_profiles":len(join.pairs), "literal_pair_witnesses":list(join.pairs.values())}



def check(binary):
    code = Path(__file__).with_suffix(".cpp").read_text()
    table = root_table(24)
    for name, n in (("cosine", 0), ("sine", 1)):
        raw = re.search(rf"constexpr int {name}\[80\]=\{{(.*?)\}};", code, re.S)
        assert raw and list(map(int, re.findall(r"-?\d+", raw[1]))) == [r[n] for r in table[:80]]
    print("rounded constants checked 160")
    x = list(map(int, "01112012202"))
    y = list(map(int, "02221021101"))
    direct_digits(x,y)
    pa,pb = profile_digits(x),profile_digits(y)
    dual = [(6-m,-d) for m,d in pa]
    assert canonical(pb) == canonical(dual)
    for u in range(1,11):
        assert canonical(profile_digits([(-y[u*i%11])%3 for i in range(11)])) == canonical(dual)
    # Destroy one independent skew sign even though every component magnitude stays fixed.
    example = oriented_profile(2357782523308306, 5084252800287785)
    bad = list(example)
    lag = next(s for s in range(1,27) if bad[s][1])
    for s in (lag,53-lag):
        bad[s] = (bad[s][0],-bad[s][1])
    assert canonical(bad) != canonical(example)
    e, f = 704446791368785, 4601478495348354
    assert primitive_zero(oriented_profile(e,f), e,f)
    assert not primitive_zero(example,2357782523308306,5084252800287785)
    print("length-11 mate, global/local skew sign and primitive-zero controls passed")
    for e in DEFAULT_MASKS:
        if e == (1 << 17)-1:
            # A consecutive arc has large low-frequency mass. The C++ bound
            # rejects the whole class. Prove it from the rounded E differences.
            z = [(table[(3*j+53) % 159], table[(3*j+106) % 159]) for j in positions(e)]
            dx, dy = (sum(a[t]-b[t] for a,b in z) for t in range(2))
            assert dx*dx+dy*dy > (12*(1 << 24)+25)**2
            wanted = {}
        else:
            wanted = fixed_class(e)
        rows = subprocess.run([binary, "--mask", str(e), "--show"], capture_output=True,
                              text=True, check=True).stdout.splitlines()
        actual = {}
        for row in rows:
            label, e1, f1, support = row.split()
            f = int(f1)
            assert int(e1) == e and label in ("pass", "boundary")
            if label == "boundary" and not psd(e, f):
                continue
            key = min(f, RING ^ e ^ f)
            assert key not in actual
            actual[key] = int(support)
        assert actual == wanted, (e, actual, wanted)
        print("verified fixed class", e, "accepted", len(actual), "supports", sorted(actual.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--audit", type=Path, metavar="CATALOG_DIR")
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--reference", type=Path, metavar="PRIOR_JOURNALS")
    grp.add_argument("--selftest", metavar="BINARY")
    grp.add_argument("--match", metavar="PILOT_ROWS")
    grp.add_argument("--decision", type=int, nargs=2, metavar=("E", "F"))
    args = parser.parse_args()
    if (args.partial or args.reference) and not args.audit:
        parser.error("--partial and --reference require --audit")
    if args.audit:
        print(json.dumps(audit(args.audit, args.partial, args.reference),indent=2,sort_keys=True))
    elif args.selftest:
        check(args.selftest)
    elif args.match:
        mates(args.match)
    else:
        print("pass" if psd(*args.decision) else "reject")
