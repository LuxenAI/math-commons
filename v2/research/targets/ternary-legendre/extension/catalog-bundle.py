"""Pack, authenticate and replay the four period-53 catalogs without producer binaries."""
import argparse
from hashlib import sha256
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

HERE = Path(__file__).resolve().parent
CUTS = 8799
KINDS = {
    "real": (8, "unrestricted-v1", 5, "real", "real53_all.cpp"),
    "sf": (4, "real53-proper-subfield-v1", 8, "subfield", "real53_subfield.cpp"),
    "skew": (8, "single-skew-v1", 7, "skew", "skew-lags.cpp"),
    "even": (8, "even-windings-psd-v1", 9, "even", "even-windings53.cpp"),
}
COMMON = {"real53_catalog.hpp", "affine53_binary.cpp", "affine53_orbits.cpp"}
SOURCES = COMMON | {v[4] for v in KINDS.values()} | {
    "real53_coverage.py", "skew-coverage.py", "even-windings53.py", "real53_mates.py",
    "real53_distance.cpp", "affine53-word-receipt.json"}
REFERENCES = {f"orbit-run-{i}.{suffix}" for suffix in ("log", "ck") for i in range(8)}
NAMES = {"manifest.json"} | {"src/"+x for x in SOURCES} | {"data/"+x for x in REFERENCES} | {
    f"data/{k}-{s}.journal" for k,v in KINDS.items() for s in range(v[0])}
CAP = 512 << 20
MEMBER_CAP = 96 << 20
STAMP = (1980,1,1,0,0,0)
MODE = stat.S_IFREG | 0o644
SCHEMA = "cyclic-ternary-53-catalog-bundle-v1"
HEX = re.compile(r"[0-9a-f]{64}\Z")


def need(value, reason):
    if not value:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)+"\n").encode()


@lru_cache(maxsize=1)
def local_ref():
    # Executed exclusively from the reviewer's independently obtained checkout.
    spec = spec_from_file_location("catalog_bundle_historical", HERE/"real53_coverage.py")
    ref = module_from_spec(spec)
    spec.loader.exec_module(ref)
    return ref


def read_file(path, limit=MEMBER_CAP):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size<=limit,
         f"missing, linked or oversized input {path.name}")
    with path.open("rb") as stream:
        data = stream.read(limit+1)
    need(len(data)<=limit, "input grew beyond byte limit")
    return data


def summarize(raw, kind, s, stop, ref, strict=True):
    n,tag,nstats,_,_ = KINDS[kind]
    header = f"real53-catalog-v1 {tag} 16 -1 0 {CUTS} {s} {n}\n".encode()
    need(raw.startswith(header), f"unexpected {kind}-{s} header")
    pos = len(header)
    out = bytearray()
    rows = 0
    cuts = {}
    last = (0,)*6
    last_stats = (0,)*nstats
    for cid in range(s,stop,n):
        begin = pos
        while True:
            end = raw.find(b"\n",pos)
            need(end>=0, f"missing committed cut {cid} in {kind}-{s}")
            line = raw[pos:end]
            pos=end+1
            if line.startswith(b"word "):
                out.extend(line+b"\n")
                rows += 1
            else:
                break
        fields = line.split(b" ")
        need(len(fields)==18+nstats and fields[:2]==[b"cut",str(cid).encode()],
             f"malformed or unordered {kind}-{s} frame {cid}")
        need(ref.fnv(raw[begin:end-len(fields[-1])-1])==ref.number(fields[-1]),
             f"bad {kind}-{s} checksum at {cid}")
        values = tuple(ref.number(t) for t in fields[2:-1])
        orbit,stats = values[:6], values[15:]
        need(not any(values[6:15]), "unexpected old solver counters")
        delta = ref.orbit_delta(orbit,last)
        reflected, fourth = ref.reflected_by_cut()
        observed = delta[2]-reflected[cid] if kind=="sf" else delta[2]
        need(delta[0]==1 and delta[1]>=delta[2]>=reflected[cid] and
             delta[3]==52*delta[2]-26*reflected[cid]-13*fourth[cid] and
             stats[0]-last_stats[0]==observed and all(a>=b for a,b in zip(stats,last_stats)),
             f"invalid {kind}-{s} coverage or stabilizer counters at {cid}")
        cuts[cid] = delta
        last,last_stats=orbit,stats
    need(not strict or pos==len(raw), "unexpected extra committed or partial frame")
    journal = raw[:pos]
    return journal, bytes(out), cuts, {
        "cuts":len(cuts), "word_rows":rows, "journal_bytes":len(journal), "stdout_bytes":len(out),
        "journal_sha256":digest(journal), "stdout_sha256":digest(out)}


