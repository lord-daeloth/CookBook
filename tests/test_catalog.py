import importlib.util
import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('importer',ROOT/'tools/import_cooking.py')
importer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)
COUNTS={'Cooking':516,'Alchemy':560,'Bonecraft':363,'Leathercraft':446,
        'Clothcraft':519,'Goldsmithing':628,'Smithing':596,'Woodworking':506}

class CatalogTests(unittest.TestCase):
    def test_all_datasets_and_order_overrides(self):
        lua=LuaRuntime()
        lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        catalog=lua.eval("require('data.catalog')")
        orders=lua.eval("require('data.craft_order')")
        ids=set()
        warnings=[]
        for craft,count in COUNTS.items():
            data=json.loads((ROOT/'data'/f'{craft.lower()}.json').read_text(encoding='utf-8'))
            self.assertEqual(data['recipe_count'],count)
            self.assertEqual(len(catalog[craft]['recipes']),count)
            self.assertEqual(data['candidate_rows'],count)
            self.assertEqual(data['source'],'https://www.bg-wiki.com/ffxi/'+craft)
            for r in data['recipes']:
                self.assertEqual(r['craft'],craft)
                self.assertNotIn(r['id'],ids)
                ids.add(r['id'])
                crystals=[i for i in r['ingredients'] if i['name'] in importer.CRYSTALS]
                self.assertEqual(len(crystals),1)
                self.assertEqual(crystals[0]['count'],1)
                self.assertTrue(all(i['count']>=1 for i in r['ingredients']))
                units=sum(i['count'] for i in r['ingredients'])-1
                if units>8:
                    self.assertIn('warning',r)
                    warnings.append(r['outputs'][0]['name'])
                order=orders[r['id']]
                if order:
                    self.assertEqual(sorted(order.values()),list(range(1,units+1)))
        self.assertEqual(len(ids),4134)
        self.assertTrue(set(orders.keys())<=ids)
        self.assertEqual(warnings,['Nagan'])

    def test_craft_aliases_and_material_crystals(self):
        for craft,heading,main in [('Bonecraft','Bonecrafting','Bonecraft'),('Smithing','Smithing','Blacksmithing')]:
            html=f'''<h1><span id="{heading}_Crafted_Items">Items</span></h1><table><tr>
            <td><ul><li>NQ: Charm</li><li>HQ1: Charm +1</li></ul></td>
            <td>Main Craft: {main} - (115~120) Sub Craft(s): Alchemy - (50) Key Item: Tome</td>
            <td><ul><li>Light Crystal</li><li>Emerald Crystal</li><li>Rock Salt x2</li></ul></td>
            </tr></table><h1>Other</h1>'''
            recipes,n=importer.parse(html,craft)
            self.assertEqual(n,1)
            self.assertEqual(recipes[0]['craft'],craft)
            self.assertEqual(recipes[0]['ingredients'][1]['name'],'Emerald Crystal')
            self.assertIn('Key Item: Tome',recipes[0]['requirements'])
            self.assertEqual(recipes[0]['level_label'],'115~120')

    def test_saved_bg_pages_cover_every_recipe_row(self):
        from bs4 import BeautifulSoup
        for craft in COUNTS:
            path=ROOT/'sources'/f'{craft.lower()}-bg-wiki.html'
            if not path.exists():
                self.skipTest('Saved source HTML is not distributed')
            raw=path.read_bytes()
            soup=BeautifulSoup(raw,'html.parser')
            start=soup.find(id=craft+'_Crafted_Items') or soup.find(id='Bonecrafting_Crafted_Items')
            rows=[]
            for element in start.parent.find_next_siblings():
                if element.name=='h1':break
                # Independent coverage check: count every data row, not just NQ matches.
                for row in element.find_all('tr'):
                    cells=row.find_all('td',recursive=False)
                    if cells:
                        self.assertEqual(len(cells),3)
                        rows.append(cells)
            parsed,candidates=importer.parse(raw,craft)
            self.assertEqual(len(rows),candidates)
            self.assertEqual(candidates,COUNTS[craft])
            for cells in rows:
                for li in cells[0].find_all('li'):
                    self.assertRegex(importer.text(li),r'^(NQ|HQ[123]?):\s*\S')
            self.assertEqual(sum(len(c[0].find_all('li')) for c in rows),sum(len(r['outputs']) for r in parsed))
            data=json.loads((ROOT/'data'/f'{craft.lower()}.json').read_text(encoding='utf-8'))
            self.assertEqual(parsed,data['recipes'])
            import hashlib
            self.assertEqual(hashlib.sha256(raw).hexdigest(),data['source_sha256'])

    def test_sollerets_uses_bg_earth_crystal(self):
        data=json.loads((ROOT/'data/goldsmithing.json').read_text(encoding='utf-8'))
        recipe=next(r for r in data['recipes'] if r['outputs'][0]['name']=='Sollerets')
        self.assertEqual([i['name'] for i in recipe['ingredients'] if i['name'] in importer.CRYSTALS],['Earth Crystal'])

    def test_generic_hq_and_unknown_output_labels(self):
        html='''<h1><span id="Cooking_Crafted_Items">Items</span></h1><table><tr>
            <td><ul><li>NQ: Date Tea</li><li>HQ: Caravan Tea</li></ul></td>
            <td>Main Craft: Cooking - (50)</td>
            <td><ul><li>Fire Crystal</li><li>Water</li></ul></td></tr></table>'''
        recipes,_=importer.parse(html)
        self.assertEqual(recipes[0]['outputs'][1],{'name':'Caravan Tea','count':1,'quality':'HQ'})
        with self.assertRaisesRegex(ValueError,'Unrecognized output'):
            importer.parse(html.replace('HQ:', 'Unexpected:'))
        with self.assertRaises(ValueError):
            importer.parse(html.replace('NQ:', 'Unexpected:'))

    def test_restricted_bags_cannot_be_scanned(self):
        lua=LuaRuntime()
        lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        lua.execute('''local game=require('game')
            assert(#game.bags==4)
            for _,bag in ipairs(game.bags)do assert(bag[1]==0 or bag[1]==5 or bag[1]==6 or bag[1]==7)end
            game.ready=function()error('Must not access game state for restricted bags')end
            for _,id in ipairs({1,2,4,9})do assert(game.craft_inventory(id)==nil)end
        ''')

if __name__=='__main__':unittest.main()
