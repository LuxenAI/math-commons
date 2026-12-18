"""Check all 160 selectors and all 621 downloads in the savings comparison."""
from base64 import b64decode
from json import loads
from subprocess import check_output
from unittest import TestCase
from zipfile import ZipFile

from native_grid_saving import wide_bound
from native_max_saving import outside
from native_saving_atlas import DATA,FILES,PAGE,PAIRS,records


UI = r"""
const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[1],'utf8');
const ids=new Map([...html.matchAll(/ id="([a-zA-Z]+)"/g)].map(m=>[m[1],{style:{},replaceChildren(...c){this.children=c}}]));
const options=[...html.matchAll(/data-key="([LMQH]-\d+)"/g)].map(m=>({dataset:{key:m[1]},setAttribute(k,v){this[k]=v}}));
function Option(text,value){this.value=value}
const document={getElementById(id){assert(ids.has(id),id);return ids.get(id)},querySelectorAll(s){assert.equal(s,'button');return options}};
ids.get('data').textContent=html.split('type="application/json">')[1].split('</script>')[0];
eval(html.split('<script>')[1].split('</script>')[0]);
const get=id=>ids.get(id);
assert.equal(get('version').children.length,40);
assert.equal(get('again').textContent,'12,708 bits');
for(const button of options){
  button.onclick();assert.equal(button['aria-pressed'],'true');
  assert.equal(options.filter(b=>b['aria-pressed']==='true').length,1);
}
const [items,files]=JSON.parse(get('data').textContent),names=new Set();
for(const e of 'LMQH')for(const opt of get('version').children){
  get('level').value=e;get('version').value=opt.value;
  get('version').onchange();
  const v=Number(opt.value),row=items[e+'-'+v];
  assert(get('status').textContent.startsWith(v+'-'+e+' '));
  for(const id of ['a','b']){
    const r=row[id];
    assert.equal(get(id+'card').hidden,!r);
    if(!r)continue;
    assert.equal(get(id+'links').hidden,!r.g);
    assert.equal(get(id+'pair').hidden,!r.g);
    if(!r.g)continue;
    for(const k of ['aligned','best','input']){
      const link=get(id+k+'link');names.add(link.download);
      assert.equal(link.href.split(',')[1],files[r[k]]);
      if(k!=='input')assert.equal(get(id+k).src,link.href);
    }
    assert.equal(get(id+'aligned').style.width,'100%');
    assert.equal(parseFloat(get(id+'best').style.width)<100,r.u<v);
  }
}
assert.equal(names.size,621);
"""


class Savings(TestCase):
    def test_ui(self):
        check_output(['node','-e',UI,str(PAGE)])

    def test_contents(self):
        source = PAGE.read_text(encoding='utf8')
        values,assets = loads(source.split('type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(values),160)
        self.assertEqual(len(set(assets)),len(assets))
        seen = set()
        for id,path in (('a',FILES),('b',PAIRS)):
            with ZipFile(path) as z:
                for key,row in values.items():
                    rec = row[id]
                    if not rec or not rec['g']:
                        continue
                    for k,ext in [('input','.txt'),('best','-best.png'),('aligned','-aligned.png')]:
                        self.assertEqual(b64decode(assets[rec[k]],validate=True),z.read(key+ext))
                        seen.add(rec[k])
        self.assertEqual(seen,set(range(len(assets))))
        self.assertEqual(max(row['a']['h']-row['b']['g'] for row in values.values() if row['b']),450)
        self.assertEqual(values['Q-21']['b']['u'],18)
        self.assertEqual(values['Q-21']['a']['u'],19)

    def test_bounds(self):
        self.assertEqual(outside(40,'L',2,1,2,5),12692)
        self.assertEqual(wide_bound(37,27,3460,3472),7513)
        self.assertEqual(wide_bound(38,28,3836,3852),7528)
        data = records(DATA)
        self.assertEqual(sum(int(r['exact']) for r in data.values()),160)
        grid = records(PAIRS.with_suffix('.csv'),102)
        self.assertEqual(sum(int(r['exact']) for r in grid.values()),102)
        self.assertEqual((grid['H',38]['saving'],grid['H',38]['comparison']),('3836','tradeoff'))
        self.assertEqual(sum(int(r['saving'])>0 for r in data.values()),105)
        for (e,v),row in data.items():
            self.assertEqual(int(row['aligned_bits'])-int(row['optimized_bits']),int(row['saving']))
            self.assertLessEqual(int(row['optimized_version']),v)