def builds(directory, source_hashes):
    records = {}
    for kind, (_,_,_,label,main) in KINDS.items():
        expected = COMMON | {main}
        if kind in ("even","skew"):
            expected.add("real53_all.cpp")
        binary = label+"-master"
        tokens = {}
        for row in read_file(directory/(label+"-source.txt")).decode("utf8").splitlines():
            fields = row.split(maxsplit=1)
            need(len(fields)==2 and HEX.fullmatch(fields[0]), "bad recorded build hash")
            name = Path(fields[1].strip()).name
            need(name not in tokens, "duplicate file in recorded build")
            tokens[name] = fields[0]
        need(tokens.keys()==expected|{binary}, "incomplete recorded build")
        for name in expected:
            need(tokens[name]==source_hashes[name], "producer source differs: "+name)
        if (directory/binary).exists():
            need(tokens[binary]==digest(read_file(directory/binary)), "local producer binary differs")
        records[kind] = {"sources":{name:tokens[name] for name in sorted(expected)},
                         "recorded_executable_sha256":tokens[binary]}
    return records


def inspect_data(members, stop, claimed_builds, ref, source_stdout=None):
    need(type(stop) is int and 1<=stop<=CUTS, "invalid cut endpoint")
    hashes = {}
    for name in sorted(SOURCES):
        data = members["src/"+name]
        need(data==read_file(HERE/name), "source differs from trusted checkout: "+name)
        hashes[name] = digest(data)
    need(isinstance(claimed_builds,dict) and claimed_builds.keys()==KINDS.keys(), "missing producer pins")
    for kind,record in claimed_builds.items():
        expected = COMMON | {KINDS[kind][4]}
        if kind in ("even","skew"):
            expected.add("real53_all.cpp")
        need(isinstance(record,dict) and set(record)=={"sources","recorded_executable_sha256"} and
             record["sources"]=={name:hashes[name] for name in expected} and
             isinstance(record["recorded_executable_sha256"],str) and HEX.fullmatch(record["recorded_executable_sha256"]),
             "invalid producer provenance")
    # This checks the pinned affine receipt, every stage's original reference
    # checkpoint and every detailed log line. Native-binary sidecars are absent.
    with TemporaryDirectory(prefix="catalog53-reference-") as tmp:
        root = Path(tmp)
        for name in REFERENCES:
            (root/name).write_bytes(members["data/"+name])
        historical, _, raw_count, _, _, per_cut = ref.old_reference(root)
        need(raw_count==8 and len(per_cut)==CUTS,"historical run evidence incomplete")
    canonical_cuts = None
    receipts, words = {}, {}
    for kind, (n,_,_,_,_) in KINDS.items():
        cuts = {}
        for s in range(n):
            name = f"{kind}-{s}"
            journal = members[f"data/{name}.journal"]
            _,stdout,segment,record = summarize(journal,kind,s,stop,ref)
            if source_stdout is not None:
                path = source_stdout/(name+".words")
                # Prefix mode compares only the bytes included in the snapshot.
                original = read_file(path)
                need(original==stdout if stop==CUTS else original.startswith(stdout),
                     "producer stdout disagrees with journal: "+name)
            receipts[name] = record
            words[f"data/{name}.words"] = stdout
            cuts.update(segment)
        need(set(cuts)==set(range(stop)), "incomplete or overlapping cut partition")
        need(all(v[2]==per_cut[i] for i,v in cuts.items()), "historical per-cut count differs")
        if canonical_cuts is None:
            canonical_cuts = cuts
        else:
            need(cuts==canonical_cuts,"cross-catalog cut hash or counter differs")
    if stop==CUTS:
        for s,expected in enumerate(historical):
            total = (0,)*6
            for cid in range(s,CUTS,8):
                total = ref.orbit_add(total,canonical_cuts[cid])
            need(total==expected,"historical orbit digest differs")
    manifest = {"schema":SCHEMA,"scope":"complete" if stop==CUTS else "bounded-prefix",
                "cut_stop":stop,"producers":claimed_builds,"shards":receipts,
                "sources_sha256":hashes,
                "reference_sha256":{k:digest(members["data/"+k]) for k in sorted(REFERENCES)}}
    return manifest, words


