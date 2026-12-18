"""Check the offline frontier, including stepped prices and embedded downloads."""
from base64 import b64decode
from csv import DictReader
from json import loads
from subprocess import check_output
from unittest import TestCase
from zipfile import ZipFile

from native_frontier_atlas import BOUNDS, DATA, FILES, PAGE
from optimize import capacity

# Exercise the actual embedded program using just the DOM calls it makes.
STUB = """
const assert=require('node:assert/strict');
const html=require('node:fs').readFileSync(process.argv[2],'utf8');
const elements={};
const element=id=>elements[id]??=( {
  style:{},clientWidth:278,clientHeight:165,
  setAttribute(k,v){this[k]=v},replaceChildren(...v){this.children=v},
  getBoundingClientRect(){return {left:0}}
});
const document={getElementById:element}, window={addEventListener(){}};
function Option(label,value){this.label=label;this.value=value}
element('levels').children=Array.from('LMQH',textContent=>({textContent,setAttribute(){}}));
element('data').textContent=html.split('id="data">')[1].split('</script>')[0];
"""

CHECK = """
assert.equal(get('move').textContent,'39-L → 25-L');
assert.equal(get('budget').textContent,498);
assert.equal(get('price').textContent,'10,196');
chart.onclick({clientX:chart.clientWidth-17});
assert.equal(get('budget').textContent,504);
assert.equal(get('price').textContent,'10,124');
let limits=0,records=0,downloads=new Set();
for(const b of buttons){
  b.onclick();
  for(const opt of version.children){
    version.value=opt.value;version.onchange();records++;
    const key=b.textContent+'-'+opt.value, item=data[key];
    assert.equal(item,row);
    assert.equal(get('budget').textContent,item.points[0].n);
    assert.equal(range.max-range.min+1,item.prices.length);
    assert.equal(range.disabled,item.prices.length===1);
    for(const [offset,y] of item.prices.entries()){
      const n=item.points[0].n+offset;
      range.value=n;range.oninput();limits++;
      const p=item.points.find(t=>t.bits===y);
      assert(p.n<=n);
      assert.equal(get('price').textContent,y.toLocaleString('en-US'));
      assert.equal(get('budget').textContent,n);
      assert.equal(get('scope').textContent.includes('exact at any'),item.lower[offset]===y);
      assert.equal(get('scope').textContent.includes('also proved'),item.length===item.points[0].n);
      assert(get('rows').innerHTML.includes(item.lower[offset].toLocaleString('en-US')));
      assert(!chart.innerHTML.includes('NaN'));
      assert.equal(chart.innerHTML.split('<circle ').length-1,item.prices.length);
      for(const [el,attr,suffix] of [['input','input','.txt'],['aPNG','aligned','-aligned.png'],['bPNG','best','-best.png']]){
        const link=get(el);
        assert.equal(link.download,key+'-'+p.n+suffix);
        assert.equal(link.href.split(',')[1],p[attr]);
        downloads.add(link.download);
      }
    }
    get('last').onclick();assert.equal(get('budget').textContent,item.points.at(-1).n);
    get('first').onclick();assert.equal(get('budget').textContent,item.points[0].n);
  }
}
console.log(records,limits,downloads.size);
"""


class FrontierAtlas(TestCase):
    def test_images_and_inputs(self):
        page = PAGE.read_text(encoding='utf8')
        data = loads(page.split('id="data">')[1].split('</script>')[0])
        table = b64decode(page.split('data:text/csv;base64,')[1].split('"')[0])
        self.assertEqual(table,DATA.read_bytes())
        proof = b64decode(page.split('data:text/csv;base64,')[2].split('"')[0])
        self.assertEqual(proof,BOUNDS.read_bytes())
        controls = 0
        with ZipFile(FILES) as z,DATA.open(encoding='ascii') as f:
            for row in DictReader(f):
                e,v,u = row['level'],int(row['aligned_version']),int(row['minimum_version'])
                key = f'{e}-{v}'
                entry = data.pop(key)
                self.assertEqual((entry['e'],entry['v'],entry['u']),(e,v,u))
                self.assertEqual(entry['limit'],capacity(u,e))
                prices = list(map(int,row['prices_by_limit'].split()))
                self.assertEqual(prices,entry['prices'])
                expected = [(n,y) for n,y in enumerate(prices,int(row['minimum_cells']))
                            if n-int(row['minimum_cells'])==prices.index(y)]
                self.assertEqual([(p['n'],p['bits']) for p in entry['points']],expected)
                for p in entry['points']:
                    controls += 1
                    name = key+'-'+str(p['n'])
                    for attr,suffix in (('aligned','-aligned.png'),('best','-best.png'),('input','.txt')):
                        self.assertEqual(b64decode(p[attr]),z.read(name+suffix))
        self.assertFalse(data)
        self.assertEqual(controls,659)

    def test_controls(self):
        page = PAGE.read_text(encoding='utf8')
        script = page.split('<script>')[1].split('</script>')[0]
        actual = check_output(['node','-',str(PAGE)],input=STUB+script+CHECK,text=True)
        self.assertEqual(actual.strip(),'102 743 1977')
