import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime
from import_rankups import parse

ROOT=Path(__file__).resolve().parents[1]
class RankupTests(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute("r=require('rankups');f=require('filter');all=require('recipes').list(require('data.catalog'))")

    def test_all_80_rank_items_have_recipes(self):
        self.lua.execute('''
            local entries=require('data.rankups');assert(#entries==80)
            local found={};local pairs=0
            for _,recipe in ipairs(all)do
                for _,e in ipairs(r.for_recipe(recipe,'All crafts'))do found[e.craft..e.rank]=true;pairs=pairs+1 end
            end
            for _,e in ipairs(entries)do assert(found[e.craft..e.rank],e.craft..e.item)end
            assert(pairs==103)
        ''')

    def test_alias_variants_and_no_ingredient_or_wrong_craft_matches(self):
        self.lua.execute('''
            local recipe={craft='Cooking',outputs={{name='Salmon Sub'}},ingredients={}}
            assert(r.for_recipe(recipe,'Cooking')[1].rank=='Recruit')
            assert(#r.for_recipe(recipe,'Woodworking')==0)
            recipe.outputs={{name='Unrelated'}};recipe.ingredients={{name='Salmon Sub'}}
            assert(#r.for_recipe(recipe)==0)
            local count=0
            for _,recipe in ipairs(all)do
                if recipe.craft=='Cooking' and recipe.outputs[1].name=='Vegetable Gruel' then
                    assert(r.for_recipe(recipe)[1].rank=='Novice');count=count+1
                end
            end
            assert(count>=2)
        ''')

    def test_filter_combines_with_search_levels_and_existing_filters(self):
        self.lua.execute('''
            local o={craft='Cooking',minimum='',maximum='',query='',rankups=true}
            local selected=f.select(all,o);assert(#selected>=10)
            for _,recipe in ipairs(selected)do assert(#r.for_recipe(recipe,'Cooking')>0)end
            o.query='Vegetable Gruel';selected=f.select(all,o);assert(#selected>=2)
            o.minimum='28';o.maximum='28';selected=f.select(all,o);assert(#selected>=1)
            o.have=true;assert(#f.select(all,o,nil,{})==0)
            o.have=false;o.query='Roasted Corn';assert(#f.select(all,o)==0)
            o.rankups=false;o.minimum='';o.maximum='';assert(#f.select(all,o)>0)
            o.rankups=true;o.craft='All crafts';o.query='';assert(#f.select(all,o)>=80)
        ''')

    def test_expert_notes_preserved(self):
        self.lua.execute('''
            for _,e in ipairs(require('data.rankups'))do
                if e.rank=='Expert' then assert(e.requirements:find('HQ Crystal') and e.requirements:find('Way of the'))end
            end
        ''')

    def test_import_rejects_missing_or_incomplete_table(self):
        with self.assertRaises(ValueError): parse('<html>Challenge page</html>','Cooking')
        with self.assertRaises(ValueError): parse('<h1 id="Rank_Items">Rank Items</h1><table><tr><th>Level</th></tr></table>','Cooking')

if __name__=='__main__': unittest.main()
