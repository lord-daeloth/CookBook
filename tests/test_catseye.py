import json
import sys
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import import_catseye as importer


class CustomTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT/'data/catseye.json').read_text(encoding='utf-8'))
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''f=require('filter'); custom=require('data.catseye');
            browser=require('recipes'); catalog=require('data.catalog');
            opts={craft='All crafts',source='CatsEyeXI custom',minimum='',maximum='',query=''}
            function find(name,variant)
                for _,r in ipairs(custom.recipes) do
                    if r.outputs[1].name==name and (not variant or r.variant==variant) then return r end
                end
                error('Recipe not found: '..name)
            end
        ''')

    def test_dataset_integrity(self):
        self.assertEqual(self.data['recipe_count'], 98)
        self.assertEqual(sum(self.data['section_rows'].values()), 96)
        self.assertEqual(len(self.data['excluded']), 1)
        self.assertEqual(len({r['id'] for r in self.data['recipes']}), 98)
        for r in self.data['recipes']:
            self.assertEqual(r['source_kind'], 'CatsEyeXI custom')
            self.assertTrue(r['skills'])
            self.assertLessEqual(sum(i['count'] for i in r['ingredients']), 9)
            self.assertEqual(sum(i['name'] in importer.CRYSTALS for i in r['ingredients']), 1)
            self.assertFalse(any('*' in i['name'] or ' or ' in i['name'] for i in r['ingredients']))
        self.lua.execute('assert(#custom.recipes==98)')

    def test_local_source_reproduces_data(self):
        path = ROOT/'sources/catseye-synthesis.html'
        if not path.exists():
            self.skipTest('Original HTML is deliberately not distributed')
        recipes, counts, excluded = importer.parse(path.read_bytes())
        self.assertEqual(recipes, self.data['recipes'])
        self.assertEqual(counts, self.data['section_rows'])
        self.assertEqual(excluded, self.data['excluded'])

    def test_importer_rejects_incomplete_pages(self):
        with self.assertRaises(ValueError):
            importer.parse('<html>Just a moment...</html>')

    def test_tooltip_removal_and_quantities(self):
        html = ''.join(f'<h2><span class="mw-headline">{section}</span></h2><table><tr>'
            '<td>NQ: Thing x6<span class="hidden">Bogus stats 99</span><br>HQ1: Thing x8</td>'
            '<td>Woodworking 94<br>Smithing 40</td>'
            '<td>Wind Crystal<br>Wood * x2</td><td>* Source note</td></tr></table>'
            for section in sorted(importer.SECTIONS))
        recipes, _, _ = importer.parse(html)
        self.assertEqual(len(recipes), 5)
        self.assertEqual(recipes[0]['outputs'][0], dict(name='Thing', count=6, quality='NQ'))
        self.assertEqual(recipes[0]['ingredients'][1], dict(name='Wood', count=2))
        self.assertEqual(recipes[0]['skills'], {'Woodworking':94, 'Smithing':40})

    def test_source_and_multiskill_filters(self):
        self.lua.execute('''local all=browser.list(catalog,nil)
            assert(#all==4232)
            assert(#f.select(all,opts)==98)
            opts.source='Standard';assert(#f.select(all,opts)==4134)
            opts.source='All recipes';assert(#f.select(all,opts)==4232)
            opts.query='Fjoturangon';opts.source='CatsEyeXI custom'
            opts.craft='Smithing';opts.minimum='40';opts.maximum='40'
            assert(#f.select(all,opts)==1)
            opts.craft='Woodworking';assert(#f.select(all,opts)==0)
            opts.minimum='94';opts.maximum='94';assert(#f.select(all,opts)==1)
            opts.craft='Alchemy';assert(#f.select(all,opts)==0)
            opts.craft='All crafts';opts.minimum='40';opts.maximum='40';assert(#f.select(all,opts)==1)
            opts.player_level=true;local r,e=f.select(all,opts,40);assert(#r==0 and e)
            opts.craft='Smithing';opts.ahead='0';assert(#f.select(all,opts,40)==1)
        ''')

    def test_alternative_gather_and_craft(self):
        self.lua.execute('''local recipe=find('Anima Earring','Bastet Fang')
            local inventory={free=10,slots={}};local counts={}
            for i,ing in ipairs(recipe.ingredients) do
                local id=i==1 and 4103 or 100+i
                inventory.slots[i]={id=id,slot=i,count=ing.count*3,names={ing.name},stack=12,flags=0,price=0}
                counts[f.normalize(ing.name)]=ing.count*3
            end
            assert(f.max_sets(recipe,counts)==3)
            assert(not f.have(find('Anima Earring','Arioch Fang'),counts))
            local packet=assert(require('craft').plan(recipe,inventory));assert(packet[10]==4)
            local stored={inventory={free=10,slots={}},bags={[5]=inventory}}
            local plan=assert(require('gather').plan(recipe,stored,3));assert(plan.sets==3)
            assert(not require('gather').plan(recipe,stored,4))
            assert(not require('gather').plan(find('Anima Earring','Arioch Fang'),stored,1))
        ''')

    def test_every_concrete_recipe_plans_with_exact_materials(self):
        self.lua.execute('''local crystals={['Fire Crystal']=4096,['Ice Crystal']=4097,
            ['Wind Crystal']=4098,['Earth Crystal']=4099,['Lightning Crystal']=4100,
            ['Water Crystal']=4101,['Light Crystal']=4102,['Dark Crystal']=4103}
            for _,r in ipairs(custom.recipes) do
                if r.outputs[1].name~='Blank Key' then
                    local inv={free=10,slots={}};local units=0
                    for i,ing in ipairs(r.ingredients) do
                        local id=crystals[ing.name] or (100+i)
                        inv.slots[i]={id=id,slot=i,count=ing.count,names={ing.name},stack=12,flags=0,price=0}
                        if not crystals[ing.name] then units=units+ing.count end
                    end
                    local packet=assert(require('craft').plan(r,inv));assert(packet[10]==units)
                    assert(require('gather').plan(r,{inventory=inv,bags={}},1))
                end
            end
        ''')

    def test_coffer_keys_are_explicit_variants(self):
        self.lua.execute('''local stored={inventory={free=5,slots={
                {id=100,slot=1,count=1,names={'Davoi Coffer Key','Davoi coffer key'},flags=0,price=0,stack=1},
                {id=101,slot=2,count=1,names={'Davoi Chest Key'},flags=0,price=0,stack=1},
                {id=4096,slot=3,count=6,names={'Fire Crystal'},flags=0,price=0,stack=12}}},
                bags={[5]={slots={{id=102,slot=1,count=1,names={'Beadeaux Coffer Key'},flags=0,price=0,stack=1}}},
                      [1]={slots={{id=103,names={'Garlaige Coffer Key'}}}}}}
            opts.query='Blank Key';local all=browser.list(catalog,stored)
            local variants=f.select(all,opts);assert(#variants==2)
            assert(browser.list(catalog,stored)==all)
            for _,r in ipairs(variants) do
                assert(r.variant~='Davoi Chest Key' and r.variant~='Garlaige Coffer Key')
                assert(require('gather').plan(r,stored,1))
                assert(not require('gather').plan(r,stored,2))
                if r.variant=='Davoi Coffer Key' then assert(require('craft').plan(r,stored.inventory)) end
            end
            assert(find('Blank Key').ingredients[2].name=='Any Coffer Key')
            local empty=f.select(browser.list(catalog,nil),opts)
            assert(#empty==1 and not f.have(empty[1],{firecrystal=6}))
        ''')

if __name__ == '__main__':
    unittest.main()
