import json
import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]

class BookTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute('package.path=' + json.dumps(ROOT.as_posix()+'/?.lua;') + '..package.path')
        self.lua.execute('''
            now=10;depth=0;children=0;draws={};click=nil;hover=nil;sent={};cfg=nil
            ImGuiCond_Always=1;ImGuiCond_FirstUseEver=2;ImGuiStyleVar_Alpha=3
            addon={};T=function(x)return x end;os.time=function()return now end
            local last
            ui=setmetatable({
                Begin=function()assert(depth==0);depth=1;return true end,
                End=function()assert(children==0);depth=0 end,
                BeginChild=function()children=children+1;return true end,
                EndChild=function()children=children-1 end,
                GetWindowPos=function()return {100,50}end,
                GetTime=function()return now end,
                GetWindowDrawList=function()return {AddImage=function(_,id,a,b)
                    assert(depth==1);draws[#draws+1]=id;assert(a[1]<b[1] and a[2]<b[2])
                end}end,
                InvisibleButton=function(id,size)last=id;assert(size[1]>0 and size[2]>0)
                    if click==id then click=nil;return true end;return false end,
                IsItemHovered=function()return last==hover end,
                Button=function(id)if click==id then click=nil;return true end;return false end,
                CollapsingHeader=function()return true end,
            },{__index=function()return function()return false end end})
            package.preload.imgui=function()return ui end
            package.preload.common=function()return {}end
            package.preload.settings=function()return {
                load=function(c)cfg=c;c.query='Roasted Corn';return c end,
                save=function()end,register=function()end}end
            local function outside()assert(depth==0,'native operation during rendering')end
            local bag={free=3,slots={
                {slot=1,id=4096,count=12,flags=0,price=0,stack=12,names={'Fire Crystal'}},
                {slot=2,id=4490,count=12,flags=0,price=0,stack=12,names={'Millioncorn'}}}}
            package.loaded.game={crafts={'Cooking'},bags={{0,'Inventory'},{5,'Satchel'}},
                ready=function()outside();return true end,
                skill=function()outside();return 13 end,
                inventory=function()outside();return {firecrystal=12,millioncorn=12}end,
                craft_context=function()outside();return {id=1,zone=230,idle=true,x=0,y=0,z=0}end,
                craft_inventory=function()outside();return bag end,
                gather_inventory=function()outside();return {inventory=bag,bags={}}end,
                send_synthesis=function(p)outside();sent[#sent+1]=p end,
                batch_complete=function()outside()end}
            book=require('book');book.loaded=true
            book.textures={bottom='bottom',top='top',close='close',['arrow-up']='arrow-up',['arrow-down']='arrow-down'}
            for _,t in ipairs(book.tabs)do book.textures[t[2]]=t[2]end
            events={};ashita={events={register=function(k,id,fn)events[k]=fn end}}
            require('CookBook')
        ''')

    def test_layer_order_and_all_bookmark_routes(self):
        self.lua.execute('''
            events.d3d_present()
            assert(#draws==13 and draws[1]=='bottom' and draws[12]=='top' and draws[13]=='close')
            for i,t in ipairs(book.tabs)do assert(draws[i+1]==t[2])end
            for _,t in ipairs(book.tabs)do
                click='bookmark##'..t[2];now=now+1;events.d3d_present()
                if t[1]=='Settings' then assert(book.page=='Settings')
                else assert(book.page==nil and cfg.craft==t[1])end
                assert(depth==0 and children==0)
            end
            click='bookmark##cooking';events.d3d_present();assert(book.page==nil and cfg.craft=='Cooking')
        ''')

    def test_animation_is_bounded_and_relaxes(self):
        self.lua.execute('''
            events.d3d_present();assert(book.offsets.cooking>0)
            hover='bookmark##alchemy';now=11;events.d3d_present()
            assert(book.offsets.alchemy>0 and book.offsets.alchemy<8)
            local before=book.offsets.alchemy;hover=nil;now=12;events.d3d_present()
            assert(book.offsets.alchemy<before)
            local x=0;for i=1,100 do x=book.approach(x,24,1/60)end
            assert(x>23.9 and x<=24)
        ''')

    def test_crafting_dispatches_after_both_pages_close_and_hide_skips_drawing(self):
        self.lua.execute('''
            events.d3d_present();now=13;events.d3d_present()
            local recipe
            for _,r in ipairs(require('data.cooking').recipes)do
                if r.outputs[1].name=='Roasted Corn' then recipe=r;break end
            end
            click='Craft##'..recipe.id;events.d3d_present();assert(#sent==1 and depth==0)
            click='Close##book';events.d3d_present();assert(not cfg.visible)
            local n=#draws;events.d3d_present();assert(#draws==n and #sent==1)
        ''')

    def test_texture_release_once(self):
        self.lua.execute('''
            local n=0;book.keep={a={Release=function()n=n+1 end},b={Release=function()n=n+1 end}}
            book.release();book.release();assert(n==2 and not book.loaded and next(book.textures)==nil)
        ''')

    def test_page_scroll_controls_and_extra_space(self):
        self.lua.execute('''
            local moved,padding,buttons=nil,0,{}
            ui.GetScrollY=function()return 0 end
            ui.GetScrollMaxY=function()return 400 end
            ui.SetScrollY=function(n)assert(children==1);moved=n end
            ui.Dummy=function(size)padding=size[2]end
            ui.InvisibleButton=function(id)
                buttons[id]=true
                return id=='v##scroll_down_right'
            end
            events.d3d_present()
            assert(padding==520*book.scale and not buttons['^##scroll_up_right'])
            assert(book.scroll_requests.right==240*book.scale)
            ui.InvisibleButton=function()return false end
            events.d3d_present();assert(moved==240*book.scale)
            ui.GetScrollY=function()return 400 end
            buttons={};ui.InvisibleButton=function(id)buttons[id]=true;return id=='^##scroll_up_right'end
            events.d3d_present()
            assert(not buttons['v##scroll_down_right'])
            assert(book.scroll_requests.right==400-240*book.scale)
        ''')

    def test_texture_loading_is_cached_and_partial_failure_releases(self):
        self.lua.execute('''
            local loads,releases=0,0
            addon.path='fixture/'
            package.preload.ffi=function()return {
                new=function()return {}end,
                cast=function(kind,p)if kind=='uint32_t' then return p.id end;return p end,
                C={D3DXCreateTextureFromFileA=function(device,path,out)
                    assert(depth==0);assert(path:find('fixture/images/',1,true)==1)
                    loads=loads+1
                    if fail_at and loads==fail_at then return -1 end
                    out[0]={id=loads,Release=function()releases=releases+1 end};return 0
                end}
            }end
            package.preload.d3d8=function()return {get_device=function()return 1 end}end
            book.release();assert(book.prepare());assert(loads==15)
            assert(book.prepare() and loads==15)
            book.release();assert(releases==15)
            fail_at=18;assert(not book.prepare());assert(releases==17 and book.failed)
            assert(not book.prepare() and loads==18)
        ''')

    def test_clipped_pages_and_parent_balance(self):
        self.lua.execute('''
            ui.BeginChild=function()children=children+1;return false end
            events.d3d_present();assert(depth==0 and children==0)
            ui.Begin=function()depth=1;return false end
            events.d3d_present();assert(depth==0 and children==0)
        ''')

if __name__ == '__main__': unittest.main()
