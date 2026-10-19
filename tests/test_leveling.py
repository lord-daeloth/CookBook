import json
import sys
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import import_leveling as importer

class LevelingTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'data/leveling.json').read_text(encoding='utf-8'))
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''f=require('filter');l=require('leveling')
            all=require('recipes').list(require('data.catalog'),nil)
            opts={craft='All crafts',source='All recipes',suggested=true,query='',minimum='',maximum=''}
        ''')

    def test_mapping_is_complete_and_ids_exist(self):
        recipes=[]
        for craft in list(importer.CRAFTS)+['Catseye']:
            recipes.extend(json.loads((ROOT/'data'/f'{craft.lower()}.json').read_text(encoding='utf-8'))['recipes'])
        entries=json.loads(json.dumps(self.data['entries']))
        self.assertEqual(importer.match(entries,recipes),self.data['by_recipe'])
        self.assertEqual(len(entries),210)
        self.assertEqual(len(self.data['by_recipe']),237)
        self.assertTrue(all(e['matched_ids'] for e in entries))
        self.assertFalse(any(e['name']=='Salmon Sub Sandwich' for e in entries))

    def test_saved_page_reproduces_entries(self):
        path=ROOT/'sources/catseye-crafting-guide.html'
        if not path.exists():self.skipTest('Saved source HTML is not distributed')
        entries=importer.parse(path.read_bytes())
        expected=[{k:v for k,v in e.items() if k!='matched_ids'} for e in self.data['entries']]
        self.assertEqual(entries,expected)
        apple=next(e for e in entries if e['name']=='Apple Juice')
        self.assertIn('Kopopo',apple['notes'])
        self.assertEqual(len(apple['ingredient_options'][0]),2)

    def test_parser_rejects_missing_section(self):
        with self.assertRaises(ValueError):importer.parse('<html>Challenge</html>')

    def test_unmatched_recommendation_is_not_silently_dropped(self):
        with self.assertRaisesRegex(ValueError,'Unresolved'):
            importer.match([dict(craft='Cooking',cap=1,name='Unknown Food',notes='',recipe_text='Unknown Food')],[])

    def test_geode_and_avatarite_families_exclude_rock_recipes(self):
        self.lua.execute('''opts.craft='Goldsmithing';opts.minimum='51';opts.maximum='51'
            local results=f.select(all,opts);assert(#results==8)
            for _,r in ipairs(results) do
                assert(#r.ingredients==2)
                assert(r.ingredients[2].name:find('Geode'))
                assert(l.notes(r,'Goldsmithing'):find('interpreted'))
            end
            opts.minimum='81';opts.maximum='81';assert(#f.select(all,opts)==8)
            opts.query='Sardonyx';opts.minimum='';opts.maximum=''
            local found=f.select(all,opts);assert(#found==1 and found[1].level==51)
        ''')

    def test_cooking_ingredient_variants_and_typos(self):
        self.lua.execute('''opts.craft='Cooking';opts.query='Hard-boiled Egg'
            assert(#f.select(all,opts)==2)
            opts.query='Apple Pie';local results=f.select(all,opts);assert(#results==2)
            for _,r in ipairs(results) do assert(not r.ingredients[2].name:find('Kit')) end
            opts.query='Marron Glace';assert(#f.select(all,opts)==1)
            opts.query='Fried Popoto';local r=f.select(all,opts)[1]
            assert(r and l.notes(r,'Cooking'):find('Pototo'))
            opts.query='Salmon Sub Sandwich';assert(#f.select(all,opts)==0)
            opts.craft='Woodworking';opts.query='Jacaranda';r=f.select(all,opts)[1]
            assert(r.level==103 and l.notes(r,'Woodworking'):find('104'))
        ''')

    def test_filter_composition_and_note_visibility(self):
        self.lua.execute('''assert(#f.select(all,opts)==237)
            opts.source='CatsEyeXI custom';local results=f.select(all,opts);assert(#results==1)
            assert(results[1].outputs[1].name=='Swith Cape')
            opts.source='Standard';assert(#f.select(all,opts)==236)
            opts.craft='Clothcraft';opts.query='Grass Cloth';results=f.select(all,opts);assert(#results==1)
            local r=results[1];assert(l.notes(r,'Clothcraft'):find('until level 7'))
            assert(not l.suggested(r,'Alchemy'))
            assert(l.notes(r,'Alchemy')=='')
            opts.have=true;assert(#f.select(all,opts,nil,{})==0)
            local inventory=f.required(r);assert(#f.select(all,opts,nil,inventory)==1)
            opts.minimum='5';assert(#f.select(all,opts,nil,inventory)==0)
            opts.minimum='';opts.player_level=true;opts.ahead='0'
            assert(#f.select(all,opts,4,inventory)==1)
            assert(l.notes({id='unknown'},'All crafts')=='')
            assert(l.notes({id='unknown',notes='Keep 100% of materials'},'All crafts'):find('100%%'))
            opts.player_level=false;opts.have=false;opts.query='';opts.craft='All crafts';opts.suggested=false
            assert(#f.select(all,opts)==4134)
        ''')

if __name__=='__main__':unittest.main()