def prepare(directory, stop):
    need(type(stop) is int and 1<=stop<=CUTS, "invalid cut endpoint")
    ref = local_ref()
    members = {"src/"+name:read_file(HERE/name) for name in SOURCES}
    for name in REFERENCES:
        members["data/"+name] = read_file(directory/name)
    records = builds(directory,{k[4:]:digest(v) for k,v in members.items() if k.startswith("src/")})
    for kind,(n,*_) in KINDS.items():
        for s in range(n):
            name = f"{kind}-{s}.journal"
            raw = read_file(directory/name)
            if stop<CUTS:
                raw = summarize(raw,kind,s,stop,ref,strict=False)[0]
            members["data/"+name] = raw
    manifest,_ = inspect_data(members,stop,records,ref,source_stdout=directory)
    members["manifest.json"] = canonical(manifest)
    return members


def archive(members, method):
    out = BytesIO()
    with ZipFile(out,"w",compression=method,allowZip64=False) as z:
        for name,data in sorted(members.items()):
            info=ZipInfo(name,STAMP)
            info.create_system=3
            info.external_attr=MODE<<16
            z.writestr(info,data,compress_type=method,compresslevel=9 if method==ZIP_DEFLATED else None)
    return out.getvalue()


def decode(raw, expected):
    need(isinstance(expected,str) and HEX.fullmatch(expected) and digest(raw)==expected,
         "transport digest differs from expected published SHA-256")
    members = {}
    with ZipFile(BytesIO(raw)) as z:
        entries=z.infolist()
        need(len(entries)==len(NAMES) and {v.filename for v in entries}==NAMES and not z.comment,
             "missing, duplicate, unexpected or unsafe member name")
        need(sum(v.file_size for v in entries)<=CAP, "uncompressed bundle exceeds bound")
        for v in entries:
            need(v.orig_filename==v.filename and v.file_size<=MEMBER_CAP and v.compress_size<=CAP and
                 v.compress_type in (ZIP_STORED,ZIP_DEFLATED) and v.date_time==STAMP and
                 v.external_attr==MODE<<16 and v.create_system==3 and not v.extra and not v.comment and
                 v.flag_bits==0, "unexpected archive member type, attributes or size")
            # No archive-controlled path is opened. The fixed allowlist is the
            # full placement map. ZipFile also checks local names and member CRC.
            with z.open(v) as member:
                data=member.read(v.file_size+1)
            need(len(data)==v.file_size, "bad member length")
            members[v.filename]=data
    claimed=json.loads(members["manifest.json"])
    need(isinstance(claimed,dict) and canonical(claimed)==members["manifest.json"],
         "noncanonical or duplicate-key manifest")
    manifest,words=inspect_data(members,claimed.get("cut_stop"),claimed.get("producers"),local_ref())
    need(claimed==manifest,"manifest differs from verified data or coverage")
    return manifest,members,words


def materialize(destination, members, words):
    # The entire tree is new. All members have already passed the exact allowlist.
    destination.mkdir(exist_ok=False)
    (destination/"src").mkdir()
    (destination/"data").mkdir()
    for name,data in list(members.items())+list(words.items()):
        with (destination/name).open("xb") as f:
            f.write(data)


