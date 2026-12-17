"""Validate the radio controls and every embedded image and download."""
from base64 import b64decode
from csv import DictReader
from html.parser import HTMLParser
from unittest import TestCase
from zipfile import ZipFile

from native_length_atlas import PAGE,DATA,ARCHIVES


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.selected = []
        self.menus = set()
        self.downloads = {}
        self.images = []

    def handle_starttag(self,tag,attrs):
        row = dict(attrs)
        if tag=='input':
            self.menus.add(row['id'])
            if 'checked' in row:
                self.selected.append(row['id'])
        if tag=='a':
            self.downloads[row['download']] = b64decode(row['href'].split(',')[1])
        if tag=='img':
            self.images.append(b64decode(row['src'].split(',')[1]))


class LengthAtlas(TestCase):
    def test_all_pairs(self):
        self.check_atlas(PAGE,DATA,ARCHIVES,'L-40',97)

    def test_extended_pairs(self):
        out = PAGE.parent
        self.check_atlas(out/'native-open-lengths.html',out/'native-open-length.csv',
                         (out/'native-examples.zip',out/'native-open-length.zip'),'L-39',102)

    def check_atlas(self,page,data_path,archives,default,total):
        doc = page.read_text(encoding='utf8')
        view = Links()
        view.feed(doc)
        self.assertEqual(view.selected,[default])
        with data_path.open(encoding='ascii') as f:
            keys = {r['level']+'-'+r['aligned_version'] for r in DictReader(f)}
        self.assertEqual(view.menus,keys)
        self.assertEqual(len(keys),total)
        self.assertEqual(view.downloads.pop(data_path.name),data_path.read_bytes())
        images = []
        for kind,path in zip(('bits','short'),archives):
            with ZipFile(path) as z:
                for key in keys:
                    self.assertIn(f'main:has(#{key}:checked) .p-{key}'+'{display:block}',doc)
                    self.assertIn(f'<section class="p-{key}">',doc)
                    for ending in ['.txt','-aligned.png','-best.png']:
                        name = key+ending
                        data = z.read(name)
                        self.assertEqual(view.downloads.pop(kind+'-'+name),data)
                        if name.endswith('.png'):
                            images.append(data)
        self.assertEqual(view.downloads,{})
        self.assertEqual(len(images),4*total)
        self.assertCountEqual(view.images,images)
