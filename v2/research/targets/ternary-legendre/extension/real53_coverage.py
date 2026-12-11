"""Check two length-53 catalogs without importing either search implementation."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
P = 53
RING = (1 << P) - 1
U64 = (1 << 64) - 1
POWERS = tuple(pow(2, i, P) for i in range(52))
LABELS = ("zero", "one", "f4", "f8192")
TAGS = {"real": "unrestricted-v1", "sf": "real53-proper-subfield-v1"}
ORBIT_KEYS = ("cuts", "joined", "reps", "centered", "sumhash", "xorhash")
OLD_SHA = "d277bf15094d624d1ada53fe25db813f8bb2fe82d6ee77cfdf9a6a36a7ef59af"
SOURCES = {
    "affine53_binary.cpp": "d320a4f23acbfc7b240aa8762a54da7e23ec22b9cdde340818418ab4a139494d",
    "affine53_orbits.cpp": "bb763e678aef933e343b4f9113828ca3451498b7e4c375cf1603c30fcf18de53",
    "real53_catalog.hpp": "6d15d51b8a2f6ed829b00991dd2f729ac46a3465d0fe8d0de3887007b2525cba",
    "real53_all.cpp": "cc633a4c2cafedee7eb0e83a7e147963b9b08896fee513ac97a73a4493dbf7f3",
    "real53_subfield.cpp": "995093754f7b5f79a536b537a096403860d23bd9fe00e7e15ec6fe36b7f0b2ce",
}
BINARIES = {
    "real-master": "8db89b06f87103e01d1770d0b5e60a2a21667f43c7d77df5c6d7750ce28f5585",
    "subfield-master": "6c093192f48bf58528abad41bbe88b29edaddc2de4084a1b7fd99c3fd6a5dc31",
}
pop = getattr(int, "bit_count", lambda v: bin(v).count("1"))


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fnv(data):
    value = 14695981039346656037
    for byte in data:
        value = ((value ^ byte) * 1099511628211) & U64
    return value


def number(raw):
    require(raw.isdigit(), f"invalid unsigned integer {raw!r}")
    n = int(raw)
    require(n <= U64 and str(n).encode() == raw, "noncanonical uint64")
    return n


def snapshot(path):
    # Bounded read of an append-only live file, regardless of later appends.
    with path.open("rb") as reader:
        size = reader.seek(0, 2)
        reader.seek(0)
        data = reader.read(size)
    require(len(data) == size, f"{path.name} was truncated while reading; retry")
    return data


@lru_cache(maxsize=1)
def prefix_ids():
    # A prefix of the lexicographically greatest rotation never loses to
    # one of its own suffixes in the overlapping positions. This independently
    # reproduces the cut order, including prefixes with no accepted weight.
    result = {}
    for bits in range(65535, 32767, -1):
        s = format(bits, "016b")
        if all(s[:16 - i] >= s[i:] for i in range(1, 16)):
            result[bits] = len(result)
    require(len(result) == 8799, "cut table cardinality")
    return result


def rotate(x, jump, length=P):
    return ((x << jump) & ((1 << length) - 1)) | (x >> (length - jump))


@lru_cache(maxsize=1)
def reflected_by_cut():
    # A reflected centered 17-set is 0 and eight of the 26 opposite pairs.
    # Its logarithmic necklace is a doubled 26-bit necklace. At its maximum
    # rotation its first bit is necessarily one.
    counts = Counter()
    order4 = Counter()
    ids = prefix_ids()
    for tail in combinations(range(25), 7):
        word = (1 << 25) | sum(1 << i for i in tail)
        at = word
        for _ in range(25):
            at = rotate(at, 1, 26)
            if at > word:
                break
        else:
            at_cut = ids[word >> 10]
            counts[at_cut] += 1
            order4[at_cut] += int(rotate(word, 13, 26) == word)
    symmetric_sets = comb(26, 8)
    with_order4 = comb(13, 4)
    require(sum(order4.values()) == with_order4 // 13 == 55, "order-four orbit count")
    require(sum(counts.values()) == (symmetric_sets - with_order4) // 26 + 55 == 60115,
            "reflected orbit count")
    return counts, order4


@lru_cache(maxsize=8192)
def cut_for_e(e):
    require(e <= RING and pop(e) == 17, "invalid 17-set")
    sites = [j for j in range(P) if (e >> j) & 1]
    require(sum(sites) % P == 0, "word has uncentered 17-set")
    require(any(not (e >> (-j % P)) & 1 for j in sites), "word has a reflected 17-set")
    word = 0
    for j in POWERS:
        word = 2 * word + ((e >> j) & 1)
    require(all(word > rotate(word, shift, 52) for shift in range(1, 52)),
            "17-set is not a unique maximum necklace")
    return prefix_ids()[word >> 36]


def classify(e, f):
    require(f <= RING and pop(f) == 18 and not (f & e), "invalid 18-set")
    # Use every lag up to sign. Integer reality, not just parity, is essential.
    q = 1
    for s in range(1, 27):
        ef = pop(e & rotate(f, s))
        require(ef == pop(f & rotate(e, s)), "word fails integer reality")
        odd = (pop(e & rotate(e, s)) + ef + pop(f & rotate(f, s))) % 2
        q |= odd * ((1 << s) | (1 << (P - s)))
    require(pop((q >> 1) & ((1 << 26) - 1)) % 2 == 0, "absolute trace is nonzero")
    if q in (RING, 1):
        return ("zero" if q == RING else "one"), q
    def fixed_by(multiplier):
        return all(not ((q >> s) ^ (q >> ((s * multiplier) % P))) & 1 for s in range(1, 27))
    require(not fixed_by(4), "unexpected element of degree two")
    return ("f8192" if fixed_by(23) else "full"), q


def read_word(line, kind, at_cut):
    row = line.rstrip(b"\n").split(b" ")
    require(len(row) == (3 if kind == "real" else 7) and row[0] == b"word", "bad word record")
    e, f = map(number, row[1:3])
    require(cut_for_e(e) == at_cut, "word is assigned to the wrong cut")
    phase, q = classify(e, f)
    canon = (e, min(f, RING ^ e ^ f))
    if kind == "sf":
        require(canon[1] == f and phase in LABELS and
                row[3:6] == [b"phase", phase.encode(), b"Q"] and number(row[6]) == q,
                "subfield word label, energy, or orientation disagrees")
    return canon, phase


def orbit_add(a, b):
    return tuple(x + y for x, y in zip(a[:4], b[:4])) + ((a[4] + b[4]) & U64, a[5] ^ b[5])


def orbit_delta(now, old):
    return tuple(x - y for x, y in zip(now[:4], old[:4])) + ((now[4] - old[4]) & U64, now[5] ^ old[5])


def prefix_slices(lo, hi, i, n):
    return range(lo + (i - lo) % n, hi, n)


def old_reference(directory):
    path = HERE / "affine53-word-receipt.json"
    data = path.read_bytes()
    require(digest(data) == OLD_SHA, "historical receipt digest differs")
    receipt = json.loads(data)
    for filename, sha in SOURCES.items():
        require(digest((HERE / filename).read_bytes()) == sha, f"source digest differs: {filename}")
    records = []
    raw_checked = 0
    old_cut_reps = {}
    old_real = 0
    for i in range(8):
        record = receipt["shards"][str(i)]
        header, line, crc = (s.encode() for s in record["checkpoint"])
        original = b"\n".join((header, line, crc, b""))
        require(header == f"affine53-orbits-v1 3 16 -1 0 8799 {i} 8".encode() and
                digest(original) == record["sha256"] and fnv(header + b"\n" + line) == number(crc),
                "historical checkpoint identity")
        numbers = tuple(map(number, line.split(b" ")))
        require(len(numbers) == 16 and numbers[0] == 8799 and numbers[1] == len(range(i, 8799, 8)),
                "incomplete historical checkpoint")
        records.append(numbers[1:7])
        old_real += numbers[14]
        artifact = directory / f"orbit-run-{i}.ck"
        if artifact.exists():
            require(artifact.read_bytes() == original, f"old checkpoint {i} differs")
            raw_checked += 1
        detail = directory / f"orbit-run-{i}.log"
        if detail.exists():
            lines = detail.read_bytes().splitlines()
            ids = range(i, 8799, 8)
            require(len(lines) == len(ids) + 2, "incomplete historical per-cut log")
            require(lines[0].startswith(f"cut_depth 16 total_cuts 8799 selected_cuts {len(ids)} ".encode()),
                    "historical cut depth or shard size mismatch")
            prior = 0
            for at_cut, row in zip(ids, lines[1:-1]):
                fields = row.split()
                require(len(fields) == 6 and fields[::2] == [b"completed_cut", b"representatives", b"total"],
                        "bad historical per-cut detail")
                cut_id, gain, cumulative = map(number, fields[1::2])
                require(cut_id == at_cut and cumulative == prior + gain, "historical cut detail out of sequence")
                old_cut_reps[at_cut] = gain
                prior = cumulative
            require(prior == numbers[3], "historical per-cut total disagrees with checkpoint")
            footer = lines[-1].split()
            require(footer[0] == b"complete" and footer[1:13:2] ==
                    [b"cuts", b"joined", b"representatives", b"centered", b"sumhash", b"xorhash"] and
                    tuple(map(number, footer[2:13:2])) == numbers[1:7], "historical log footer disagrees")
    total = (0,) * 6
    for record in records:
        total = orbit_add(total, record)
    expected = tuple(receipt["totals"][k] for k in ORBIT_KEYS)
    centered = comb(53, 17) // 53
    require(total == expected and centered == total[3] and
            (centered - comb(26, 8)) // 52 + 60115 == total[2], "old orbit census mismatch")
    require(old_real == receipt["totals"]["real"] and
            old_real - receipt["real_reflection_centered"] == receipt["real_asymmetric"] == 75,
            "historical odd-real count disagrees")
    builds = []
    for name, sha in BINARIES.items():
        if (directory / name).exists():
            require(digest((directory / name).read_bytes()) == sha, f"archived executable differs: {name}")
            builds.append(name)
    manifests = []
    for sidecar, binary, source in [("real-source.txt", "real-master", "real53_all.cpp"),
                                    ("subfield-source.txt", "subfield-master", "real53_subfield.cpp")]:
        path = directory / sidecar
        if path.exists():
            expected = {name: SOURCES[name] for name in
                        (source, "affine53_binary.cpp", "affine53_orbits.cpp", "real53_catalog.hpp")}
            expected[binary] = BINARIES[binary]
            actual = {}
            for line in path.read_text().splitlines():
                fields = line.split()
                require(len(fields) == 2, "invalid source manifest entry")
                sha, name = fields[0], Path(fields[1]).name
                require(name not in actual, "duplicate source manifest entry")
                actual[name] = sha
            require(actual == expected, f"source manifest disagrees: {sidecar}")
            manifests.append(sidecar)
    return records, receipt["real_asymmetric"], raw_checked, builds, manifests, old_cut_reps


class Catalog:
    def __init__(self, kind):
        self.kind = kind
        self.configured = set()
        self.cuts = {}
        self.words = set()
        self.classes = Counter()
        self.witnesses = {}
        self.symmetric = 0
        self.pending_stdout = 0
        self.uncommitted = 0
        self.shards = {}

    def read_file(self, path, partial):
        # Capture stdout first, because a producer commits before emitting.
        actual = snapshot(path.with_suffix(".words"))
        blob = snapshot(path)
        end = blob.find(b"\n")
        require(end >= 0, "journal header incomplete")
        header = blob[:end].decode("ascii").split(" ")
        require(len(header) == 8 and header[:4] == ["real53-catalog-v1", TAGS[self.kind], "16", "-1"],
                "unexpected version, weight, or cut depth")
        lo, hi, residue, period = (number(t.encode()) for t in header[4:])
        require(0 <= lo <= hi <= 8799 and 0 <= residue < period, "invalid interval or residue class")
        ids = prefix_slices(lo, hi, residue, period)
        require(self.configured.isdisjoint(ids), "overlapping declared shards")
        self.configured.update(ids)
        reflected, order4 = reflected_by_cut()
        n = 5 if self.kind == "real" else 8
        last_orbit = (0,) * 6
        last_stats = (0,) * n
        words = []
        words_begin = end + 1
        cursor = words_begin
        stdout = bytearray()
        frames = 0
        while cursor < len(blob):
            end = blob.find(b"\n", cursor)
            if end == -1:
                break
            line = blob[cursor:end]
            cursor = end + 1
            if line.startswith(b"word "):
                words.append(line)
                continue
            fields = line.split(b" ")
            require(len(fields) == 18 + n and fields[0] == b"cut", "bad complete journal frame")
            require(frames < len(ids) and number(fields[1]) == ids[frames], "missing or repeated cut ID")
            at_cut = ids[frames]
            frames += 1
            raw = blob[words_begin:end - len(fields[-1]) - 1]
            require(fnv(raw) == number(fields[-1]), "invalid completed frame FNV")
            numbers = tuple(map(number, fields[2:-1]))
            orbit, stats = numbers[:6], numbers[15:]
            require(all(x == 0 for x in numbers[6:15]), "unexpected legacy solve counters")
            delta = orbit_delta(orbit, last_orbit)
            change = tuple(x - y for x, y in zip(stats, last_stats))
            require(orbit[0] == frames and delta[1] >= delta[2] >= 0 and all(x >= 0 for x in change),
                    "cumulative counters or join count inconsistent")
            sym = reflected[at_cut]
            require(delta[2] >= sym and delta[3] == 52 * delta[2] - 26 * sym - 13 * order4[at_cut],
                    "centered count or stabilizer sizes inconsistent")
            proper = set()
            labels = Counter()
            for w in words:
                key, label = read_word(w, self.kind, at_cut)
                require(key not in self.words, "duplicate word after swapping the two 18-sets")
                self.words.add(key)
                self.classes[label] += 1
                labels[label] += 1
                if label != "full":
                    proper.add(key)
                stdout.extend(w + b"\n")
            if self.kind == "real":
                inputs, skipped, linear, balanced, real = change
                require(inputs == delta[2] and skipped == sym and linear % 512 == 0 and
                        linear >= 512 * (inputs - skipped) and linear >= balanced >= real == len(words),
                        "unrestricted filter counters inconsistent")
            else:
                asymmetric, linear, redundant, real, *classes = change
                require(asymmetric == delta[2] - sym and redundant == 0 and linear >= real == len(words)
                        and classes == [labels[k] for k in LABELS], "subfield filter counters inconsistent")
            self.symmetric += sym
            self.cuts[at_cut] = delta
            if proper:
                self.witnesses[at_cut] = proper
            last_orbit, last_stats = orbit, stats
            words.clear()
            words_begin = cursor
        require(partial or (frames == len(ids) and words_begin == len(blob)), "incomplete journal")
        if words_begin != len(blob):
            self.uncommitted += 1
        if partial:
            require(stdout.startswith(actual), "stdout differs from committed prefix")
            self.pending_stdout += len(stdout) - len(actual)
        else:
            require(stdout == actual, "stdout differs from committed word records")
        self.shards[path.name] = {
            "cut_count": frames, "cuts_expected": len(ids),
            "journal_committed_sha256": digest(blob[:words_begin]),
            "stdout_sha256": digest(actual),
        }


def audit(directory, partial):
    reference, nonzero_expected, old_count, binaries, manifests, old_cut_reps = old_reference(directory)
    result = {}
    catalogs = []
    for kind in TAGS:
        obj = Catalog(kind)
        files = sorted(directory.glob(f"{kind}-[0-9]*.journal"))
        require(files or partial, f"no {kind} journal present")
        for path in files:
            try:
                obj.read_file(path, partial)
            except (ValueError, OSError) as e:
                raise ValueError(f"{path.name}: {e}") from e
        complete = len(obj.cuts) == len(prefix_ids())
        require(partial or (complete and len(obj.configured) == len(prefix_ids())), "incomplete cut coverage")
        total = (0,) * 6
        checked = 0
        for i, expected in enumerate(reference):
            group = (0,) * 6
            for at_cut in range(i, 8799, 8):
                if at_cut in obj.cuts:
                    if at_cut in old_cut_reps:
                        require(obj.cuts[at_cut][2] == old_cut_reps[at_cut],
                                f"{kind} representative count differs from the historical log at cut {at_cut}")
                    group = orbit_add(group, obj.cuts[at_cut])
            total = orbit_add(total, group)
            if group[0] == expected[0]:
                require(group == expected, f"{kind} legacy shard {i} aggregate differs")
                checked += 1
        controls = {}
        for e in (17649165912470, 59057052087, 8812199353310, 48796198617430, 950528893857078):
            if cut_for_e(e) not in obj.cuts:
                continue
            expected_words = {key for key, label in fixed_e_oracle(e).items()
                              if kind == "real" or label != "full"}
            observed_words = {key for key in obj.words if key[0] == e}
            require(expected_words == observed_words, f"{kind} independent fixed-E replay differs at {e}")
            controls[str(e)] = len(expected_words)
        nonzero = obj.classes["one"] + obj.classes["f8192"]
        require(nonzero <= nonzero_expected and
                (not complete or (nonzero == nonzero_expected and obj.symmetric == 60115)),
                f"{kind} asymmetric nonzero subfield count disagrees with legacy result")
        word_hash = hashlib.sha256()
        for e, f in sorted(obj.words):
            word_hash.update(f"{e} {f}\n".encode())
        result[kind] = {"normalized_word_sha256": word_hash.hexdigest(), "coverage": "complete" if complete else "partial", "orbit": dict(zip(ORBIT_KEYS, total)),
                        "reflections_skipped": obj.symmetric, "words": len(obj.words),
                        "degrees": dict(sorted(obj.classes.items())), "matched_legacy_shards": checked,
                        "independently_replayed_fixed_E": controls,
                        "stdout_bytes_pending": obj.pending_stdout, "journals_with_uncommitted_tail": obj.uncommitted,
                        "shards": obj.shards}
        catalogs.append(obj)
    full, sf = catalogs
    require(full.shards or sf.shards, "no catalog journals were found")
    common = full.cuts.keys() & sf.cuts.keys()
    count = 0
    for at_cut in common:
        require(full.cuts[at_cut] == sf.cuts[at_cut], f"catalog orbit deltas differ at cut {at_cut}")
        hits = full.witnesses.get(at_cut, set())
        require(hits == sf.witnesses.get(at_cut, set()), f"proper-subfield sets differ at cut {at_cut}")
        count += len(hits)
    status = "partial; no global conclusion" if partial else "complete"
    return {"status": status, "catalogs": result, "cross_checked_cuts": len(common),
            "cross_checked_proper_subfield_words": count, "archived_binaries_sha256_checked": binaries,
            "compilation_manifests_checked": manifests, "historical_raw_checkpoints_checked": old_count, "historical_embedded_checkpoints_checked": 8,
            "historical_per_cut_counts_available": len(old_cut_reps),
            "expected_complete_nonzero_subfield_words": nonzero_expected}


@lru_cache(maxsize=16)
def fixed_e_oracle(e):
    # Variables are the complement's individual positions. Fix one to zero
    # to break F/G symmetry and impose the even weight and cross parities.
    sites = [j for j in range(P) if not (e >> j) & 1][1:]
    rows = [(1 << len(sites)) - 1]
    for s in range(1, 27):
        row = sum(((((e >> ((j + s) % P)) ^ (e >> ((j - s) % P))) & 1) << i)
                  for i, j in enumerate(sites))
        rows.append(row)
    pivots = []
    for i in range(len(sites)):
        r = len(pivots)
        pivot = next((j for j in range(r, len(rows)) if (rows[j] >> i) & 1), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for j in range(len(rows)):
            if j != r and (rows[j] >> i) & 1:
                rows[j] ^= rows[r]
        pivots.append(i)
    directions = []
    for free in set(range(len(sites))) - set(pivots):
        bits = 1 << sites[free]
        for i, row in zip(pivots, rows):
            bits |= ((row >> free) & 1) << sites[i]
        directions.append(bits)
    require(len(directions) < 18, "fixed-E control unexpectedly large")
    mask = 0
    words = {}
    for j in range(1 << len(directions)):
        if j:
            mask ^= directions[(j & -j).bit_length() - 1]
        if pop(mask) != 18:
            continue
        if all(pop(e & rotate(mask, s)) == pop(mask & rotate(e, s)) for s in range(1, 27)):
            words[e, min(mask, RING ^ e ^ mask)] = classify(e, mask)[0]
    return words


def selftest():
    require(fnv(b"hello") == 0xa430d84680aabd0b, "published FNV-1a vector differs")
    e, f = 48796198617430, 4224944319774344
    cut = cut_for_e(e)
    proper, q = classify(e, f)
    require((proper, q) == ("f8192", 6193412843880475), "literal control disagrees")
    oracle = fixed_e_oracle(e)
    require(oracle[e, f] == proper, "complement-site oracle lost positive control")
    sym, order4 = reflected_by_cut()
    # The test journal has one legitimate word; the coverage counts are
    # synthetic, so the complete 8799-cut verifier must reject it.
    n = 1 + sym[cut]
    center = 52 * n - 26 * sym[cut] - 13 * order4[cut]

    def frame(kind, rows, stats=None, id_=cut):
        if stats is None:
            stats = ([n, sym[cut], 512, 20, len(rows)] if kind == "real"
                     else [1, len(rows), 0, len(rows), 0, 0, 0, len(rows)])
        values = [1, n, n, center, 0, 0] + [0] * 9 + stats
        row = f"cut {id_} ".encode() + b" ".join(str(i).encode() for i in values)
        body = b"".join(rows) + row
        return body + f" {fnv(body)}\n".encode()

    def rejected(fn):
        try:
            fn()
        except ValueError:
            return
        raise AssertionError("damaged or incomplete fixture was accepted")

    with TemporaryDirectory(prefix="real53-coverage-") as tmp:
        root = Path(tmp)
        paths = {}
        rows = {}
        headers = {}
        for kind in TAGS:
            paths[kind] = root / (kind + "-0.journal")
            headers[kind] = f"real53-catalog-v1 {TAGS[kind]} 16 -1 {cut} {cut+1} 0 1\n".encode()
            suffix = "" if kind == "real" else f" phase {proper} Q {q}"
            rows[kind] = f"word {e} {f}{suffix}\n".encode()
            paths[kind].write_bytes(headers[kind] + frame(kind, [rows[kind]]))
            paths[kind].with_suffix(".words").write_bytes(rows[kind])
        report = audit(root, True)
        require(report["cross_checked_cuts"] == report["cross_checked_proper_subfield_words"] == 1 and
                report["status"].startswith("partial"), "positive intersection control")
        rejected(lambda: audit(root, False))
        path, header, row = paths["sf"], headers["sf"], rows["sf"]
        good = frame("sf", [row])
        path.write_bytes(header + good + b"word 123")
        require(audit(root, True)["catalogs"]["sf"]["journals_with_uncommitted_tail"] == 1,
                "partial final transaction")
        rejected(lambda: Catalog("sf").read_file(path, False))
        path.write_bytes(header + row)
        path.with_suffix(".words").write_bytes(b"")
        require(audit(root, True)["cross_checked_cuts"] == 0, "uncommitted row counted")
        path.write_bytes(header + good)
        path.with_suffix(".words").write_bytes(row[:8])
        require(audit(root, True)["catalogs"]["sf"]["stdout_bytes_pending"] == len(row) - 8,
                "partial stdout prefix")
        path.with_suffix(".words").write_bytes(b"x")
        rejected(lambda: audit(root, True))
        path.with_suffix(".words").write_bytes(row)
        for damaged in (good[:-3] + b"x\n", frame("sf", [row], id_=cut+1), good + good,
                        frame("sf", [row.replace(b"f8192", b"one")]),
                        frame("sf", [row.replace(str(q).encode(), b"1")]),
                        frame("sf", [row], stats=[2, 1, 0, 1, 0, 0, 0, 1])):
            path.write_bytes(header + damaged)
            rejected(lambda: audit(root, True))
        path.write_bytes(header + frame("sf", []))
        path.with_suffix(".words").write_bytes(b"")
        rejected(lambda: audit(root, True))  # independent catalogs disagree
        path.write_bytes(header + good)
        path.with_suffix(".words").write_bytes(row)
        twin = root / "sf-1.journal"
        twin.write_bytes(header + good)
        twin.with_suffix(".words").write_bytes(row)
        rejected(lambda: audit(root, True))
        twin.unlink()
        twin.with_suffix(".words").unlink()
        color_swap = f"word {e} {RING ^ e ^ f}\n".encode()
        path = paths["real"]
        path.write_bytes(headers["real"] + frame("real", [rows["real"], color_swap]))
        path.with_suffix(".words").write_bytes(rows["real"] + color_swap)
        rejected(lambda: audit(root, True))
    print(f"passed journal coverage controls, 60115 reflected orbits; fixed-E oracle found {len(oracle)} words "
          f"and {sum(v != 'full' for v in oracle.values())} proper-subfield words")


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--selftest", action="store_true", help="exercise the word and corruption controls")
    arg.add_argument("directory", nargs="?", type=Path, help="directory containing real-*.journal, sf-*.journal and .words")
    arg.add_argument("--partial", action="store_true", help="verify only complete frames from live shards")
    args = arg.parse_args()
    try:
        if args.selftest:
            require(args.directory is None and not args.partial, "--selftest takes no other options")
            selftest()
            return
        require(args.directory is not None, "a catalog directory is required")
        report = audit(args.directory, args.partial)
    except (OSError, ValueError) as e:
        arg.exit(1, f"coverage error: {e}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
