"""Check two large inputs with both sides of the central block priced separately."""
import json
from pathlib import Path

from emit import stream
from optimize import capacity
from parallel_counts import graph, minimum
from parallel_full import eci_blocks, live_scalar_graph
from parallel_nine import check, example
from parallel_reverse import verify as backward

OUT = Path('out/parallel-seam')
FILE = 'parallel_seam.json'
TARGETS = {
    'seam': (685,828,22519,12607,12600),
    'yen': (684,828,22512,12604,12597),
}


def split(label,route,size):
    parts = []
    cut = None
    for row in (OUT/f'{label}-{route}.txt').read_text().splitlines():
        e,m,h = row.split()
        w = bytes.fromhex(h)
        parts.append((int(e),int(m),w))
        size -= len(w)
        if size==0:
            cut = len(parts)
    assert cut and parts[cut-1][0]==24 and parts[cut][0]==15
    assert parts[cut-1][-1].endswith(b'\xba\xa5')
    left,right = parts[:cut],parts[cut:]
    first,second,whole = (stream(29,x) for x in (left,right,parts))
    def bits(buf):
        return [buf.get(i) for i in range(len(buf))]
    assert bits(first)+bits(second)==bits(whole)
    return len(first),len(second)


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,29,OUT,FILE) for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    assert all(row['versions']==[40,29,29] for row in data.values())
    backward(OUT)
    weights = json.loads(Path(__file__).with_name('parallel_merged.json').read_text())['weights']
    splits = {'seam':((12087,10432),(5840,6760)), 'yen':((12119,10393),(5840,6757))}
    for label in TARGETS:
        text,r = example(label,FILE)
        assert text[363:366]=='ل؛¥'
        actual = split(label,'without',460),split(label,'kanji',366)
        assert actual==splits[label]
        assert tuple(map(sum,actual))==(TARGETS[label][2],TARGETS[label][4])
        print(label,'wide prefix and suffix',actual)
        blocks = eci_blocks(text,r,live_scalar_graph(text,r))
        edges = graph(text,r,blocks)
        goal = len(r),len(text)
        price = minimum(edges,goal,weights)
        assert TARGETS[label][-1]-price==int(label=='seam')
        assert capacity(39,'L')==22496 and capacity(28,'L')==12248
        print(label,'local JS',minimum(edges,goal,{}),'merged',price,
              'above 28-L',TARGETS[label][-1]-capacity(28,'L'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
