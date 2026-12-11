# Period 59 four-edit checkpoint 1

At revision `df3c1c19f1618fc4ca46cda5b1aedba74c3de547`, the published
coverage left 520 period-59 four-edit templates open. The [checkpoint
receipt](four-frontier-mod4-59-checkpoint-1.json) excludes another 158.
Their 222 completed leaves yielded zero modulo-four joins. This leaves
362 templates open at this checkpoint.

Both shards advanced between two reads of the checksum-verified worker
states. Shard 0 went from 83 to 87 completed templates and shard 1 from
68 to 71. Every tree in the first read was identical in the second.
The receipt contains only the newly excluded templates, in the standard
modulo-four row format. The base receipt used by the live workers stays
at its original revision.

The plain single-site solver reproduced all nine counters at the four leaves
of two newly completed templates. For shape `0.2.8.13`, phase `0235`
was an unsplit tree from shard 1, and phase `0242` was a three-way split
from shard 0. To check every tree against the base queue and replay these
two samples, run the following from this extension directory with the
search scripts and base receipt at the revision above.

```sh
bin=$(mktemp -d)
c++ -O3 -std=c++17 four-frontier-mod4.cpp -o "$bin/four-frontier-mod4"
python3 -IB - "$bin/four-frontier-mod4" <<'PY'
import json
import runpy
import sys
from pathlib import Path

batch = runpy.run_path("four-frontier-mod4-batch.py")
pending = set(batch["pending"]())
receipt = json.loads(Path("four-frontier-mod4-59-checkpoint-1.json").read_text())
sample = {("0.2.8.13", "0235"), ("0.2.8.13", "0242")}
seen = set()
replayed = set()
for row in receipt["rows"]:
    p, shape, phase = label = (row["p"], row["shape"], row["phase"])
    assert label in pending and label not in seen
    seen.add(label)
    binary = None
    if (shape, phase) in sample:
        binary = Path(sys.argv[1]).resolve()
        replayed.add((shape, phase))
    assert batch["solver"]["verify_tree"](p, shape, phase, row["tree"], (), binary) == (0, 0, 0)
assert receipt["schema"] == 1 and len(pending) == 520 and len(seen) == 158
assert replayed == sample
print(len(pending - seen), "templates remain")
PY
```
