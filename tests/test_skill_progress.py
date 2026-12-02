import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime
ROOT=Path(__file__).resolve().parents[1]
class SkillProgressTests(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path='+json.dumps(ROOT.as_posix()+'/?.lua;')+'..package.path')
        self.lua.execute('''m=require('skill_progress');p=m.new();saved={}
            function packet(id,gain,target,message)
                local b={};for i=1,28 do b[i]=0 end
                local function put(offset,value,n)
                    for i=1,n do b[offset+i]=value%256;value=math.floor(value/256) end
                end
                put(4,target or 123,4);put(8,target or 123,4)
                put(12,id,4);put(16,gain,4);put(24,message or 38,2)
                for i=1,28 do b[i]=string.char(b[i])end
                return table.concat(b)
            end''')
    def test_fractional_gain_and_multiple_crafts(self):
        self.lua.execute('''p:sync('Woodworking',64,saved,0,123);p:sync('Cooking',30,saved,0,123)
            assert(p:label('Woodworking',64)=='64.0')
            assert(p:apply(packet(49,3),saved,1,123))
            p:apply(packet(56,9),saved,1,123)
            assert(p:label('Woodworking',64)=='64.3' and p:label('Cooking',30)=='30.9')
            assert(saved.Woodworking==643)
            assert(next(m.gains('short',123))==nil)
            assert(next(m.gains(packet(1,9),123))==nil)''')
    def test_whole_level_updates_can_determine_exact_fraction(self):
        self.lua.execute('''p:sync('Woodworking',64,saved,0,123)
            p:apply(packet(49,1),saved,1,123)
            p:sync('Woodworking',65,saved,2,123)
            assert(p:label('Woodworking',65)=='65.0')
            p:sync('Woodworking',65,saved,3,123)
            assert(p:label('Woodworking',65)=='65.0')
            p:apply(packet(49,3),saved,4,123);p:sync('Woodworking',65,saved,6,123)
            assert(p:label('Woodworking',65)=='65.3')''')
    def test_reload_and_unexpected_level_reset_uncertainty(self):
        self.lua.execute('''saved.Woodworking=645;p:sync('Woodworking',64,saved,0,123)
            assert(p:label('Woodworking',64)=='64.5')
            p:reset();p:sync('Woodworking',64,saved,2,123)
            assert(p:label('Woodworking',64)=='64.5')
            p:sync('Woodworking',20,saved,3,123)
            assert(p:label('Woodworking',20)=='20.9')
            assert(p:label('Woodworking',nil)=='?')''')
    def test_stale_whole_value_does_not_discard_pending_gain(self):
        self.lua.execute('''p:sync('Woodworking',64,saved,0,123)
            p:apply(packet(49,9),saved,1,123);p:sync('Woodworking',64,saved,1,123)
            assert(p:label('Woodworking',64)=='64.9')
            p:apply(packet(49,3),saved,2,123);p:sync('Woodworking',64,saved,2,123)
            assert(saved.Woodworking==652)
            p:sync('Woodworking',65,saved,4,123)
            assert(p:label('Woodworking',65)=='65.2')''')
    def test_message_identity_and_loss(self):
        self.lua.execute('''
            assert(next(m.gains(packet(49,3,999),123))==nil)
            assert(next(m.gains(packet(49,3),nil))==nil)
            assert(next(m.gains(packet(49,70,123,53),123))==nil)
            assert(m.gains(packet(49,3,123,310),123).Woodworking==-3)
            assert(next(m.gains(packet(49,0),123))==nil)
        ''')

    def test_reported_three_point_three_gains(self):
        self.lua.execute('''
            p:sync('Woodworking',69,saved,0)
            p:apply(packet(49,3),saved,1,123);p:sync('Woodworking',69,saved,3)
            assert(p:label('Woodworking',69)=='69.3')
            p:apply(packet(49,3),saved,4,123);p:sync('Woodworking',69,saved,6)
            assert(p:label('Woodworking',69)=='69.6')
            p:apply(packet(49,3),saved,7,123);p:sync('Woodworking',70,saved,9)
            assert(p:label('Woodworking',70)=='70.0')
        ''')

if __name__=='__main__':unittest.main()
