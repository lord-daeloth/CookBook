import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''
            now=10;sent={};moves={};completions={};position={id=1,zone=230,idle=true,x=0,y=0,z=0}
            function context()local c={};for k,v in pairs(position)do c[k]=v end;return c end
            function slot(index,id,count,name)return {slot=index,id=id,count=count,names={name},flags=0,price=0,stack=12}end
            inventory={free=4,slots={slot(1,4096,12,'Fire Crystal'),slot(2,4490,12,'Millioncorn')}}
            storage={inventory=inventory,bags={}}
            recipe={outputs={{name='Roasted Corn'}},ingredients={{name='Fire Crystal',count=1},{name='Millioncorn',count=1}}}
            craftenv={now=function()return now end,context=context,snapshot=function()return inventory end,
                send=function(p)sent[#sent+1]=p end}
            crafting=require('craft').new(craftenv)
            gathering=require('gather').new({now=craftenv.now,context=context,snapshot=function()return storage end,
                send=function(p)moves[#moves+1]=p end,blocked=function()return crafting:reason()end})
            batch=require('batch').new({now=craftenv.now,context=context,inventory=function()return inventory end,
                stored=function()return storage end,complete=function(n)completions[#completions+1]=n end},crafting,gathering)
            function tick(n)now=n;crafting:update();gathering:update();batch:update()end
            function result(code,consume)
                if consume then inventory.slots[1].count=inventory.slots[1].count-1;inventory.slots[2].count=inventory.slots[2].count-1 end
                crafting:result(string.rep(string.char(0),4)..string.char(code or 0)..string.rep(string.char(0),31))
            end
            tick(10);tick(13)
        ''')

    def run_lua(self,code): self.lua.execute(code)

    def test_six_is_hard_cap_and_click_does_not_extend(self):
        self.run_lua('''assert(batch:start(recipe,6,{}));assert(#sent==1)
            assert(not batch:start(recipe,6,{}))
            for i=1,6 do result(0,true);tick(13+i*5) end
            assert(#sent==6 and not batch.active)
            tick(100);assert(#sent==6);assert(#completions==1 and completions[1]==6)
            for _,n in ipairs({0,7,8,100,1.5})do assert(not batch:start(recipe,n,{}))end
            assert(#sent==6)''')

    def test_limited_by_inventory_and_failures_count(self):
        self.run_lua('''inventory.slots[2].count=2
            assert(batch:start(recipe,6,{}));assert(batch.active.target==2)
            result(1,true);tick(18);assert(#sent==2)
            result(1,true);tick(23);assert(#sent==2 and not batch.active)''')

    def test_stop_inflight_and_between_attempts(self):
        self.run_lua('''batch:start(recipe,6,{});batch:cancel();assert(crafting.pending)
            result(0,true);tick(18);assert(#sent==1 and not batch.active)
            batch:start(recipe,3,{});result(0,true);batch:cancel();tick(25)
            assert(#sent==2 and not batch.active and #completions==0)''')

    def test_completion_echo_is_local_command(self):
        self.run_lua('''
            local commands={}
            vana={chat={run=function(command,mode)
                assert(mode==1);commands[#commands+1]=command
            end}}
            require('game').batch_complete(6)
            assert(#commands==1 and commands[1]=='/echo [CookBook] Crafting batch complete: 6 attempt(s).')
        ''')

    def test_timeout_and_send_error_never_retry(self):
        self.run_lua('''batch:start(recipe,6,{});tick(44);assert(#sent==1 and not batch.active)
            tick(50);craftenv.send=function()error('uncertain')end
            batch:start(recipe,6,{});assert(not batch.active and crafting.pending)
            tick(90);assert(#sent==1)''')

    def test_crystal_update_required_before_next_attempt(self):
        self.run_lua('''batch:start(recipe,6,{});result(0,false);tick(18);assert(#sent==1)
            inventory.slots[1].count=11;inventory.slots[2].count=11;tick(19);assert(#sent==2)
            result(0,false);tick(90);assert(#sent==2 and not batch.active)''')

    def test_full_inventory_shortage_movement_and_zone(self):
        self.run_lua('''batch:start(recipe,6,{});result(0,true);inventory.free=0;tick(18)
            assert(not batch.active and #sent==1)
            inventory.free=3;tick(23);batch:start(recipe,6,{})
            position.x=1;tick(24);assert(not batch.active and #sent==2)
            result(0,true);tick(29);batch:start(recipe,6,{})
            position.zone=231;tick(30);assert(not batch.active and #sent==3)''')

    def test_auto_gather_exact_target_then_craft(self):
        self.run_lua('''inventory.slots[2].count=1;storage.bags[5]={slots={slot(3,4490,12,'Millioncorn')}}
            assert(batch:start(recipe,3,{['5']=true}));assert(#moves==1 and moves[1][5]==2 and #sent==0)
            inventory.slots[2].count=3;storage.bags[5].slots[1].count=10
            tick(14);tick(15);tick(19);assert(#sent==1 and batch.active.target==3)
            for i=1,3 do result(0,true);tick(19+i*5)end
            assert(#sent==3 and #moves==1 and not batch.active)''')

    def test_auto_gather_failure_cancel_and_frozen_cap(self):
        self.run_lua('''inventory.slots[2].count=0;storage.bags[5]={slots={slot(3,4490,2,'Millioncorn')}}
            batch:start(recipe,6,{['5']=true});assert(batch.active.target==2 and moves[1][5]==2)
            batch:cancel();assert(gathering.active.cancelled)
            inventory.slots[2].count=2;storage.bags[5].slots[1].count=0
            tick(14);tick(19);assert(#sent==0 and not batch.active)
            inventory.slots[2].count=0;storage.bags[5].slots[1].count=2
            batch:start(recipe,6,{['5']=true});tick(30)
            assert(not batch.active and #sent==0)''')

    def test_synthesis_animation_can_be_busy_without_cancelling(self):
        self.run_lua('''batch:start(recipe,2,{});position.idle=false;tick(14);assert(batch.active)
            result(0,true);tick(18);assert(#sent==1)
            position.idle=true;tick(19);tick(21);assert(#sent==2)
            result(0,true);tick(26);assert(not batch.active)''')

    def test_ui_slider_clamped_and_stop_command(self):
        self.run_lua('''
            os.time=function()return now end
            addon={};T=function(x)return x end;ImGuiCond_FirstUseEver=1;ImGuiStyleVar_Alpha=1
            package.preload.common=function()return {}end
            package.preload.settings=function()return {load=function(x)cfg=x;x.query='Roasted Corn';return x end,
                save=function()end,register=function()end}end
            package.loaded.game={crafts={'Cooking'},bags={{0,'Inventory'}},ready=function()return true end,
                skill=function()return 10 end,inventory=function()return {}end,craft_context=context,
                craft_inventory=function()return inventory end,gather_inventory=function()return storage end,
                send_synthesis=craftenv.send}
            local click=true
            package.preload.imgui=function()return setmetatable({Begin=function()return true end,
                BeginChild=function()return true end,CollapsingHeader=function()return true end,
                SliderInt=function(label,v,low,high)
                    if label=='Text size (%)' then assert(low==75 and high==160);v[1]=125;return true end
                    assert(low==1 and high==6);v[1]=99;return true end,
                Button=function(label)
                    if label:find('Craft##',1,true) and now>=16 and click then click=false;return true end
                    return false end}, {__index=function()return function()return false end end})end
            events={};ashita={events={register=function(kind,id,fn)events[kind]=fn end}}

            vana={imgui=require('imgui'),paths={addon='.'},events={on=function(k,fn)
                ashita.events.register(k=='present' and 'd3d_present' or k,'native_test',fn)
            end},settings={register=function(o)
                return {data=require('settings').load(o.defaults),save=function()end}
            end}}
            if package.loaded.game then package.loaded.game.is_own_synthesis=function()return false end end
            require('CookBook');events.d3d_present();assert(cfg.attempts==6 and cfg.text_size==125)
            now=16;events.d3d_present();assert(#sent==1)
            local e={command='/cb stop'};events.command(e);assert(e.blocked)
            inventory.slots[1].count=11;inventory.slots[2].count=11
            events.packet_in({id=0x06F,data_modified=string.rep(string.char(0),36)})
            now=25;events.d3d_present();assert(#sent==1)
        ''')

if __name__=='__main__': unittest.main()
