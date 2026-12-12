import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime
import import_desynth

ROOT = Path(__file__).resolve().parents[1]

class DesynthTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT/'data/desynth.json').read_text(encoding='utf-8'))
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute("d=require('data.desynth');f=require('filter');opts={craft='All crafts',query='',minimum='',maximum=''}")

    def test_complete_dataset_and_unknown_results(self):
        self.assertEqual(self.data['section_rows'],dict(Alchemy=17,Smithing=48,Bonecraft=20,Goldsmithing=35,Leathercraft=30,Clothcraft=47,Woodworking=28))
        self.assertEqual(len(self.data['recipes']),225)
        self.assertEqual(len({r['id'] for r in self.data['recipes']}),225)
        for r in self.data['recipes']:
            self.assertEqual(len(r['ingredients']),2)
            self.assertEqual(r['ingredients'][1]['name'],r['source_row'][2])
            self.assertTrue(all(x['count']==1 for x in r['ingredients']))
            self.assertNotIn('Smithing',r['outputs'][0]['name'])
        unknown=[o for r in self.data['recipes'] for o in r['outputs'] if o.get('count_label')=='?']
        self.assertTrue(unknown)
        self.assertTrue(all('count' not in o for o in unknown))
        yew=[r for r in self.data['recipes'] if r['ingredients'][1]['name']=='Yew Fishing Rod']
        self.assertEqual(len(yew),2)
        self.assertTrue(all('multiple entries' in r['warning'] for r in yew))

    def test_filters_search_and_rankups(self):
        self.lua.execute('''
            local all=require('recipes').list(require('data.catalog'))
            assert(#all==4457 and #f.select(all,opts)==4457)
            opts.desynth='Desynth only';assert(#f.select(all,opts)==225)
            opts.craft='Cooking';assert(#f.select(all,opts)==0)
            opts.craft='Woodworking';assert(#f.select(all,opts)==28)
            opts.query='Flute';local r=f.select(all,opts);assert(#r==1 and r[1].desynth)
            opts.query='Parchment';assert(#f.select(all,opts)>0)
            opts.query='Flute';opts.by_ingredient=true;assert(#f.select(all,opts)==1)
            opts.have=true;assert(#f.select(all,opts,nil,{lightngcrystal=1,flute=1})==1)
            assert(#f.select(all,opts,nil,{flute=1})==0)
            opts.have=false;opts.query='';opts.by_ingredient=false;opts.craft='All crafts'
            opts.desynth='Hide desynth';assert(#f.select(all,opts)==4232)
            opts.desynth='Desynth only';opts.suggested=true;assert(#f.select(all,opts)==0)
            opts.suggested=false;opts.rankups=true;assert(#f.select(all,opts)==0)
            for _,r in ipairs(d.recipes)do assert(#require('rankups').for_recipe(r,'All crafts')==0)end
        ''')

    def test_desynth_packet_consumes_crystal_and_item_not_outputs(self):
        self.lua.execute('''
            local recipe
            for _,r in ipairs(d.recipes)do if r.ingredients[2].name=='Flute' then recipe=r;break end end
            local snapshot={free=2,slots={
                {id=4100,slot=1,count=1,flags=0,price=0,stack=12,names={'Lightning Crystal'}},
                {id=17344,slot=2,count=1,flags=0,price=0,stack=1,names={'Flute'}}}}
            local packet=assert(require('craft').plan(recipe,snapshot))
            assert(packet[9]==1 and packet[10]==1 and packet[27]==2)
            assert(packet[11]+256*packet[12]==17344)
            snapshot.slots[2].flags=5
            assert(not require('craft').plan(recipe,snapshot))
        ''')

    def test_saved_page_reproduces_data(self):
        p=Path('C:/Users/adama/Downloads/Desynthesis _ FFXIclopedia _ Fandom.htm')
        if not p.exists():self.skipTest('Optional source HTML unavailable')
        recipes,counts=import_desynth.parse(p.read_bytes())
        self.assertEqual(recipes,self.data['recipes'])
        self.assertEqual(counts,self.data['section_rows'])

    def test_output_typo_unknown_and_unverified(self):
        self.assertEqual(import_desynth.output('Distilled Waterx 12','HQ3')['count'],12)
        self.assertEqual(import_desynth.output('Sheep Leather x ?','HQ3')['count_label'],'?')
        self.assertEqual(import_desynth.output('??? (unverified)','HQ2')['name'],'Unknown')

if __name__=='__main__':unittest.main()
