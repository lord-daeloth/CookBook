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

            vana={imgui=require('imgui'),paths={addon='.'},events={on=function(k,fn)
                ashita.events.register(k=='present' and 'd3d_present' or k,'native_test',fn)
            end},settings={register=function(o)
                return {data=require('settings').load(o.defaults),save=function()end}
            end}}
            if package.loaded.game then package.loaded.game.is_own_synthesis=function()return false end end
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

    def test_lumberjack_gates_both_controls_before_gathering(self):
        self.lua.execute("""
            cfg.craft='Woodworking';cfg.query='Lauan Lumber';cfg.desynth='Hide desynth'
            local bits, reason, bead, button, single
            vana.game={key_items=function()assert(depth==0);return bits end}
            local bag={free=5,slots={}}
            local counts={}
            for i,item in ipairs({{4098,'Wind Crystal'},{689,'Lauan Log'},{1657,'Bundling Twine'}})do
                bag.slots[i]={id=item[1],names={item[2]},slot=i,count=12,flags=0,price=0,stack=12}
                counts[require('filter').normalize(item[2])]=12
            end
            local game=package.loaded.game
            game.inventory=function()return counts end
            game.gather_inventory=function()return {inventory=bag,bags={}} end
            game.craft_inventory=function()return bag end
            -- Controllers capture their inventory providers at addon load.
            package.loaded.CookBook=nil
            require('CookBook')
            cfg.craft='Woodworking';cfg.query='Lauan Lumber';cfg.desynth='Hide desynth'
            book.recipe_header=function(r,label,show,enabled,why)
                if r.outputs[1].count==3 then
                    assert(show);bead=enabled;reason=why;return true,true
                end
                single=enabled;return false,false
            end
            book.craft_button=function(r,enabled)button=enabled;return true end
            events.d3d_present();now=13;events.d3d_present()
            assert(single and not bead and not button and reason:find('Waiting') and #sent==0)
            local function keys(byte)return string.rep(string.char(0),248)..string.char(byte)..string.rep(string.char(0),263)end
            bits=keys(2);events.d3d_present()
            assert(single and not bead and not button and reason=='Missing key item: Lumberjack' and #sent==0)
            bits=keys(4);events.d3d_present()
            assert(bead and button and #sent==1)
        """)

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

    def test_native_character_settings_and_numeric_bag_keys(self):
        self.lua.execute("""
            -- Reload the entry point with a native settings store restoring numeric keys.
            package.loaded.CookBook=nil
            local changed
            vana.settings.register=function(o)
                changed=o.changed
                cfg=o.defaults;cfg.bags={[0]=true,[5]=true,[6]=false,[7]=true,[1]=true}
                return {data=cfg,save=function()end}
            end
            require('CookBook')
            assert(cfg.bags['0'] and cfg.bags['5'] and cfg.bags['7'])
            assert(not cfg.bags['6'] and cfg.bags['1']==nil)
            cfg.bags={[0]=true,[5]=false,[6]=true,[7]=false}
            changed(cfg)
            assert(cfg.bags['6'] and not cfg.bags['5'] and cfg.bags[6]==nil)
        """)

    def test_rankup_checkbox_and_row_label(self):
        self.lua.execute("""
            cfg.craft='Cooking';cfg.query='';cfg.rankups=true
            local headers={};local seen=false
            ui.Checkbox=function(label,value)
                if label=='Rank-up recipes only' then seen=true end
                return false
            end
            ui.CollapsingHeader=function(label)
                headers[#headers+1]=label;return false
            end
            events.d3d_present()
            assert(seen and #headers>0)
            for _,label in ipairs(headers)do assert(label:find('Rank-up:',1,true))end
        """)

    def test_craft_images_follow_recipe_and_disabled_state(self):
        self.lua.execute("""
            local last_texture,last_tint,last_size
            ui.GetContentRegionAvail=function()return 130,400 end
            ui.GetCursorScreenPos=function()return 10,20 end
            ui.InvisibleButton=function(id,size)last_size=size;return true end
            ui.IsItemHovered=function()return false end
            ui.GetWindowDrawList=function()return {AddImage=function(_,texture,a,b,uv1,uv2,tint)
                last_texture=texture;last_tint=tint
                assert(a[1]==10 and a[2]==20 and b[1]<=140)
            end}end
            for _,craft in ipairs({'Alchemy','Bonecraft','Clothcraft','Cooking','Goldsmithing','Leathercraft','Smithing','Woodworking'})do
                book.textures['craft-'..craft:lower()]=craft
                assert(book.craft_button({id='test',craft=craft},true))
                assert(last_texture==craft and math.abs(last_size[2]/last_size[1]-213/865)<0.0001)
                assert(not book.craft_button({id='test',craft=craft},false))
                assert(last_tint==0x73FFFFFF)
            end
        """)

    def test_desynth_artwork_and_possible_results(self):
        self.lua.execute("""
            cfg.craft='Woodworking';cfg.query='Flute';cfg.desynth='Desynth only'
            book.textures['craft-desynth']='craft-desynth'
            book.textures['bead-desynth']='bead-desynth'
            ui.GetContentRegionAvail=function()return 400,400 end
            ui.GetCursorScreenPos=function()return 10,20 end
            ui.GetFrameHeight=function()return 28 end
            ui.BeginTable=function()return true end
            local header,notice
            ui.CollapsingHeader=function(label)header=label;return true end
            ui.TextWrapped=function(text)
                if text:find('Possible results:',1,true) then notice=text end
            end
            package.loaded.game.inventory=function()return {lightngcrystal=1,flute=1}end
            events.d3d_present()
            assert(header:find('Desynth: Flute',1,true))
            assert(notice:find('not a guarantee',1,true))
            local seen={};for _,name in ipairs(draws)do seen[name]=true end
            assert(seen['craft-desynth'] and seen['bead-desynth'])
        """)

    def test_global_tangerine_font_balanced_when_collapsed_and_disabled(self):
        self.lua.execute("""
            book.title_font={};book.font_attempted=true;cfg.font='Tangerine Bold'
            local fonts,pushes=0,0
            ui.PushFont=function()fonts=fonts+1;pushes=pushes+1 end
            ui.PopFont=function()fonts=fonts-1;assert(fonts>=0)end
            events.d3d_present();assert(fonts==0 and pushes>=2)
            ui.Begin=function()depth=1;return false end
            pushes=0;events.d3d_present();assert(fonts==0 and pushes==1)
            cfg.font='Default';pushes=0
            events.d3d_present();assert(fonts==0 and pushes==0)
        """)

    def test_bead_single_attempt_with_slider_six(self):
        self.lua.execute("""
            assert(cfg.font=='Kalam')
            cfg.attempts=6
            book.textures['bead-cooking']='bead-cooking'
            local tables=0
            ui.GetFrameHeight=function()return 28 end
            ui.GetCursorScreenPos=function()return 10,20 end
            ui.BeginTable=function()tables=tables+1;return true end
            ui.EndTable=function()tables=tables-1 end
            ui.CollapsingHeader=function()return false end
            events.d3d_present();now=13;events.d3d_present()
            local recipe
            for _,r in ipairs(require('data.cooking').recipes)do
                if r.outputs[1].name=='Roasted Corn' then recipe=r;break end
            end
            click='CraftOne##'..recipe.id;events.d3d_present()
            assert(#sent==1 and tables==0 and depth==0 and cfg.attempts==6)
            -- A second click while the synthesis is pending cannot queue another batch.
            click='CraftOne##'..recipe.id;events.d3d_present();assert(#sent==1)
            events.packet_in({id=0x06F,data=string.rep(string.char(0),36)})
            now=30;events.d3d_present();now=40;events.d3d_present()
            assert(#sent==1)
        """)

    def test_beads_hidden_without_materials_and_disabled_when_busy(self):
        self.lua.execute("""
            book.textures['bead-cooking']='bead-cooking'
            ui.GetFrameHeight=function()return 28 end
            ui.GetCursorScreenPos=function()return 10,20 end
            ui.BeginTable=function()return true end
            ui.CollapsingHeader=function()return false end
            local buttons=0
            ui.InvisibleButton=function()buttons=buttons+1;return true end
            depth=1
            local r={id='test',craft='Cooking'}
            local expanded,clicked=book.recipe_header(r,'test',false,false)
            assert(not expanded and not clicked and buttons==0)
            expanded,clicked=book.recipe_header(r,'test',true,false,'Busy')
            assert(not expanded and not clicked and buttons==1)
            expanded,clicked=book.recipe_header(r,'test',true,true)
            assert(not expanded and clicked and buttons==2)
            depth=0
        """)

    def test_ingredient_ink_uses_selected_inventory(self):
        self.lua.execute("""
            local colors={};local green,red=false,false
            ui.PushStyleColor=function(id,c)colors[#colors+1]={id=id,c=c} end
            ui.PopStyleColor=function(n)for i=1,(n or 1)do table.remove(colors)end end
            ui.TextWrapped=function(text)
                if text:find(' | Have:',1,true) then
                    local c=colors[#colors].c
                    if text:find('Fire Crystal',1,true) then green=c[2]>c[1]
                    elseif text:find('Millioncorn',1,true) then red=c[1]>c[2] end
                end
            end
            package.loaded.game.inventory=function()return {firecrystal=12,millioncorn=0}end
            events.d3d_present()
            assert(green and red and #colors==0)
        """)

    def test_font_selection_migration_and_fallback(self):
        self.lua.execute("""
            assert(book.font_name({tangerine=true})=='Tangerine Bold')
            assert(book.font_name({tangerine=false})=='Default')
            assert(book.font_name({font='Default',tangerine=true})=='Default')
            assert(book.font_name({font='missing'})=='Default')
            for _,option in ipairs(book.font_options)do
                if option.file then
                    local handle={}
                    book.fonts[option.name]=handle
                    if option.name=='Tangerine Bold' then book.title_font=handle end
                    assert(book.selected_font({font=option.name})==handle)
                end
            end
            assert(book.selected_font({font='Default'})==nil)
            book.fonts.Kalam=nil
            assert(book.selected_font({font='Kalam'})==nil)
        """)

    def test_manual_skill_gain_tracks_while_hidden(self):
        self.lua.execute("""
            cfg.visible=false;events.d3d_present()
            local function packet(target)
                local b={};for i=1,28 do b[i]=0 end
                b[5]=target;b[9]=target;b[13]=56;b[17]=3;b[25]=38
                for i=1,28 do b[i]=string.char(b[i])end
                return table.concat(b)
            end
            local data=packet(1)
            events.packet_in({id=0x029,data=data,injected=true})
            events.d3d_present();assert(cfg.skill_progress.Cooking==130)
            events.packet_in({id=0x029,data=packet(2)})
            events.d3d_present();assert(cfg.skill_progress.Cooking==130)
            events.packet_in({id=0x029,data=data})
            events.packet_in({id=0x06F,data=string.rep(string.char(0),36)})
            events.d3d_present();assert(cfg.skill_progress.Cooking==133)
            assert(#sent==0)
        """)

    def test_texture_release_once(self):
        self.lua.execute('''
            local n=0
            package.preload.ffi=function()return {cast=function(kind,p)
                if kind=='void***' then return {[0]={[2]=function()n=n+1 end}} end
                return p end}end
            book.keep={a={Release=function()n=n+1 end},b={Release=function()n=n+1 end}}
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
            vana.paths.addon='fixture'
            vana.ashita={object=function()return 1 end}
            package.preload.ffi=function()return {
                new=function()return {}end,cdef=function()end,
                cast=function(kind,p)
                    if kind=='uint32_t' then return p.id end
                    if kind=='void***' then return {[0]={[2]=function()releases=releases+1 end}} end
                    return p end,
                C={D3DXCreateTextureFromFileA=function(device,path,out)
                    assert(depth==0);assert(path:find('fixture/images/',1,true)==1)
                    loads=loads+1
                    if fail_at and loads==fail_at then return -1 end
                    out[0]={id=loads,Release=function()releases=releases+1 end};return 0
                end}
            }end
            package.preload.d3d8=function()return {get_device=function()return 1 end}end
            book.release();assert(book.prepare());assert(loads==43)
            assert(book.prepare() and loads==43)
            book.release();assert(releases==43)
            fail_at=46;assert(not book.prepare());assert(releases==45 and book.failed)
            assert(not book.prepare() and loads==46)
        ''')

    def test_clipped_pages_and_parent_balance(self):
        self.lua.execute('''
            ui.BeginChild=function()children=children+1;return false end
            events.d3d_present();assert(depth==0 and children==0)
            ui.Begin=function()depth=1;return false end
            events.d3d_present();assert(depth==0 and children==0)
        ''')

if __name__ == '__main__': unittest.main()
