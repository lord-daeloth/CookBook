import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]

class NativeAdapterTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''
            now=10;os.time=function()return now end
            sent={};bag={capacity=81,[0]={id=65535,count=999999}}
            for i=1,80 do bag[i]={id=0} end
            vana={game={zoning=function()return false end,
                self=function()return 123,230,1,1,0,0,0,1,100,0,0,100 end,
                party=function()return {members={{target_index=1024}}} end,
                entity=function(index)assert(index==1024);return {id=123,x=1,y=2,z=3} end,
                crafts=function()return {[8]={skill=42}} end,
                container=function()return bag end},gamedata={items={}},
                packets={inject=function(incoming,id,data)
                    sent[#sent+1]={incoming=incoming,id=id,data=data}
                end}}
            game=require('game')
        ''')

    def test_reserved_slot_and_last_slot(self):
        self.lua.execute('''
            assert(game.craft_inventory().free==80)
            bag[80]={id=1,count=12,flags=0,price=0}
            vana.gamedata.items[1]={name='Salt',log_name='salt',stack=12}
            local s=game.craft_inventory()
            assert(s.free==79 and #s.slots==1 and s.slots[1].slot==80)
            assert(game.inventory({['0']=true}).salt==12)
            assert(game.craft_inventory(1)==nil and game.craft_inventory(4)==nil)
        ''')

    def test_unavailable_data_fails_closed(self):
        self.lua.execute('''
            bag[80]=nil;assert(game.craft_inventory()==nil)
            bag[80]={id=888,count=1,flags=0,price=0};assert(game.craft_inventory()==nil)
            vana.game.zoning=function()return true end
            assert(not game.ready() and game.skill('Cooking')==nil and game.craft_context()==nil)
            vana.game.zoning=function()return false end
            vana.game.self=function()return nil end
            assert(not game.ready())
        ''')

    def test_context_and_skills(self):
        self.lua.execute('''
            assert(game.skill('Cooking')==42 and game.skill('All crafts')==nil)
            local c=game.craft_context();assert(c.id==123 and c.zone==230 and c.idle and c.z==3)
            vana.game.entity=function()return {id=999,x=1,y=2,z=3} end
            assert(game.craft_context()==nil)
        ''')

    def test_player_context_independent_of_selected_target(self):
        self.lua.execute('''
            for _,target in ipairs({0,777,1024}) do
                vana.game.self=function()return 123,230,1,1,0,0,0,target,100,0,0,100 end
                local c=game.craft_context()
                assert(c and c.idle and c.id==123 and c.x==1)
            end
            vana.game.party=function()return {members={{target_index=0}}} end
            assert(game.craft_context()==nil)
            vana.game.party=function()return nil end
            assert(game.craft_context()==nil)
        ''')

    def test_packet_bytes_and_own_callback(self):
        self.lua.execute('''
            local p={};for i=1,36 do p[i]=i end
            game.send_synthesis(p)
            assert(#sent==1 and not sent[1].incoming and sent[1].id==0x096)
            for i=1,36 do assert(sent[1].data:byte(i)==i) end
            local echo='HEAD'..sent[1].data:sub(5)
            assert(not game.is_own_synthesis({injected=false,data=echo}))
            assert(not game.is_own_synthesis({injected=true,data=string.rep('x',36)}))
            assert(game.is_own_synthesis({injected=true,data_modified=echo}))
            assert(not game.is_own_synthesis({injected=true,data=echo}))
            game.send_synthesis(p);now=21
            assert(not game.is_own_synthesis({injected=true,data=echo}))
        ''')

    def test_synchronous_callback_and_invalid_packets(self):
        self.lua.execute('''
            local p={};for i=1,36 do p[i]=0 end
            vana.packets.inject=function(incoming,id,data)
                assert(game.is_own_synthesis({injected=true,data=data}))
            end
            game.send_synthesis(p)
            assert(not pcall(game.send_move,p))
            p[5]=256;assert(not pcall(game.send_synthesis,p))
        ''')

    def test_all_runtime_lua_compiles(self):
        for p in list(ROOT.glob('*.lua'))+list((ROOT/'data').glob('*.lua')):
            self.lua.execute('assert(loadfile('+json.dumps(p.as_posix())+'))')

if __name__ == '__main__':
    unittest.main()
