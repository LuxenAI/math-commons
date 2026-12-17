"""Verify fixed-payload 40-L to 29-L encodings against forward and reverse prices."""
import json
from pathlib import Path

from optimize import capacity
from parallel_nine import check
from parallel_reverse import verify as backward

OUT = Path('out/parallel-eleven')
TARGETS = {
    'first': (666,807,22531,13052,13045),
    'light': (674,820,22585,13025,13018),
    'near': (671,818,22504,13041,13034),
    'six': (672,819,22576,13049,13042),
    'five': (671,818,22614,13050,13043),
}


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,29,OUT,'parallel_eleven.json') for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    assert data['first']['versions']==[40,30,29]
    assert capacity(29,'L')==13048
    backward(OUT)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
