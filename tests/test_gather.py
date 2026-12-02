import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]

class GatherTests(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''
            g=require('gather');now=0;sent={};reason=nil
            function slot(index,id,count,name,stack)
                return {slot=index,id=id,count=count,names={name},stack=stack or 12,flags=0,price=0}
            end
            recipe={ingredients={{name='Water Crystal',count=1},{name='Salt',count=3}}}
            snapshot={inventory={free=3,slots={slot(1,4101,12,'Water Crystal'),slot(2,936,1,'Salt')}},
                bags={[5]={slots={slot(1,936,12,'Salt')}}}}
            context={id=10,zone=230,idle=true}
            env={now=function()return now end,context=function()return context end,
                blocked=function()return reason end,snapshot=function()return snapshot end,
                send=function(p)sent[#sent+1]=p end}
            controller=g.new(env)
        ''')

    def run_lua(self,code): self.lua.execute(code)

    def test_missing_quantity_and_merge_packet(self):
        self.run_lua('''local p=assert(g.plan(recipe,snapshot));assert(p.missing==2 and p.move.count==2)
            assert(p.move.bag==5 and p.move.target==2)
            local bytes=g.packet(p.move);assert(#bytes==12 and bytes[5]==2 and bytes[9]==5 and bytes[10]==0 and bytes[11]==1 and bytes[12]==2)
            assert(snapshot.bags[5].slots[1].count==12)''')

    def test_capacity_and_new_slot(self):
        self.run_lua('''snapshot.inventory.slots[2]=nil
            local p=assert(g.plan(recipe,snapshot));assert(p.move.target==0x52 and p.move.count==3)
            snapshot.inventory.free=1;assert(not g.plan(recipe,snapshot))
            snapshot.inventory.slots[2]=slot(2,936,1,'Salt');assert(g.plan(recipe,snapshot))
            snapshot.inventory.free=0;assert(not g.plan(recipe,snapshot))''')

    def test_missing_locked_ambiguous_and_other_storage(self):
        self.run_lua('''snapshot.bags[5].slots[1].flags=1;assert(not g.plan(recipe,snapshot))
            snapshot.bags[5].slots[1].flags=0;snapshot.bags[5].slots[1].price=5;assert(not g.plan(recipe,snapshot))
            snapshot.bags[5].slots[1].price=0
            snapshot.bags[6]={slots={slot(1,999,1,'Salt')}};assert(not g.plan(recipe,snapshot))
            snapshot.bags[6]=nil;snapshot.bags[1]=snapshot.bags[5];snapshot.bags[5]=nil
            assert(not g.plan(recipe,snapshot))''')

    def test_complete_preflight_no_partial_moves(self):
        self.run_lua('''table.insert(recipe.ingredients,{name='Missing egg',count=1})
            assert(not controller:start(recipe,{['5']=true}));assert(#sent==0)
            table.remove(recipe.ingredients);snapshot.inventory.slots[2].count=3
            assert(not controller:start(recipe,{}));assert(#sent==0)''')

    def test_wait_for_both_bags_then_complete(self):
        self.run_lua('''assert(controller:start(recipe,{['5']=true}));assert(#sent==1)
            assert(not controller:start(recipe,{['5']=true}));now=1;controller:update();assert(#sent==1)
            snapshot.inventory.slots[2].count=3;now=2;controller:update();assert(controller.active.pending)
            snapshot.bags[5].slots[1].count=10;now=3;controller:update();assert(not controller.active.pending)
            now=4;controller:update();assert(not controller.active and #sent==1 and controller:busy())
            now=9;assert(not controller:busy())''')

    def test_split_sources_and_stale_indices(self):
        self.run_lua('''snapshot.bags[5].slots[1].count=1
            snapshot.bags[6]={slots={slot(3,936,1,'Salt')}}
            assert(controller:start(recipe,{['5']=true,['6']=true}));assert(sent[1][5]==1)
            snapshot.bags[5].slots={};snapshot.inventory.slots[2].count=2
            now=1;controller:update();snapshot.bags[6].slots[1].slot=7
            now=2;controller:update();assert(#sent==2 and sent[2][9]==6 and sent[2][11]==7)
            snapshot.bags[6].slots={};snapshot.inventory.slots[2].count=3
            now=3;controller:update();now=4;controller:update();assert(not controller.active)''')

    def test_timeout_and_cancel_do_not_retry(self):
        self.run_lua('''controller:start(recipe,{['5']=true});controller:cancel();assert(controller:busy())
            now=11;controller:update();assert(not controller.active and #sent==1)
            assert(not controller:start(recipe,{['5']=true}));now=30;controller:update();assert(#sent==1)''')

    def test_cancel_after_inflight_confirmation(self):
        self.run_lua('''controller:start(recipe,{['5']=true});controller:cancel()
            snapshot.inventory.slots[2].count=3;snapshot.bags[5].slots[1].count=10
            now=1;controller:update();assert(not controller.active and #sent==1)''')

    def test_busy_zone_change_and_uncertain_send(self):
        self.run_lua('''reason='Synthesis pending';assert(not controller:start(recipe,{['5']=true}));assert(#sent==0)
            reason=nil;env.send=function()error('uncertain')end
            controller:start(recipe,{['5']=true});assert(controller.active.pending and controller.active.cancelled)
            context.zone=231;now=1;controller:update();assert(not controller.active and controller:busy())''')

    def test_revalidation_before_send(self):
        self.run_lua('''local reads=0;env.snapshot=function()
                reads=reads+1;if reads==3 then snapshot.bags[5].slots[1].slot=8 end;return snapshot end
            controller:start(recipe,{['5']=true});assert(#sent==0 and not controller.active)''')

    def test_selected_bags_snapshot_and_adapter(self):
        self.run_lua('''local game=require('game');local calls={}
            game.craft_inventory=function(bag)calls[#calls+1]=bag or 0;return {slots={},free=1}end
            local s=game.gather_inventory({['5']=true,['6']=false,['7']=true,['1']=true})
            assert(#calls==3 and calls[1]==0 and calls[2]==5 and calls[3]==7)
            assert(s.bags[5] and s.bags[7] and not s.bags[1] and not s.bags[6])
            vana={packets={inject=function(incoming,id,p) assert(not incoming)
                assert(id==0x29 and #p==12);sent[#sent+1]=p end}}
            game.send_move(g.packet(assert(g.plan(recipe,snapshot)).move));assert(#sent==1)''')

    def test_ui_gather_blocks_crafting_until_confirmed(self):
        self.run_lua('''
            os.time=function()return now end
            addon={};T=function(x)return x end;ImGuiCond_FirstUseEver=1;ImGuiStyleVar_Alpha=1
            package.preload.common=function()return {}end
            package.preload.settings=function()return {load=function(x)x.query='Roasted Corn';return x end,
                save=function()end,register=function()end}end
            snapshot={inventory={free=3,slots={slot(1,4096,12,'Fire Crystal')}},
                bags={[5]={slots={slot(2,4490,12,'Millioncorn')}}}}
            synths=0
            package.loaded.game={crafts={'Cooking'},bags={{0,'Inventory'},{5,'Satchel'}},
                ready=function()return true end,skill=function()return 10 end,inventory=function()return {}end,
                craft_context=function()return context end,craft_inventory=function()return snapshot.inventory end,
                gather_inventory=function()return snapshot end,send_move=env.send,
                send_synthesis=function()synths=synths+1 end}
            package.preload.imgui=function()return setmetatable({Begin=function()return true end,
                BeginChild=function()return true end,CollapsingHeader=function()return true end,
                Button=function(label)return label:find('Gather ingredients',1,true)~=nil
                    or label:find('Craft##',1,true)~=nil end},
                {__index=function()return function()return false end end})end
            events={};ashita={events={register=function(kind,id,fn)events[kind]=fn end}}

            vana={imgui=require('imgui'),paths={addon='.'},events={on=function(k,fn)
                ashita.events.register(k=='present' and 'd3d_present' or k,'native_test',fn)
            end},settings={register=function(o)
                return {data=require('settings').load(o.defaults),save=function()end}
            end}}
            if package.loaded.game then package.loaded.game.is_own_synthesis=function()return false end end
            require('CookBook');events.d3d_present();now=3;events.d3d_present()
            assert(#sent==1 and synths==0)
            snapshot.inventory.slots[2]=slot(2,4490,1,'Millioncorn');snapshot.inventory.free=2
            snapshot.bags[5].slots[1].count=11
            now=4;events.d3d_present();assert(synths==0)
            now=5;events.d3d_present();assert(synths==0)
            now=10;events.d3d_present();assert(synths==1 and #sent==1)
        ''')

    def test_max_sets_user_example_and_existing_inventory(self):
        self.run_lua('''
            recipe={ingredients={{name='Water Crystal',count=1},{name='A',count=1},{name='B',count=1}}}
            snapshot={inventory={free=4,slots={slot(1,4101,12,'Water Crystal'),slot(2,100,2,'A'),slot(3,101,1,'B')}},
                bags={[5]={slots={slot(1,100,4,'A'),slot(2,101,12,'B')}}}}
            local p=assert(g.plan(recipe,snapshot,'max'))
            assert(p.sets==6 and p.missing==9 and p.move.count==4 and not p.space_limited)
            controller:start(recipe,{['5']=true},'max');assert(sent[1][5]==4)
            snapshot.inventory.slots[2].count=6;snapshot.bags[5].slots[1].count=0
            now=1;controller:update();now=2;controller:update()
            assert(sent[2][5]==5 and sent[2][11]==2)
            snapshot.inventory.slots[3].count=6;snapshot.bags[5].slots[2].count=7
            now=3;controller:update();now=4;controller:update()
            assert(not controller.active and #sent==2 and controller.message:find('6 complete'))
        ''')

    def test_max_sets_ratios_crystals_duplicates_and_surplus(self):
        self.run_lua('''
            local p=assert(g.plan(recipe,snapshot,'max'));assert(p.sets==4 and p.missing==11)
            snapshot.inventory.slots[1].count=2
            p=assert(g.plan(recipe,snapshot,'max'));assert(p.sets==2 and p.missing==5)
            recipe.ingredients={{name='Water Crystal',count=1},{name='Salt',count=1},{name='Salt',count=2}}
            assert(g.plan(recipe,snapshot,'max').sets==2)
            snapshot.inventory.slots[2].count=10
            p=assert(g.plan(recipe,snapshot,'max'));assert(p.sets==2 and not p.move)
            assert(snapshot.inventory.slots[2].count==10)
            snapshot.inventory.slots[1].flags=1;assert(not g.plan(recipe,snapshot,'max'))
        ''')

    def test_max_sets_limited_to_complete_batches_that_fit(self):
        self.run_lua('''
            recipe={ingredients={{name='Water Crystal',count=1},{name='A',count=1},{name='B',count=1}}}
            snapshot={inventory={free=5,slots={slot(1,4101,12,'Water Crystal')}},bags={[5]={slots={}}}}
            for i=1,6 do table.insert(snapshot.bags[5].slots,slot(i,100,1,'A',1)) end
            for i=1,13 do table.insert(snapshot.bags[5].slots,slot(i+6,101,1,'B',1)) end
            local p=assert(g.plan(recipe,snapshot,'max'))
            assert(p.sets==2 and p.available_sets==6 and p.space_limited)
            snapshot.inventory.free=2;assert(not g.plan(recipe,snapshot,'max'))
            assert(not controller:start(recipe,{['5']=true},'max') and #sent==0)
        ''')

    def test_max_target_fixed_and_shortage_stops(self):
        self.run_lua('''
            assert(controller:start(recipe,{['5']=true,['7']=true},'max'))
            assert(controller.active.sets==4 and sent[1][5]==11)
            snapshot.inventory.slots[2].count=12;snapshot.bags[5].slots[1].count=1
            snapshot.bags[7]={slots={slot(1,936,99,'Salt',99)}}
            now=1;controller:update();now=2;controller:update()
            assert(not controller.active and #sent==1)
            now=10;snapshot.inventory.slots[2].count=1;snapshot.bags[7]=nil
            snapshot.bags[5].slots[1].count=12
            controller:start(recipe,{['5']=true},'max')
            snapshot.inventory.slots[2].count=12;snapshot.bags[5].slots[1].count=1
            now=11;controller:update()
            snapshot.inventory.slots[1].count=1
            now=12;controller:update();assert(not controller.active and #sent==2)
        ''')

if __name__=='__main__': unittest.main()
