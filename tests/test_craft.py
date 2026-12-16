import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]

class CraftTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path = ' + json.dumps(ROOT.as_posix() + '/?.lua;') + ' .. package.path')
        self.lua.execute('''
            craft=require('craft')
            recipe={outputs={{name='Worm Paste'}},ingredients={
                {name='Water Crystal',count=1},{name='Cupid Worm',count=2},
                {name='La Theine Millet',count=1},{name='Lizard Egg',count=1},{name='Distilled Water',count=1}}}
            function slot(index,id,count,name)
                return {slot=index,id=id,count=count,names={name},flags=0,price=0}
            end
            bag={free=1,slots={slot(1,4101,12,'Water Crystal'),slot(2,17396,1,'Cupid Worm'),
                slot(3,17396,1,'Cupid Worm'),slot(4,1840,1,'La Theine Millet'),
                slot(5,4362,1,'Lizard Egg'),slot(6,4509,1,'Distilled Water')}}
            now=10;sent={};position={id=123,zone=230,idle=true,x=1,y=2,z=3}
            function context()
                assert(not native_forbidden, 'native context read inside packet/zone transition')
                if not position then return nil end
                local copy={};for k,v in pairs(position)do copy[k]=v end;return copy
            end
            env={now=function()return now end,context=context,snapshot=function()return bag end,
                send=function(p)sent[#sent+1]=p end}
            controller=craft.new(env);controller:update();now=13;controller:update()
            function u16(p,offset)return p[offset+1]+p[offset+2]*256 end
        ''')

    def run_lua(self, code):
        self.lua.execute(code)

    def test_packet_layout_and_split_stacks(self):
        self.run_lua('''
            local p=assert(craft.plan(recipe,bag));assert(#p==36)
            assert(u16(p,6)==4101 and p[9]==1 and p[10]==5)
            assert(u16(p,10)==1840 and u16(p,12)==4362 and u16(p,14)==4509)
            assert(u16(p,16)==17396 and u16(p,18)==17396)
            assert(p[27]==4 and p[28]==5 and p[29]==6 and p[30]==2 and p[31]==3)
            assert(p[1]==0 and p[6]==0 and p[35]==0 and p[36]==0)
            assert(bag.slots[2].count==1) -- allocation never mutates inventory snapshots
        ''')
        # Independently evaluate the known Windower formula, including first ingredient and quantity.
        c = ((4101 % 6506) % 4238) % 4096
        expected = (((c + 1) * 6 + 77) * 1840 + (c + 1) * 42 + 31 +
                    (8*c + 26 + (1840-1)*(c+35))*4) % 127
        self.assertEqual(self.lua.eval('craft.plan(recipe,bag)[5]'), expected)

    def test_same_stack_repeated_units_and_shortage(self):
        self.run_lua('''
            bag.slots[2].count=2;table.remove(bag.slots,3)
            local p=assert(craft.plan(recipe,bag));assert(p[30]==2 and p[31]==2)
            bag.slots[2].count=1;assert(not craft.plan(recipe,bag))
            assert(not controller:attempt(recipe) and #sent==0)
        ''')

    def test_salmon_sub_reference_order_preserves_item_slots(self):
        self.run_lua('''
            local recipe
            for _,r in ipairs(require('data.cooking').recipes) do
                if r.outputs[1].name=='Salmon Sub' then recipe=r end
            end
            assert(recipe)
            local inventory={free=1,slots={slot(1,4099,1,'Earth Crystal')}}
            local wiki_ids={621,4364,625,4366,4380,4390}
            for i=2,#recipe.ingredients do
                inventory.slots[i]=slot(i,wiki_ids[i-1],1,recipe.ingredients[i].name)
            end
            local p=assert(craft.plan(recipe,inventory))
            -- Reference: Mustard, Vinegar, Bread, Cabbage, Salmon, Tomato.
            local indices={2,4,3,5,6,7}
            assert(p[10]==6 and u16(p,6)==4099)
            for i,index in ipairs(indices) do
                assert(u16(p,10+(i-1)*2)==wiki_ids[index-1])
                assert(p[26+i]==index)
            end
            assert(p[5]==craft.checksum(4099,621,6))
        ''')

    def test_invalid_recipe_message(self):
        self.run_lua('''assert(controller:attempt(recipe))
            controller:result(string.rep(string.char(0),4)..string.char(3)..string.rep(string.char(0),31))
            assert(controller.message:find('server rejected the recipe',1,true))
            assert(not controller.pending and #sent==1)
        ''')

    def test_level_28_gruel_reference_packet_and_checksum(self):
        self.run_lua('''local recipe
            for _,r in ipairs(require('data.cooking').recipes) do
                if r.outputs[1].name=='Vegetable Gruel' and r.level==28 then recipe=r end
            end
            local inventory={free=1,slots={slot(1,4096,1,'Fire Crystal'),
                slot(2,636,1,'Chamomile'),slot(3,4382,1,'Frost Turnip'),
                slot(4,620,1,'Tarutaru Rice'),slot(5,4367,1,'Batagreens'),
                slot(6,4444,1,'Rarab Tail'),slot(7,4509,1,'Distilled Water')}}
            local p=assert(craft.plan(recipe,inventory))
            local ids={620,636,4367,4382,4444,4509};local slots={4,2,5,3,6,7}
            assert(p[10]==6 and u16(p,6)==4096)
            for i,id in ipairs(ids) do
                assert(u16(p,10+(i-1)*2)==id and p[26+i]==slots[i])
            end
            assert(p[5]==((83*620+73+(26+(620-1)*35)*5)%127))
            assert(not require('data.craft_order')['bf52dcf8fd21'])
        ''')

    def test_demon_arrow_short_names_and_portable_storage(self):
        self.run_lua('''local arrow
            for _,r in ipairs(require('data.woodworking').recipes) do
                if r.outputs[1].name=='Demon Arrow' then arrow=r end
            end
            local f=require('filter')
            local items={slot(1,4099,12,'Earth Crystal'),slot(2,705,12,'Arrowwood Lbr.'),
                slot(3,1254,4,'Blk. Chc. Fltchg.'),slot(4,1251,6,'Demon Arrowhd.')}
            local counts={}
            for _,s in ipairs(items) do
                s.stack=99
                counts[f.normalize(s.names[1])]=s.count
            end
            assert(f.max_sets(arrow,counts)==4)
            local stored={inventory={free=8,slots={items[1],items[2]}},bags={[5]={slots={items[3],items[4]}}}}
            assert(require('gather').plan(arrow,stored,4))
            assert(craft.plan(arrow,{free=8,slots=items}))
            items[3].names={'Chocobo Fltchg.'}
            assert(not craft.plan(arrow,{free=8,slots=items}))
        ''')

    def test_tortilla_short_flour_name_crafting_and_gathering(self):
        self.run_lua('''local recipe
            for _,r in ipairs(require('data.cooking').recipes) do
                if r.outputs[1].name=='Tortilla' then recipe=r end
            end
            assert(recipe)
            local inventory={free=10,slots={}};local counts={};local flour
            local f=require('filter')
            for i,ing in ipairs(recipe.ingredients) do
                local name=ing.name
                if name=="San d'Orian Flour" then name="San d'Or. Flour";flour=i end
                inventory.slots[i]=slot(i,i==1 and 4096 or 5000+i,12,name)
                inventory.slots[i].stack=12
                counts[f.normalize(name)]=12
            end
            assert(flour and f.have(recipe,counts) and f.max_sets(recipe,counts)==12)
            assert(craft.plan(recipe,inventory))
            local stored={inventory={free=10,slots={}},bags={[5]=inventory}}
            local g=require('gather');assert(g.plan(recipe,stored,6))
            -- Distinct IDs sharing a canonical name remain ambiguous, not interchangeable.
            inventory.slots[#inventory.slots+1]=slot(20,9999,1,"San d'Orian Flour")
            assert(not craft.plan(recipe,inventory));assert(not g.plan(recipe,stored,1))
        ''')

    def test_unavailable_crystal_locked_bazaar_and_full_bag(self):
        self.run_lua('''
            bag.slots[1].id=4100;assert(not craft.plan(recipe,bag));bag.slots[1].id=4101
            bag.slots[2].flags=1;assert(not craft.plan(recipe,bag));bag.slots[2].flags=0
            bag.slots[2].price=1;assert(not craft.plan(recipe,bag));bag.slots[2].price=0
            bag.free=0;assert(not craft.plan(recipe,bag));assert(not craft.plan(recipe,nil))
        ''')

    def test_ambiguous_names_and_bad_quantities(self):
        self.run_lua('''
            table.insert(bag.slots,slot(7,9999,1,'Cupid Worm'))
            assert(not craft.plan(recipe,bag));table.remove(bag.slots)
            recipe.ingredients[2].count=1.5;assert(not craft.plan(recipe,bag))
            recipe.ingredients[2].count=9;assert(not craft.plan(recipe,bag))
            recipe.ingredients[2].count=0;assert(not craft.plan(recipe,bag))
            recipe.ingredients[2].count=2;recipe.ingredients[1].count=2;assert(not craft.plan(recipe,bag))
        ''')

    def test_eight_ingredient_limit_and_missing_crystal(self):
        self.run_lua('''
            bag.slots[2].count=20
            recipe.ingredients={{name='Water Crystal',count=1},{name='Cupid Worm',count=8}}
            assert(craft.plan(recipe,bag))
            table.insert(recipe.ingredients,{name='Cupid Worm',count=1});assert(not craft.plan(recipe,bag))
            recipe.ingredients={{name='Cupid Worm',count=1}};assert(not craft.plan(recipe,bag))
        ''')

    def test_one_click_one_request_result_and_cooldown(self):
        self.run_lua('''
            assert(controller:attempt(recipe));assert(#sent==1)
            assert(not controller:attempt(recipe));assert(#sent==1)
            controller:result('short');assert(controller.pending)
            controller:result(string.rep(string.char(0),36));assert(not controller.pending)
            assert(not controller:attempt(recipe));now=18
            assert(controller:attempt(recipe));assert(#sent==2)
        ''')

    def test_movement_busy_and_zoning(self):
        self.run_lua('''
            position.x=4;assert(not controller:attempt(recipe));now=16
            position.idle=false;assert(not controller:attempt(recipe));position.idle=true
            controller:update();now=19;assert(controller:attempt(recipe));assert(#sent==1)
            position=nil;controller:update();assert(not controller.pending)
            assert(not controller:attempt(recipe));assert(#sent==1)
        ''')

    def test_changed_slots_between_preview_and_send(self):
        self.run_lua('''
            local reads=0
            env.snapshot=function()
                reads=reads+1
                if reads==2 then bag.slots[2].slot=8 end
                return bag
            end
            assert(not controller:attempt(recipe));assert(#sent==0)
            assert(controller.message:find('Inventory changed'))
        ''')

    def test_zone_reset_discards_pending_without_native_reads_or_retry(self):
        self.run_lua('''
            assert(controller:attempt(recipe));assert(#sent==1)
            env.context=function()error('native reads forbidden during transition')end
            controller:reset()
            assert(not controller.pending and not controller.context)
            controller:result(string.rep(string.char(0),36))
            assert(controller.results==0 and #sent==1)
            env.context=context
            now=20;controller:update()
            assert(controller:reason()) -- require a fresh stationary interval
            now=23;controller:update();assert(not controller:reason())
            assert(#sent==1) -- reset never retries
        ''')

    def test_changed_context_before_send(self):
        self.run_lua('''
            local reads=0
            env.context=function()reads=reads+1;if reads==2 then position.x=99 end;return context()end
            assert(not controller:attempt(recipe));assert(#sent==0)
        ''')

    def test_timeout_send_error_and_manual_synthesis(self):
        self.run_lua('''
            env.send=function()error('queue error')end
            assert(not controller:attempt(recipe));assert(controller.pending)
            now=42;controller:update();assert(controller.pending)
            now=44;controller:update();assert(not controller.pending)
            assert(not controller:attempt(recipe));assert(#sent==0)
            now=49;controller:observe_synthesis();assert(not controller:attempt(recipe))
        ''')

    def test_game_snapshot_and_send_adapter(self):
        self.run_lua('''
            game=require('game');game.ready=function()return true end
            local rows={capacity=3,[0]={id=65535,count=999},[1]={id=4101,count=12,flags=0,price=0},[2]={id=0}}
            vana={game={container=function(id)assert(id==0);return rows end,
                self=function()return 123,230,1,1,0,0,0,1,100,0,0,100 end,
                party=function()return {members={{target_index=1024}}} end,
                entity=function(index)assert(index==1024);return {id=123,x=1,y=2,z=3}end},
                gamedata={items={[4101]={name='Water Crystal',log_name='water crystal',stack=12}}},
                packets={inject=function(incoming,id,p)
                    assert(not incoming and id==0x096 and #p==36 and type(p)=='string');sent[#sent+1]=p end}}
            local s=game.craft_inventory();assert(s.free==1 and #s.slots==1 and s.slots[1].id==4101)
            rows[1].count=1;assert(s.slots[1].count==12)
            assert(game.craft_context().idle)
            game.send_synthesis(assert(craft.plan(recipe,bag)));assert(#sent==1)
            rows[2]=nil;assert(game.craft_inventory()==nil)
        ''')

    def test_reference_order_keeps_ids_and_slots_together(self):
        self.run_lua('''
            local recipe
            for _,r in ipairs(require('data.cooking').recipes)do
                if r.outputs[1].name=='Boiled Crayfish' then recipe=r;break end
            end
            local bag={free=1,slots={slot(1,4096,1,'Fire Crystal'),slot(2,4472,1,'Crayfish'),
                slot(3,936,1,'Rock Salt'),slot(4,4509,1,'Distilled Water')}}
            local p=assert(craft.plan(recipe,bag))
            -- Reference: Rock Salt, Crayfish, Distilled Water; wiki lists Crayfish first.
            assert(u16(p,10)==936 and u16(p,12)==4472 and u16(p,14)==4509)
            assert(p[27]==3 and p[28]==2 and p[29]==4)
            assert(p[5]==craft.checksum(4096,936,3))
        ''')

    def test_button_click_sends_once_through_addon(self):
        self.run_lua('''
            os.time=function()return now end
            addon={};T=function(x)return x end;ImGuiCond_FirstUseEver=1;ImGuiStyleVar_Alpha=1
            package.preload.common=function()return {}end
            package.preload.settings=function()return {load=function(x)x.query='Roasted Corn';return x end,
                save=function()end,register=function()end}end
            local bag={free=1,slots={slot(1,4096,1,'Fire Crystal'),slot(2,4490,1,'Millioncorn')}}
            package.loaded.game={crafts={'Cooking'},bags={{0,'Inventory'}},ready=function()return true end,
                skill=function()return 10 end,inventory=function()return {}end,craft_context=context,
                craft_inventory=function()return bag end,send_synthesis=env.send,
                gather_inventory=function()return {inventory=bag,bags={}}end}
            local window_open=false
            for name,fn in pairs(package.loaded.game) do
                if type(fn)=='function' then
                    local native=fn
                    package.loaded.game[name]=function(...)
                        assert(not window_open, 'Native game operation inside ImGui: '..name)
                        return native(...)
                    end
                end
            end
            package.preload.imgui=function()return setmetatable({
                Begin=function()assert(not window_open);window_open=true;return true end,
                End=function()assert(window_open);window_open=false end,
                BeginChild=function()return true end,
                CollapsingHeader=function()return true end,
                Button=function(label)return label:find('Craft##',1,true)~=nil end},
                {__index=function()return function()return false end end})end
            events={};ashita={events={register=function(kind,id,fn)events[kind]=fn end}}

            vana={imgui=require('imgui'),paths={addon='.'},events={on=function(k,fn)
                ashita.events.register(k=='present' and 'd3d_present' or k,'native_test',fn)
            end},settings={register=function(o)
                return {data=require('settings').load(o.defaults),save=function()end}
            end}}
            if package.loaded.game then package.loaded.game.is_own_synthesis=function()return false end end
            require('CookBook');events.d3d_present();assert(#sent==0)
            now=16;events.d3d_present();assert(#sent==1)
            events.d3d_present();assert(#sent==1)
            native_forbidden=true
            events.packet_in({id=0x06F,data_modified=string.rep(string.char(0),36)})
            native_forbidden=false
            events.d3d_present();assert(#sent==1)
            events.packet_out({id=0x096});now=21;events.d3d_present();assert(#sent==1)
            -- Native managers must not be touched from packet callbacks or
            -- presentation while waiting for zone-in, even if readiness is stale.
            local forbidden=false
            package.loaded.game.ready=function()assert(not forbidden);return true end
            events.command({command='/cb hide'})
            forbidden=true;native_forbidden=true
            events.packet_in({id=0x00B})
            events.d3d_present()
            events.packet_in({id=0x06F,data_modified=string.rep(string.char(0),36)})
            events.packet_in({id=0x00A})
            events.d3d_present()
            now=22;events.d3d_present()
            forbidden=false;native_forbidden=false;now=24;events.d3d_present()
            assert(#sent==1)
        ''')

if __name__ == '__main__':
    unittest.main()
