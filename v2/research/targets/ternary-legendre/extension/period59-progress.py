"""Verify the saved fixed-row increments and matched four-edit replay markers."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory


def require(value,why):
    if not value:
        raise ValueError(why)


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode("ascii")).hexdigest()


def leaves(tree):
    if "counts" in tree:
        yield tree["counts"]
    else:
        require(len(tree["children"]) == 3, "tree arity")
        for child in tree["children"]:
            yield from leaves(child)


here = Path(__file__).resolve().parent
progress = json.loads(gzip.decompress((here/"period59-progress.json.gz").read_bytes()))
original = json.loads(gzip.decompress((here/"search-checkpoint.json.gz").read_bytes()))
packets = json.loads(original["files"]["single-batch59/manifest.json"])
batch = runpy.run_path(str(here/"fixed-row-batch.py"))
expected = {f"{g}/{k}-{i}-of-3.out" for g in packets for k in range(16,20) for i in range(3)}
expected.remove("59-1-0/18-1-of-3.out")
require(set(progress["cuts"]) == expected and len(expected)==23,"scope of new cuts")
with TemporaryDirectory() as tmp:
    for g,info in sorted(packets.items()):
        paths = []
        for key in sorted(expected):
            if not key.startswith(g+"/"):
                continue
            path = Path(tmp)/key.split("/")[1]
            raw = progress["cuts"][key]
            require(path.name.startswith("-".join(raw.splitlines()[-1].split()[1:3])+"-of-3."),
                    "cut label")
            path.write_text(raw,encoding="ascii")
            paths.append(path)
        data = batch["audit_files"](info,paths,3,complete=False)
        require(data["cuts"] == len(paths) and all(not r["second_prime_masks"] and not r["mates"]
                for r in data["rows"]), "unexpected second-prime survivor")
        print(g,"additional cuts",len(paths),"first-prime masks",
              sum(r["first_prime_masks"] for r in data["rows"]))

source = (here/"four-frontier-mod4.json").read_bytes()
require(sha256(source).hexdigest() == progress["production_sha256"], "production digest")
trees = {(r["p"],r["shape"],r["phase"]):r["tree"] for r in json.loads(source)["rows"]}
markers = progress["markers"]
require(len(markers) == len({tuple(r["label"]) for r in markers}), "duplicate label")
total = 0
for marker in markers:
    key = tuple(marker["label"])
    require(key[0]==59 and marker["plain_solver_sha256"]==progress["solver_sha256"], "replay identity")
    state = dict(schema=1,label=list(key),tree=trees[key])
    require(marker["state_sha256"]==digest(state), "replay state")
    for values in leaves(trees[key]):
        require(len(values)==9 and values[-3:]==[0,0,0], "leaf result")
        total += 1
require(progress["leaves"]==total, "leaf count")
print("replayed trees",len(markers),"leaves",total)