def audit(root, stop):
    path=root/"data"
    suffix=["--partial"] if stop<CUTS else []
    cmds=[["real53_coverage.py",path,*suffix],["skew-coverage.py",path,*suffix],
          ["even-windings53.py","--audit",path,"--reference",path,*suffix],
          ["real53_mates.py",*sorted(path.glob("real-*.words"))],
          ["real53_mates.py","--proper",*sorted(path.glob("sf-*.words"))]]
    for name,*args in cmds:
        print("Running",name,flush=True)
        subprocess.run([sys.executable,"-IB",HERE/name,*args],check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    c=p.add_subparsers(dest="which",required=True)
    build=c.add_parser("pack")
    build.add_argument("data",type=Path)
    build.add_argument("output",type=Path)
    build.add_argument("--prefix",type=int,default=CUTS,metavar="CUT_STOP")
    build.add_argument("--deflate",action="store_true",help="smaller transport, codec-independent manifest")
    verify=c.add_parser("verify")
    verify.add_argument("bundle",type=Path)
    verify.add_argument("--sha256",required=True,metavar="PUBLISHED_DIGEST")
    verify.add_argument("--extract",type=Path,metavar="NEW_DIRECTORY")
    verify.add_argument("--audit",action="store_true")
    test=c.add_parser("selftest")
    test.add_argument("data",type=Path)
    test.add_argument("--prefix",type=int,default=128)
    args=p.parse_args()
    if args.which=="selftest":
        selftest(args.data,args.prefix)
        return
    if args.which=="pack":
        members=prepare(args.data,args.prefix)
        encoded=archive(members,ZIP_DEFLATED if args.deflate else ZIP_STORED)
        with args.output.open("xb") as f:
            f.write(encoded)
        manifest=json.loads(members["manifest.json"])
        print(json.dumps({"archive_sha256":digest(encoded),"archive_bytes":len(encoded),
                          "manifest_sha256":digest(members["manifest.json"]),
                          "scope":manifest["scope"],"cut_stop":manifest["cut_stop"]},sort_keys=True))
    else:
        raw=read_file(args.bundle,CAP)
        manifest,members,words=decode(raw,args.sha256)
        with TemporaryDirectory(prefix="verified-catalog53-") as temp:
            if args.extract or args.audit:
                tree=args.extract or Path(temp)/"bundle"
                materialize(tree,members,words)
                if args.audit:
                    audit(tree,manifest["cut_stop"])
        print(json.dumps({"archive_sha256":digest(raw),"manifest_sha256":digest(members["manifest.json"]),
                          "scope":manifest["scope"],"cut_stop":manifest["cut_stop"],
                          "word_rows":sum(v["word_rows"] for v in manifest["shards"].values()),
                          "mathematical_audits_run":args.audit},sort_keys=True))


def selftest(directory,stop):
    need(1<=stop<CUTS, "selftest requires a bounded prefix")
    members=prepare(directory,stop)
    stored=archive(members,ZIP_STORED)
    compressed=archive(members,ZIP_DEFLATED)
    need(stored==archive(dict(reversed(list(members.items()))),ZIP_STORED), "nonreproducible stored bundle")
    need(compressed==archive(members,ZIP_DEFLATED), "nonreproducible local deflate")
    manifest,_,words=decode(compressed,digest(compressed))
    def rejects(fn):
        try: fn()
        except (ValueError,BadZipFile,KeyError,RuntimeError): return
        raise AssertionError("malformed archive accepted")
    def reject_members(bad):
        b=archive(bad,ZIP_STORED)
        rejects(lambda:decode(b,digest(b)))
    rejects(lambda:decode(stored,"0"*64))
    bad=dict(members)
    bad["../foreign"]=bad.pop("src/real53_all.cpp")
    reject_members(bad)
    # A symlink with an otherwise approved name must fail before any extraction.
    link = BytesIO()
    with ZipFile(link,"w") as z:
        for n,data in sorted(members.items()):
            info=ZipInfo(n,STAMP)
            info.create_system=3
            info.external_attr=((stat.S_IFLNK|0o777) if n=="src/real53_all.cpp" else MODE)<<16
            z.writestr(info, b"/outside" if n=="src/real53_all.cpp" else data)
    unsafe=link.getvalue()
    rejects(lambda:decode(unsafe,digest(unsafe)))
    bad=dict(members)
    claim=json.loads(bad["manifest.json"])
    claim["scope"]="complete"
    bad["manifest.json"]=canonical(claim)
    reject_members(bad)
    bad=dict(members)
    bad["src/real53_all.cpp"]+=b"\n"
    reject_members(bad)
    bad=dict(members)
    j="data/real-0.journal"
    bad[j]=bad[j].replace(b"cut 0 ",b"cut 1 ",1)
    reject_members(bad)
    bad=dict(members)
    claim=json.loads(bad["manifest.json"])
    claim["shards"]["even-0"]["stdout_sha256"]="0"*64
    bad["manifest.json"]=canonical(claim)
    reject_members(bad)
    with TemporaryDirectory(prefix="catalog53-stdout-control-") as name:
        root=Path(name)/"fresh"
        materialize(root,members,words)
        data=root/"data"
        nonempty=next((n for n,v in sorted(words.items()) if v), None)
        need(nonempty,"selftest prefix has no word for the corruption control; increase --prefix")
        first=root/nonempty
        first.write_bytes(b"damaged-row\n"+first.read_bytes())
        # Source stdout is checked at pack time, not reconstructed blindly.
        rejects(lambda:inspect_data(members,stop,manifest["producers"],local_ref(),data))
    print(json.dumps({"prefix":stop,"word_rows":sum(v["word_rows"] for v in manifest["shards"].values()),
                      "stored_bytes":len(stored),"deflated_bytes":len(compressed),
                      "manifest_sha256":digest(members["manifest.json"]),
                      "controls":"determinism, digest, traversal, symlink, scope, source, frame, stdout and manifest"},
                     sort_keys=True))


if __name__=="__main__":
    try: main()
    except (OSError,ValueError,BadZipFile,subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
