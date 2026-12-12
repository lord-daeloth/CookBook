import importlib.util
import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('importer', ROOT / 'tools/import_cooking.py')
importer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)

class CookBookTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path = ' + json.dumps(ROOT.as_posix() + '/?.lua;') + ' .. package.path')
        self.lua.execute("f=require('filter'); data=require('data.cooking'); opts={craft='Cooking',query='',minimum='',maximum='',ahead='5'}")

    def test_dataset(self):
        data = json.loads((ROOT / 'data/cooking.json').read_text(encoding='utf-8'))
        self.assertEqual(data['recipe_count'], 516)
        self.assertEqual(len({r['id'] for r in data['recipes']}), 516)
        self.assertEqual(self.lua.eval('#data.recipes'), 516)
        for recipe in data['recipes']:
            self.assertTrue(all(x['count'] > 0 for x in recipe['ingredients']))
        self.lua.execute('assert(#f.select(data.recipes,opts,nil,nil)==516)')

    def test_search_modes_and_hq(self):
        self.lua.execute("opts.query='grilled corn'; assert(#f.select(data.recipes,opts)==1); opts.query='millioncorn'; opts.by_ingredient=true; assert(#f.select(data.recipes,opts)>1); opts.query='%'; assert(#f.select(data.recipes,opts)==0)")

    def test_levels(self):
        self.lua.execute("opts.minimum='10';opts.maximum='5';local r,e=f.select(data.recipes,opts);assert(#r==0 and e);opts.minimum='abc';assert(select(2,f.select(data.recipes,opts)));opts.player_level=true;assert(select(2,f.select(data.recipes,opts)));local a,b=f.range(opts,20);assert(a==0 and b==25);opts.ahead='0';a,b=f.range(opts,20);assert(a==0 and b==20)")

    def test_player_level_lower_bound(self):
        self.lua.execute('''
            opts.player_level=true
            for _,value in ipairs({'', '  ', '20', '110'}) do
                opts.below=value
                local low,high=f.range(opts,13)
                assert(low==0 and high==18)
            end
            opts.below='5'
            local low,high=f.range(opts,13);assert(low==8 and high==18)
            opts.below='0'
            low,high=f.range(opts,13);assert(low==13 and high==18)
            for _,value in ipairs({'-1','1.5','abc','111'}) do
                opts.below=value
                local low,high,error=f.range(opts,13)
                assert(low==nil and high==nil and error)
            end
            opts.player_level=false;opts.minimum='2';opts.maximum='9'
            low,high=f.range(opts,13);assert(low==2 and high==9)
        ''')

    def test_quantities_and_crystal(self):
        self.lua.execute("local r={ingredients={{name='Water Crystal',count=1},{name='Salt',count=2},{name='Salt',count=1}}};assert(not f.have(r,{watercrystal=1,salt=2}));assert(not f.have(r,{salt=3}));assert(f.have(r,{watercrystal=1,salt=3}));assert(not f.have(r,nil))")

    def test_max_sets_includes_crystals_and_duplicate_quantities(self):
        self.lua.execute('''
            local r={outputs={{name='Food',count=12}},ingredients={
                {name='Fire Crystal',count=1},{name='A',count=1},{name='B',count=1}}}
            assert(f.max_sets(r,{firecrystal=20,a=6,b=13})==6)
            assert(f.max_sets(r,{firecrystal=3,a=6,b=13})==3)
            assert(f.max_sets(r,{a=6,b=13})==0)
            assert(f.max_sets(r,nil)==nil)
            table.insert(r.ingredients,{name='A',count=1})
            assert(f.max_sets(r,{firecrystal=20,a=7,b=13})==3)
        ''')

    def test_alternate_recipes(self):
        self.lua.execute("opts.query='Foulweather Frog'; assert(#f.select(data.recipes,opts)>=2);opts.craft='Alchemy';assert(#f.select(data.recipes,opts)==0)")

    def test_game_storage(self):
        self.lua.execute('''
            vana={game={zoning=function()return false end,self=function()return 123 end,
                crafts=function()return {[8]={skill=42}} end,
                container=function(id)
                    if id==7 then error('unavailable') end
                    assert(id==0 or id==5)
                    return {capacity=3,[0]={id=1,count=999},
                        [1]={id=1,count=1,flags=0,price=0},[2]={id=1,count=2,flags=0,price=0}}
                end},gamedata={items={[1]={name='Salt',log_name='Salt',stack=12}}}}
            game=require('game');assert(game.skill('Cooking')==42)
            local counts,msg=game.inventory({['0']=true,['5']=true,['7']=true,['1']=true,['2']=true,['4']=true,['9']=true})
            assert(counts.salt==6 and msg:find('Case'))
            counts=game.inventory({});assert(next(counts)==nil)
            vana.game.zoning=function()return true end
            assert(game.inventory({['0']=true})==nil and game.skill('Cooking')==nil)
        ''')

    def test_import_challenge_rejected(self):
        with self.assertRaises(ValueError):
            importer.parse('<html>Just a moment...</html>')

    def test_flour_resource_aliases_count_each_stack_once(self):
        self.lua.execute('''
            local game=require('game');game.ready=function()return true end
            vana={game={container=function()return {capacity=2,
                [1]={id=1,count=12,flags=0,price=0}} end},
                gamedata={items={[1]={name="San d'Or. Flour",log_name="San d'Orian Flour",stack=12}}}}
            local counts=game.inventory({['0']=true})
            assert(counts[f.normalize("San d'Orian Flour")]==12)
            assert(f.normalize("San d'Or. Flour")==f.normalize("San d'Orian Flour"))
            assert(f.normalize("San d'Or. Flour")~=f.normalize('Imperial Flour'))
        ''')

    def test_import_variants_and_uncertainty(self):
        def row(level, ingredient):
            return f'<tr><td><ul><li>NQ: Food x2</li><li>HQ1: Better Food x 4</li></ul></td><td>Main Craft: Cooking - ({level}) Key Item: Test</td><td><ul><li>Fire Crystal</li><li>{ingredient}</li></ul></td></tr>'
        html='<h1><span id="Cooking_Crafted_Items">Cooking Crafted Items</span></h1><table>'+row('98+', 'Salt x 2')+row('105~106', 'Water')+row('', 'Egg')+'</table><h1>Other</h1>'
        recipes, count=importer.parse(html)
        self.assertEqual(count, 3)
        self.assertEqual([r['level_label'] for r in recipes], ['Unknown','98+','105~106'])
        self.assertEqual(recipes[1]['ingredients'][1]['count'], 2)
        with self.assertRaises(ValueError):
            importer.parse(html.replace('Fire Crystal', 'Unknown material'))

    def test_addon_draw_and_commands(self):
        self.lua.execute('''
            addon={};T=function(x)return x end;ImGuiCond_FirstUseEver=1;ImGuiCol_InputTextCursor=33
            package.preload.common=function()return {}end
            package.preload.settings=function()return {load=function(x)test_config=x;x.bags['1']=true;return x end,save=function()end,register=function()end}end
            local children,windows,recipes_drawn,tooltips,notes=0,0,0,0,0
            local child_scale=nil
            package.preload.imgui=function()return setmetatable({
              PushStyleColor=function(id,color)
                assert(color[4]==1)
                if id==33 then assert(color[1]==1) else assert(id==0) end
              end,
              SetWindowFontScale=function(scale)
                assert(scale==test_config.text_size/100)
                if children==1 then child_scale=scale end
              end,
              Begin=function()windows=windows+1;return true end,End=function()windows=windows-1 end,
              BeginChild=function()children=children+1;child_scale=nil;return true end,EndChild=function()children=children-1 end,
              TextDisabled=function(value)if value=='Notes' then notes=notes+1 end end,
              IsItemHovered=function()return true end,
              BeginTooltip=function()tooltips=tooltips+1 end,EndTooltip=function()tooltips=tooltips-1 end,
              TextUnformatted=function(value)assert(tooltips==1 and #value>0)end,
              CollapsingHeader=function(label)
                if label:find('Lv.',1,true) then assert(child_scale==test_config.text_size/100);recipes_drawn=recipes_drawn+1;assert(label:find(' | 0 max',1,true));assert(label:find('###',1,true)) end
                return true end}, {__index=function()return function()return false end end})end
            package.loaded.game={crafts={'Cooking','Alchemy'},bags={{0,'Inventory'}},ready=function()return true end,
              skill=function()return 20 end,inventory=function()return {}end,
              craft_context=function()return nil end,craft_inventory=function()return nil end,
              gather_inventory=function()return nil end}
            events={};ashita={events={register=function(kind,id,fn)events[kind]=fn end}}

            vana={imgui=require('imgui'),paths={addon='.'},events={on=function(k,fn)
                ashita.events.register(k=='present' and 'd3d_present' or k,'native_test',fn)
            end},settings={register=function(o)
                return {data=require('settings').load(o.defaults),save=function()end}
            end}}
            if package.loaded.game then package.loaded.game.is_own_synthesis=function()return false end end
            require('CookBook');events.d3d_present();assert(children==0 and windows==0)
            assert(test_config.bags['1']==nil)
            for _,size in ipairs({160,75,100}) do test_config.text_size=size;events.d3d_present() end
            test_config.source='Standard';test_config.desynth='Hide desynth'
            for craft,data in pairs(require('data.catalog')) do
                test_config.craft=craft;local before=recipes_drawn;events.d3d_present()
                assert(recipes_drawn-before==#data.recipes)
            end
            local e={command='/cb hide'};events.command(e);assert(e.blocked)
            events.d3d_present();events.command({command='/cb show'});events.d3d_present()
            assert(children==0 and windows==0 and tooltips==0 and notes==0)
        ''')

if __name__ == '__main__':
    unittest.main()
