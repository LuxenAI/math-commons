"""Negative controls for a length-59 first-sieve handoff. No search required."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ideals59 import BLOCK, ROWS
from jacobi59 import collect


def refuse(paths, partial=False):
    try:
        collect(paths, partial)
    except (ValueError, ArithmeticError):
        return
    raise AssertionError("accepted a changed handoff")


def main():
    empty = sha256(b"").hexdigest()
    with TemporaryDirectory() as d:
        path = Path(d)/"part"

        def put(obj):
            path.write_text(json.dumps(obj)+"\n", encoding="ascii")

        footer = {"start": 0, "stop": ROWS, "rows": {"character": ROWS},
                  "patterns": {"pass59": 0}, "data": empty}
        put(footer)
        refuse([path])
        footer["factors"] = empty
        footer["patterns"].update(tested=ROWS, pass3=0)
        put(footer)
        refuse([path])
        footer.update(stop=56*BLOCK, rows={"character": 56*BLOCK})
        put(footer)
        refuse([path], True)
        footer.update(stop=BLOCK, rows={"character": BLOCK})
        put(footer)
        refuse([path])
        refuse([path, path], True)
        for key, bad in (("factors", "00"), ("start", -1), ("data", "0"*64),
                         ("patterns", {"tested": 2, "pass3": 5, "pass59": 0}),
                         ("rows", {"character": BLOCK-1})):
            record = deepcopy(footer)
            record[key] = bad
            put(record)
            refuse([path], True)
    print("Ten malformed, incomplete, duplicated or unpinned handoffs rejected.")


if __name__ == "__main__":
    main()
