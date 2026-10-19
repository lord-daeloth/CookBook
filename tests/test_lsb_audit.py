import json
import sys
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from audit_lsb_orders import parse_synth, norm, audit, runtime_aliases
from import_cooking import lua

class LSBAuditTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'data/lsb_order_audit.json').read_text())
        self.vm=LuaRuntime(unpack_returned_tuples=True)
        self.vm.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')

    def test_every_resolved_recipe_packet_matches_ascending_ids(self):
        self.vm.execute('''craft=require('craft');names=require('item_names')
            catalog={}
            for _,data in pairs(require('data.catalog')) do
                for _,r in ipairs(data.recipes) do catalog[r.id]=r end
            end
            for _,r in ipairs(require('data.catseye').recipes) do catalog[r.id]=r end
            function check(record)
                local recipe=catalog[record.id];assert(recipe)
                local inventory={free=10,slots={}};local cursor=1
                for _,ing in ipairs(recipe.ingredients) do
                    local crystal=ing.name:match(' Crystal$') and ing.name~='Emerald Crystal'
                    -- Identify the elemental crystal by its position/name, not material suffixes.
                    crystal=({['Fire Crystal']=true,['Ice Crystal']=true,['Wind Crystal']=true,
                        ['Earth Crystal']=true,['Lightning Crystal']=true,['Water Crystal']=true,
                        ['Light Crystal']=true,['Dark Crystal']=true})[ing.name]
                    local id=crystal and record.crystal_id or record.wiki_ids[cursor]
                    if not crystal then cursor=cursor+ing.count end
                    inventory.slots[#inventory.slots+1]={slot=#inventory.slots+1,id=id,count=ing.count,
                        flags=0,price=0,names={names.key(ing.name)},stack=12}
                end
                local p,err=craft.plan(recipe,inventory);assert(p,recipe.id..': '..tostring(err))
                assert(p[10]==#record.ordered_ids)
                local used={}
                for i,id in ipairs(record.ordered_ids) do
                    local actual=p[11+(i-1)*2]+p[12+(i-1)*2]*256
                    assert(actual==id)
                    local slot=p[26+i];assert(inventory.slots[slot].id==id)
                    used[slot]=(used[slot] or 0)+1
                    assert(used[slot]<=inventory.slots[slot].count)
                end
                local c=((record.crystal_id%6506)%4238)%4096
                local first=record.ordered_ids[1];local count=#record.ordered_ids
                local expected=(((c+1)*6+77)*first+(c+1)*42+31+(8*c+26+(first-1)*(c+35))*(count-1))%127
                assert(p[5]==expected)
            end
        ''')
        checked=0
        for record in self.data['recipes']:
            if 'ordered_ids' not in record:continue
            self.vm.execute('check('+lua(record)+')')
            checked+=1
        self.assertGreater(checked,3900)

    def test_aliases_are_consistent_and_hq_distinctions_preserved(self):
        self.vm.execute('''local names=require('item_names')
            for alias,canonical in pairs(require('data.item_aliases')) do
                assert(names.key(alias)==names.key(canonical),alias)
                assert(names.key(names.key(alias))==names.key(alias),alias)
            end
            assert(names.key('Gold Ring')~=names.key('Gold Ring +1'))
            assert(names.key('??? Potion')~=names.key('Potion'))
        ''')
        self.assertNotEqual(norm('Gold Ring'),norm('Gold Ring +1'))
        self.assertNotEqual(norm('Potion'),norm('??? Potion'))

    def test_sql_ignores_disabled_rows_and_rejects_unsorted(self):
        row="INSERT INTO `synth_recipes` VALUES (71021,0,0,0,0,0,0,0,0,0,28,4096,4238,620,636,4367,4382,4444,4509,0,0,4489,4534,4534,4534,1,1,1,1,'Vegetable Gruel',NULL);"
        parsed=parse_synth((row+'\n-- '+row).encode())
        self.assertEqual(len(parsed),1)
        self.assertEqual(parsed[0]['ingredients'],[620,636,4367,4382,4444,4509])
        with self.assertRaises(ValueError):parse_synth(row.replace('620,636','636,620').encode())

    def test_audit_includes_every_recipe_and_covers_reported_fixes(self):
        records=self.data['recipes']
        self.assertEqual(len(records),4232)
        self.assertEqual(len({r['id'] for r in records}),4232)
        for name in ['Vegetable Gruel','Salmon Sub','Tortilla']:
            matches=[r for r in records if r['output']==name]
            self.assertTrue(matches)
            self.assertTrue(all(r['status']=='exact ingredient match' for r in matches))

    def test_full_saved_sql_sequence_constraint(self):
        path=ROOT/'sources/lsb-synth_recipes.sql'
        if not path.exists():self.skipTest('Audit inputs are not distributed')
        import hashlib
        raw=path.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),self.data['sources'][path.name])
        self.assertEqual(len(parse_synth(raw)),self.data['lsb_rows'])

if __name__=='__main__':unittest.main()
