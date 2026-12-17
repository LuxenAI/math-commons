"""Nine more fixed payloads targeting a smaller price within 30-L."""
import json
from pathlib import Path

from parallel_nine import check
from parallel_reverse import verify as backward

OUT = Path('out/parallel-low')
TARGETS = {
    'repair': (670,808,22521,13644,13637),
    'flex':   (671,809,22526,13620,13613),
    'tree':   (675,811,22499,13524,13517),
    'two':    (673,813,22498,13470,13463),
    'joint':  (673,818,22559,13376,13369),
    'other':  (670,814,22624,13380,13373),
    'best':   (672,820,22511,13360,13353),
    'short':  (672,821,22526,13324,13317),
    'triple': (672,821,22558,13324,13317),
}


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,30,OUT,'parallel_low.json') for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    backward(OUT)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
