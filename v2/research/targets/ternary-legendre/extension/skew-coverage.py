"""Audit length-53 single-skew journals and cross-check their real rows by cut."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PRIOR_SHA = "c914b12a6bd407d71f8a90d695f9bac4142187b157185bec5e9e630577e2b747"
SKEW_SOURCE = "ddce6680db861d94c1fc6280cabfa228ef6f82d1e211cb3782deabf50f90348b"
SKEW_BINARY = "c56e795863bcb5037301165028b3df09df53dba8cac7d2e05ad78b4a62eae390"
prior_file = HERE / "real53_coverage.py"
if hashlib.sha256(prior_file.read_bytes()).hexdigest() != PRIOR_SHA:
    raise RuntimeError("wrong real-catalog audit source")
spec = importlib.util.spec_from_file_location("real_coverage_reference", prior_file)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
require, number, pop = base.require, base.number, base.pop
P, RING = base.P, base.RING
TAGS = {"real": "unrestricted-v1", "skew": "single-skew-v1"}
FIELDS = ("inputs", "symmetric_skipped", "linear", "balanced", "zero", "single", "single_peak_eligible")


def signed(raw):
    if raw.startswith(b"-"):
        x = number(raw[1:])
        require(x > 0, "noncanonical negative zero")
        return -x
    return number(raw)


@lru_cache(maxsize=4096)
def inverse(e):
    # Extended Euclid on the full binary cyclic ring. In this ring E is a unit.
    left, right = e, (1 << P) | 1
    s, t = 1, 0
    while left != 1:
        require(left and right, "17-set not invertible")
        d = left.bit_length() - right.bit_length()
        if d < 0:
            left, right, s, t, d = right, left, t, s, -d
        left ^= right << d
        s ^= t << d
    while s >> P:
        s = (s & RING) ^ (s >> P)
    return s


def gauge(e, f):
    inv = inverse(e)
    bit = 0
    while f:
        lowest = f & -f
        j = lowest.bit_length() - 1
        bit ^= (inv >> ((26 - j) % P)) & 1
        f -= lowest
    return bit


@lru_cache(maxsize=4096)
def adjacent(e):
    return tuple((base.rotate(e,s), base.rotate(e,P-s)) for s in range(1,27))


def decode(row, kind, at_cut):
    fields = row.split(b" ")
    require(len(fields) == (5 if kind == "skew" else 3) and fields[0] == b"word", "malformed word")
    e, f = map(number, fields[1:3])
    require(base.cut_for_e(e) == at_cut, "incorrect 17-set orbit or cut")
    require(f <= RING and pop(f) == 18 and not e & f and gauge(e, f) == 0,
            "invalid 18-set or incorrect F/G orientation")
    t, a = (number(fields[3]), signed(fields[4])) if kind == "skew" else (0, 0)
    require(t <= 26 and abs(a) <= 17 and (t == 0) == (a == 0) and a % 2 == 0, "invalid skew tag")
    for s, (positive, negative) in enumerate(adjacent(e), 1):
        require(pop(f & positive)-pop(f & negative) == (a if s == t else 0),
                "signed integer cross-count or lag disagrees")
    g = RING ^ e ^ f
    key = e, min(f,g)
    return key, t, a if f <= g else -a


def normalized_profile(key, t):
    e, f = key
    colors = (e, f, RING ^ e ^ f)
    return tuple(sum(pop(c & base.rotate(c, t*j % P)) for c in colors) for j in range(1,27))


def check_pair(first, second):
    def digits(record, sign):
        (e, f), lag, a = record
        w = [0 if (e >> (i*lag % P)) & 1 else (1 if (f >> (i*lag % P)) & 1 else 2)
             for i in range(P)]
        return w if (a > 0) == (sign > 0) else [(-d) % 3 for d in w]
    x, y = digits(first, 1), digits(second, -1)
    for s in range(1, P):
        counts = Counter((w[(i+s)%P] - w[i]) % 3 for w in (x,y) for i in range(P))
        require(tuple(counts[i] for i in range(3)) == (34,36,36), "profile join failed direct replay")
    return ["".join(map(str,w)) for w in (x,y)]


class Catalog:
    def __init__(self, kind):
        self.kind = kind
        self.configured = set()
        self.cuts = {}
        self.words = set()
        self.zero = defaultdict(set)
        self.amplitudes = Counter()
        self.profiles = {}
        self.singles = {}
        self.stats = Counter()
        self.files = {}
        self.tails = self.pending = 0

    def commit_words(self, rows, at_cut):
        tally = Counter()
        for row in rows:
            key, t, a = decode(row, self.kind, at_cut)
            require(key not in self.words, "duplicate word modulo class exchange")
            self.words.add(key)
            if t:
                self.amplitudes[abs(a)] += 1
                self.singles[key] = t, a
                profile = abs(a), normalized_profile(key,t)
                self.profiles.setdefault(profile,(key,t,a))
                tally["single"] += 1
                tally["single_peak_eligible"] += int(abs(a) <= 10)
            else:
                self.zero[at_cut].add(key)
                tally["zero"] += 1
        return tally

    def read(self, path, partial):
        out = base.snapshot(path.with_suffix(".words"))
        data = base.snapshot(path)
        header_end = data.find(b"\n")
        require(header_end >= 0, "incomplete journal header")
        hdr = data[:header_end].split(b" ")
        require(len(hdr) == 8 and hdr[:4] == [b"real53-catalog-v1", TAGS[self.kind].encode(), b"16", b"-1"],
                "wrong journal identity, cut depth, or weight")
        lo, hi, i, n = map(number, hdr[4:])
        require(lo <= hi <= 8799 and i < n, "invalid slice")
        ids = base.prefix_slices(lo,hi,i,n)
        require(self.configured.isdisjoint(ids), "overlapping shard declarations")
        self.configured.update(ids)
        if lo == 0 and hi == 8799 and n == 8:
            require(path.name == f"{self.kind}-{i}.journal", "filename disagrees with production slice")
        symmetric, fourth = base.reflected_by_cut()
        cols = FIELDS if self.kind == "skew" else FIELDS[:5]
        prev_orbit, prev_stats = (0,)*6, (0,)*len(cols)
        next_line = start = header_end + 1
        frames = 0
        words, emitted = [], bytearray()
        while next_line < len(data):
            end = data.find(b"\n", next_line)
            if end == -1:
                break
            line = data[next_line:end]
            next_line = end + 1
            if line.startswith(b"word "):
                words.append(line)
                continue
            parts = line.split(b" ")
            require(len(parts) == 18 + len(cols) and parts[0] == b"cut", "malformed cut record")
            require(frames < len(ids) and number(parts[1]) == ids[frames], "cut order or repeated frame")
            cid = ids[frames]
            require(base.fnv(data[start:end-len(parts[-1])-1]) == number(parts[-1]), "bad committed checksum")
            values = tuple(map(number,parts[2:-1]))
            orbit, stats = values[:6], values[15:]
            require(not any(values[6:15]), "unexpected legacy solve counters")
            delta = base.orbit_delta(orbit,prev_orbit)
            changes = tuple(a-b for a,b in zip(stats,prev_stats))
            counts = dict(zip(cols,changes))
            inputs, skipped, linear, balanced, zero = changes[:5]
            require(delta[0] == 1 and delta[1] >= inputs == delta[2] >= skipped == symmetric[cid] and
                    delta[3] == 52*inputs-26*skipped-13*fourth[cid], "cut orbit or stabilizer disagreement")
            require(all(v >= 0 for v in changes) and linear % 512 == 0 and
                    512*(inputs-skipped) <= linear <= (1<<25)*(inputs-skipped) and
                    linear >= balanced >= zero + counts.get("single",0), "invalid filter counters")
            tally = self.commit_words(words,cid)
            for label in cols[4:]:
                require(tally[label] == counts[label], "emitted words disagree with " + label)
            self.cuts[cid] = delta, changes
            self.stats.update(counts)
            for w in words:
                emitted.extend(w+b"\n")
            prev_orbit,prev_stats = orbit,stats
            frames += 1
            words.clear()
            start = next_line
        require(partial or (frames == len(ids) and start == len(data)), "incomplete journal")
        self.tails += int(start != len(data))
        if partial:
            require(emitted.startswith(out), "stdout differs from committed prefix")
            self.pending += len(emitted)-len(out)
        else:
            require(emitted == out, "stdout differs from committed records")
        self.files[path.name] = {"cuts": frames, "configured_cuts": len(ids),
                                 "journal_committed_sha256": base.digest(data[:start]),
                                 "stdout_sha256": base.digest(out)}


def summary(obj, historical, old_cut_reps, partial):
    total = (0,)*6
    matched = 0
    for i, expected in enumerate(historical):
        acc = (0,)*6
        for cid in range(i,8799,8):
            if cid not in obj.cuts:
                continue
            delta, _ = obj.cuts[cid]
            if cid in old_cut_reps:
                require(delta[2] == old_cut_reps[cid], "cut disagrees with historical representative total")
            acc = base.orbit_add(acc,delta)
        if acc[0] == expected[0]:
            require(acc == expected, "orbit size or hash disagrees with historical shard")
            matched += 1
        total = base.orbit_add(total,acc)
    complete = matched == 8 and len(obj.configured) == len(obj.cuts) == 8799
    require(partial or complete, "incomplete catalog")
    if complete:
        require(obj.stats["symmetric_skipped"] == 60115, "global reflection skips disagree")
    digest = hashlib.sha256()
    for e,f in sorted(obj.words):
        t,a = obj.singles.get((e,f),(0,0))
        digest.update(f"{e} {f} {t} {a}\n".encode())
    return {"committed_coverage": "complete" if complete else "partial", "legacy_shards_verified": matched,
            "orbit": dict(zip(base.ORBIT_KEYS,total)), "counters": dict(obj.stats),
            "absolute_amplitudes": dict(sorted(obj.amplitudes.items())), "normalized_word_sha256": digest.hexdigest(),
            "uncommitted_tails":obj.tails, "pending_stdout_bytes":obj.pending, "shards":obj.files}


def audit(directory, partial):
    reference, _, _, binaries, manifests, old_cuts = base.old_reference(directory)
    require(base.digest((HERE/"skew-lags.cpp").read_bytes()) == SKEW_SOURCE,"skew source digest disagrees")
    if (directory/"skew-master").exists():
        require(base.digest((directory/"skew-master").read_bytes()) == SKEW_BINARY,"skew executable digest disagrees")
        binaries.append("skew-master")
    if (directory/"skew-source.txt").exists():
        expected = {n:base.SOURCES[n] for n in ("real53_all.cpp","real53_catalog.hpp","affine53_orbits.cpp","affine53_binary.cpp")}
        expected.update({"skew-master":SKEW_BINARY,"skew-lags.cpp":SKEW_SOURCE})
        actual = {}
        for line in (directory/"skew-source.txt").read_text().splitlines():
            fields = line.split()
            require(len(fields)==2 and Path(fields[1]).name not in actual,"invalid skew manifest")
            actual[Path(fields[1]).name]=fields[0]
        require(actual == expected,"skew build manifest differs")
        manifests.append("skew-source.txt")
    cats, reports = {}, {}
    for kind in TAGS:
        cat = Catalog(kind)
        for path in sorted(directory.glob(f"{kind}-[0-9]*.journal")):
            try:
                cat.read(path,partial)
            except (ValueError,OSError) as exc:
                raise ValueError(f"{path.name}: {exc}") from exc
        cats[kind], reports[kind] = cat, summary(cat,reference,old_cuts,partial)
    full, skew = cats["real"], cats["skew"]
    require(full.files or skew.files,"no journal snapshots found")
    shared = full.cuts.keys() & skew.cuts.keys()
    num_zero = 0
    for cid in shared:
        require(full.cuts[cid] == (skew.cuts[cid][0],skew.cuts[cid][1][:5]),
                f"orbit or filter counters disagree on cut {cid}")
        require(full.zero.get(cid,set()) == skew.zero.get(cid,set()),f"real word lists disagree on cut {cid}")
        num_zero += len(full.zero.get(cid,()))
    pairs = []
    for key, record in skew.profiles.items():
        amp, m = key
        dual = amp, tuple(34-x for x in m)
        if key <= dual and dual in skew.profiles:
            pairs.append(check_pair(record,skew.profiles[dual]))
    return {"status": "partial snapshot; no global conclusion" if partial else "complete",
            "catalogs": reports, "verified_common_cuts":len(shared), "verified_common_zero_words":num_zero,
            "source_manifests_checked":manifests,"archived_executables_checked":binaries,
            "historical_per_cut_counts_available":len(old_cuts), "single_skew_distinct_profiles":len(skew.profiles),
            "observed_complementary_profiles":len(pairs), "direct_pair_witnesses":pairs,
            "scope":"exactly one undirected nonreal lag at period 53"}


def selftest():
    cut = 7044
    real1 = (2675167937446726,6303227432045721)
    real2 = (212536792204135,5638924463713296)
    single = (4574299437416807,3703920755280512,3,-2)
    reflected, fourth = base.reflected_by_cut()
    skipped = reflected[cut]
    inputs = skipped + 3
    orbit = [1, inputs, inputs, 52*inputs-26*skipped-13*fourth[cut], 87, 99]
    prefix = [inputs, skipped, 3*512, 400, 1]
    def fixture(kind, rows, stats=None):
        header = f"real53-catalog-v1 {TAGS[kind]} 16 -1 {cut} {cut+1} 0 1\n".encode()
        words = b"".join(("word " + " ".join(map(str,row)) + "\n").encode() for row in rows)
        if stats is None:
            stats = prefix if kind=="real" else prefix+[1,1]
        data = words + ("cut "+str(cut)+" "+" ".join(map(str,orbit+[0]*9+stats))).encode()
        return header + data + f" {base.fnv(data)}\n".encode(), words
    def rejects(action):
        try:
            action()
        except (ValueError,OSError):
            return
        raise AssertionError("incorrectly accepted damaged coverage")
    with TemporaryDirectory(prefix="skew-coverage-") as name:
        directory = Path(name)
        rp,sp = directory/"real-0.journal",directory/"skew-0.journal"
        source = [(*real1,0,0),single]
        def install(path, payload):
            data,words = payload
            path.write_bytes(data)
            path.with_suffix(".words").write_bytes(words)
        install(rp, fixture("real",[real1]))
        clean = fixture("skew",source)
        install(sp,clean)
        report = audit(directory,True)
        require(report["verified_common_cuts"]==report["verified_common_zero_words"]==1 and
                report["catalogs"]["skew"]["absolute_amplitudes"]=={2:1},"positive fixture failed")
        rejects(lambda:audit(directory,False))
        for row in [(single[0],single[1],3,2),(single[0],single[1],4,-2),
                    (single[0],single[1],0,0),(single[0],RING^single[0]^single[1],3,2),
                    (single[0],single[1],3,"-02")]:
            install(sp,fixture("skew",[source[0],row]))
            rejects(lambda:audit(directory,True))
        install(sp,fixture("skew",[(*real2,0,0),single]))
        rejects(lambda:audit(directory,True))
        install(sp,fixture("skew",source,stats=prefix+[1,0]))
        rejects(lambda:audit(directory,True))
        install(sp,fixture("skew",source+[single],stats=prefix+[2,2]))
        rejects(lambda:audit(directory,True))
        install(sp,clean)
        sp.write_bytes(clean[0][:-3]+b"0x\n")
        rejects(lambda:audit(directory,True))
        sp.write_bytes(clean[0]+b"word 123 4")
        require(audit(directory,True)["catalogs"]["skew"]["uncommitted_tails"]==1,"torn suffix")
        sp.write_bytes(clean[0])
        sp.with_suffix(".words").write_bytes(clean[1][:-2])
        require(audit(directory,True)["catalogs"]["skew"]["pending_stdout_bytes"]==2,"pending stdout")
        sp.with_suffix(".words").write_bytes(b"incorrect")
        rejects(lambda:audit(directory,True))
        install(sp,clean)
        install(directory/"skew-1.journal",clean)
        rejects(lambda:audit(directory,True))
    print("passed signed lag, gauge, per-cut, journal, live stdout, completion and duplicate controls")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path,nargs="?")
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--partial",action="store_true",help="verify only committed frames")
    args=parser.parse_args()
    try:
        if args.selftest:
            require(not args.partial and args.directory is None,"--selftest takes no other options")
            selftest()
        else:
            require(args.directory is not None,"a catalog directory is required")
            print(json.dumps(audit(args.directory,args.partial),sort_keys=True,indent=2))
    except (ValueError,OSError) as exc:
        parser.exit(1,f"coverage error: {exc}\n")


if __name__=="__main__":
    main()
