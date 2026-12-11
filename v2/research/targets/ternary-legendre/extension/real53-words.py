"""Pack or verify the portable catalog of asymmetric real period-53 rows."""
import argparse
import gzip
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE/"real53-words.txt.gz"
ROWS = 224243
LOGICAL_SHA256 = "7df25df93ba2026f95ae68a92153e78c12e965ebdea783fb42507a9a3eb3cd3a"
MASK = (1<<53)-1


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse(row):
    tag, e, f = row.split()
    need(tag==b"word", "unknown record")
    e,f = int(e),int(f)
    need(0<=e<=MASK and 0<=f<=MASK and not(e&f) and
         bin(e).count("1")==17 and bin(f).count("1")==18, "invalid masks")
    return e, min(f,MASK^e^f)


def verify(stream, destination=None):
    logical = sha256()
    count = 0
    prev = (-1,-1)
    extracted = bytearray() if destination else None
    for row in stream:
        key = parse(row)
        need(prev<key and count<ROWS, "duplicate, unordered or extraneous row")
        e,f = key
        normalized = f"{e} {f}\n".encode("ascii")
        need(row == b"word "+normalized, "noncanonical encoding")
        logical.update(normalized)
        if extracted is not None:
            extracted.extend(row)
        prev = key
        count += 1
    need(count==ROWS and logical.hexdigest()==LOGICAL_SHA256, "coverage digest mismatch")
    if extracted is not None:
        with destination.open("xb") as out:
            out.write(extracted)
    print("verified real rows",count,"normalized SHA-256",logical.hexdigest())


def build(root, archive):
    inputs = [root/f"real-{j}.words" for j in range(8)]
    rows = []
    for source in inputs:
        with source.open("rb") as stream:
            rows.extend(parse(line) for line in stream)
    rows.sort()
    need(len(rows)==len(set(rows))==ROWS,"incomplete or overlapping input")
    content = [f"word {e} {f}\n".encode("ascii") for e,f in rows]
    verify(content)
    with archive.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb",mtime=0) as out:
        out.writelines(content)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-shards",type=Path,help="regenerate from the eight completed real-*.words shards")
    parser.add_argument("--archive",type=Path,default=ARCHIVE)
    parser.add_argument("--extract",type=Path,help="new plain-text destination for the standalone matchers")
    args=parser.parse_args()
    if args.from_shards:
        build(args.from_shards,args.archive)
    with gzip.open(args.archive,"rb") as stream:
        verify(stream,args.extract)
