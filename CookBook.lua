addon.name = 'CookBook'
addon.author = 'Daeloth'
addon.version = '1.2.2'
addon.desc = 'Offline crafting recipe browser with ingredient and skill filters.'

local imgui = require('native_ui')
local filter = require('filter')
local rankups = require('rankups')
local game = require('game')
local key_items = require('key_items')
local owned_keys
local book = require('book')
local skill_progress=require('skill_progress').new()
local skill_packets={}
local crafting = require('craft').new({now=os.time, context=game.craft_context,
    snapshot=game.craft_inventory, send=game.send_synthesis})
local gathering = require('gather').new({now=os.time,context=game.craft_context,
    snapshot=game.gather_inventory,send=game.send_move,blocked=function()return crafting:reason()end})
local batch = require('batch').new({now=os.time,context=game.craft_context,
    requirement=function(recipe) return key_items.reason(recipe,owned_keys) end,
    stored=game.gather_inventory,inventory=game.craft_inventory,complete=game.batch_complete},crafting,gathering)
local catalog = require('data.catalog')
local recipes = require('recipes')
local inventory, inventory_message, next_scan = nil, nil, 0
local function normalize_settings(data)
    data.font=book.font_name(data)
    if type(data.skill_progress)~='table' then data.skill_progress={} end
    -- Native JSON stores may restore whole-number bag keys as numbers.
    local bags=data.bags or {}
    data.bags={}
    for _,id in ipairs({0,5,6,7}) do
        local value=bags[tostring(id)]
        if value==nil then value=bags[id] end
        data.bags[tostring(id)]=value==true
    end
    data.bags['0']=true
end
local store = vana.settings.register({scope='character', changed=function(data)
    normalize_settings(data)
    owned_keys=nil
    skill_progress:reset();skill_packets={}
    inventory=nil; next_scan=0
    batch:cancel('Batch stopped: character settings changed.')
    gathering:cancel()
end, defaults={
    visible = true, craft = 'Cooking', query = '', by_ingredient = false,
    minimum = '', maximum = '', player_level = false, below = '', ahead = '5', have = false,
    attempts = 1, source = 'All recipes', desynth = 'All recipes', suggested = false, rankups = false, tangerine = false, font = 'Kalam', skill_progress = {}, text_size = 100, book_scale = 0.7,
    bags = {['0']=true, ['5']=true, ['6']=true, ['7']=true},
}})
local config = store.data
normalize_settings(config)
local function save() store:save() end
local function checkbox(label, key)
    local value = {config[key]}
    if imgui.Checkbox(label, value) then config[key] = value[1]; save() end
end
local function font_dropdown()
    imgui.SetNextItemWidth(230)
    local current=book.font_name(config)
    if imgui.BeginCombo('Font',current=='Default' and 'System font' or current) then
        for _,option in ipairs(book.font_options) do
            if imgui.Selectable(option.label or option.name,current==option.name) then
                config.font=option.name
                save()
            end
        end
        imgui.EndCombo()
    end
    if current~='Default' and not book.selected_font(config) then
        imgui.TextWrapped('Selected font unavailable; using the system font.')
    end
end
local function input(label, key, width)
    local value = {config[key]}
    imgui.SetNextItemWidth(width or 160)
    -- VanaCore exposes a dedicated cursor color; older Ashita uses Text.
    local color = ImGuiCol_InputTextCursor or ImGuiCol_Text
    if color then imgui.PushStyleColor(color, {1, 1, 1, 1}) end
    local changed = imgui.InputText(label, value, 128)
    if color then imgui.PopStyleColor() end
    if changed then config[key] = value[1]; save() end
end
local function desynth_dropdown()
    imgui.SetNextItemWidth(180)
    if imgui.BeginCombo('Desynthesis',config.desynth or 'All recipes') then
        for _,mode in ipairs({'All recipes','Desynth only','Hide desynth'}) do
            if imgui.Selectable(mode,config.desynth==mode) then config.desynth=mode;save() end
        end
        imgui.EndCombo()
    end
end
local function draw_rows(results, stored)
    local action
                for _, recipe in ipairs(results) do
                    local nq = recipe.outputs[1]
                    local maximum = filter.max_sets(recipe, inventory)
                    -- Keep expansion state stable when the visible quantity changes.
                    local level = recipe.skills and recipe.skills[config.craft] or recipe.level_label
                    local ranks = rankups.for_recipe(recipe, config.craft)
                    local label = ('Lv. %s | %s x%d | %s max%s%s%s###%s'):format(
                        tostring(level), nq.name, nq.count, maximum == nil and '?' or tostring(maximum),
                        recipe.source_kind and ' | Custom' or '',
                        recipe.variant and (' | Using '..recipe.variant) or '', rankups.label(ranks), recipe.id)
                    if recipe.desynth then
                        label = ('Lv. %s | Desynth: %s | %s max###%s'):format(
                            tostring(level),recipe.ingredients[2].name,maximum == nil and '?' or tostring(maximum),recipe.id)
                    end
                    local ready = maximum ~= nil and maximum >= 1
                    local quick_plan, quick_reason
                    if ready then quick_plan, quick_reason = batch:preview(recipe,1,stored) end
                    local expanded, quick = book.recipe_header(recipe,label,ready,quick_plan ~= nil,quick_reason)
                    if quick and quick_plan and not action then
                        action = function() batch:start(recipe,1,config.bags); next_scan = 0 end
                    end
                    if expanded then
                        for _,entry in ipairs(ranks) do
                            imgui.TextWrapped(('Rank-up: %s (%s), skill %d-%d. Turn-in: %s.'):format(
                                entry.rank,entry.craft,entry.minimum,entry.maximum,entry.requirements))
                            if entry.rank == 'Expert' then
                                imgui.TextWrapped('The wiki requires an HQ crystal for this test. The Craft button uses the crystal listed in this recipe; it does not substitute an HQ crystal.')
                            end
                        end
                        if recipe.warning then imgui.TextWrapped(recipe.warning) end
                        imgui.TextWrapped(recipe.requirements)
                        if recipe.variant then imgui.TextWrapped('Ingredient option: '..recipe.variant..'. This batch uses only this option.') end
                        if recipe.ingredients[2] and recipe.ingredients[2].name == 'Any Coffer Key' then
                            imgui.TextWrapped('Carry a coffer key in a selected bag to show its craftable variant.')
                        end
                        if recipe.desynth then
                            imgui.TextWrapped('Possible results: the listed NQ output is the typical result, not a guarantee. Desynthesis may return other materials; listed HQ results are alternatives, not additional rewards.')
                        end
                        for _, output in ipairs(recipe.outputs) do
                            imgui.TextWrapped(('%s: %s x%s%s'):format(output.quality, output.name,
                                output.count_label or tostring(output.count),output.note and (' ('..output.note..')') or ''))
                        end
                        imgui.Separator()
                        local required = filter.required(recipe)
                        for _, ingredient in ipairs(recipe.ingredients) do
                            local key = filter.normalize(ingredient.name)
                            local owned = inventory and inventory[key] or 0
                            imgui.PushStyleColor(ImGuiCol_Text, owned >= required[key]
                                and {0.12,0.32,0.12,1} or {0.48,0.10,0.08,1})
                            imgui.TextWrapped(('%s x%d | Have: %d'):format(ingredient.name, ingredient.count, owned))
                            imgui.PopStyleColor()
                        end
                        imgui.TextDisabled('Subcraft levels are not checked.')
                        local plan, reason = batch:preview(recipe,config.attempts,stored)
                        local clicked = book.craft_button(recipe, plan ~= nil)
                        if clicked and plan and not action then
                            action = function() batch:start(recipe,config.attempts,config.bags); next_scan = 0 end
                        end
                        if plan then imgui.TextWrapped(('Up to %d attempt(s), auto-gather included'):format(plan.sets)) end
                        if reason then imgui.TextWrapped(reason) end

                    end
                end
    return action
end
local function draw_book(skill, stored)
    local action
    local old_craft = config.craft
    local shown,changed = book.begin(config)
    if changed then save() end
    if old_craft ~= config.craft then skill = nil end
    local size = math.max(75, math.min(160, tonumber(config.text_size) or 100))
    if shown then
        book.heading(config,skill,skill_progress:label(config.craft,skill))
        if book.page_begin('left',size) then
            if book.page == 'Settings' then
                imgui.TextUnformatted('Make this book your own')
                imgui.Separator()
                local text={size}
                imgui.SetNextItemWidth(160)
                if imgui.SliderInt('Text size (%)',text,75,160) then config.text_size=text[1];save() end
                font_dropdown()
                local scale={math.floor(book.scale*100+0.5)}
                imgui.SetNextItemWidth(160)
                if imgui.SliderInt('Book size (%)',scale,45,100) then config.book_scale=scale[1]/100;save() end
                imgui.TextWrapped('Drag an empty part of the book to move it. Each page scrolls independently.')
                imgui.Separator()
                imgui.TextUnformatted('Ingredient storage')
                for _,bag in ipairs(game.bags) do
                    local key=tostring(bag[1]);local value={config.bags[key]==true}
                    if imgui.Checkbox(bag[2],value) then config.bags[key]=value[1];next_scan=0;save() end
                end
                imgui.TextWrapped('Only Inventory, Satchel, Sack and Case are used. Gathering leaves room for the result.')
            else
                imgui.TextUnformatted('Find a recipe')
                imgui.Separator()
                imgui.SetNextItemWidth(180)
                if imgui.BeginCombo('Source',config.source or 'All recipes') then
                    for _,source in ipairs({'All recipes','Standard','CatsEyeXI custom'}) do
                        if imgui.Selectable(source,config.source==source) then config.source=source;save() end
                    end
                    imgui.EndCombo()
                end
                input('Search','query',180)
                checkbox('Search ingredients','by_ingredient')
                input('Minimum level','minimum',65)
                input('Maximum level','maximum',65)
                checkbox('Use player skill - '..(skill and tostring(skill) or '?')..'###book_player','player_level')
                if config.player_level then
                    input('Levels below (blank = all)','below',65)
                    input('Levels above','ahead',65)
                    local low,high = filter.range(config,skill)
                    if low then imgui.Text(('Showing levels %d-%d'):format(low,high)) end
                end
                checkbox('Have ingredients','have')
                desynth_dropdown()
                checkbox('Suggested leveling recipes','suggested')
                checkbox('Rank-up recipes only','rankups')
                local attempts={math.max(1,math.min(6,math.floor(tonumber(config.attempts) or 1)))}
                config.attempts=attempts[1]
                imgui.SetNextItemWidth(140)
                if imgui.SliderInt('Craft attempts',attempts,1,6) then config.attempts=math.max(1,math.min(6,attempts[1]));save() end
                if imgui.Button('Refresh inventory') then next_scan=0 end
            end
            imgui.Separator()
            if inventory_message then imgui.TextWrapped(inventory_message) end
            for _,controller in ipairs({crafting,gathering,batch}) do
                if controller.message~='' then imgui.TextWrapped(controller.message) end
            end
            if batch.active and imgui.Button('Stop crafting') then action=function()batch:cancel()end end
            if gathering.active and imgui.Button('Cancel gathering') then action=function()gathering:cancel()end end
        end
        book.page_end()
        if book.page_begin('right',size) then
            if book.page=='Settings' then
                imgui.TextUnformatted('A note from the kitchen')
                imgui.Separator()
                imgui.TextWrapped('Choose a bookmark to browse a craft. The checklist bookmark includes all crafts. Hover a ribbon to see its name.')
                imgui.TextWrapped('Expand a recipe to see its ingredients and crafting buttons. Max means complete synthesis sets, including crystals, across your selected bags.')
                imgui.TextWrapped('Craft gathers the ingredients for up to six attempts. Each click starts one bounded batch; it never refills or extends itself.')
                imgui.TextWrapped('Craft and bead buttons require the listed key item. Subcraft levels are not checked.')
                imgui.TextWrapped('/cb shows or hides the book. /cb stop cancels a running batch. Close hides the book without cancelling a batch.')
                imgui.Separator()
                imgui.TextWrapped('Recipes: BG Wiki and CatsEyeXI Systems/Synthesis. Suggested leveling recipes: CatsEyeXI Crafting Guide.')
            else
                local list=recipes.list(catalog,stored)
                local results,error=filter.select(list,config,skill,inventory)
                imgui.Text(('%d recipes | %s'):format(#results,config.craft))
                imgui.TextWrapped('Max = complete sets, including crystals.')
                if error then imgui.TextWrapped(error) end
                imgui.Separator()
                local recipe_action=draw_rows(results,stored)
                action=action or recipe_action
                if #results==0 then imgui.TextWrapped('No matching recipes. Try clearing a filter on the left page.') end
            end
        end
        book.page_end()
    end
    book.finish()
    if action then action() end
end
local function draw()
    -- Keep native manager reads and action dispatch outside ImGui's Begin/End
    -- scope. Rendering uses only copied Lua snapshots and pure preview logic.
    local skill = game.skill(config.craft)
    local stored = game.gather_inventory(config.bags)
    if os.time() >= next_scan then
        inventory, inventory_message = game.inventory(config.bags)
        next_scan = os.time() + 2
    end
    local artwork_ready=book.prepare()
    local chosen_font=book.selected_font(config)
    local font_pushed=chosen_font and pcall(imgui.PushFont,chosen_font)
    if artwork_ready then
        draw_book(skill, stored)
        if font_pushed then imgui.PopFont() end
        return
    end
    local action
    imgui.SetNextWindowSize({780, 620}, ImGuiCond_FirstUseEver)
    local open = {config.visible}
    if imgui.Begin('CookBook', open) then
        local size = {math.max(75, math.min(160, tonumber(config.text_size) or 100))}
        imgui.SetWindowFontScale(size[1] / 100)
        imgui.SetNextItemWidth(200)
        if imgui.BeginCombo('Crafting skill', config.craft) then
            if imgui.Selectable('All crafts', config.craft == 'All crafts') then config.craft = 'All crafts'; skill = nil; save() end
            for _, craft in ipairs(game.crafts) do
                if imgui.Selectable(craft, config.craft == craft) then config.craft = craft; skill = nil; save() end
            end
            imgui.EndCombo()
        end
        imgui.SameLine(0, 24)
        imgui.SetNextItemWidth(200)
        if imgui.BeginCombo('Recipe source', config.source or 'All recipes') then
            for _, source in ipairs({'All recipes', 'Standard', 'CatsEyeXI custom'}) do
                if imgui.Selectable(source, config.source == source) then config.source = source; save() end
            end
            imgui.EndCombo()
        end
        input('Search', 'query', 300)
        imgui.SameLine(); checkbox('Search ingredients', 'by_ingredient')
        input('Minimum level', 'minimum', 90); imgui.SameLine(); input('Maximum level', 'maximum', 90)
        checkbox('Use player skill level - '..(skill and tostring(skill) or 'unavailable')..'###player_level', 'player_level')
        if config.player_level then
            input('Levels below player skill', 'below', 90)
            imgui.SameLine(0, 24)
            input('Levels above player skill', 'ahead', 90)
            local low, high = filter.range(config, skill)
            if low then imgui.Text(('Current: %d | Showing: %d-%d'):format(skill, low, high)) end
        end
        imgui.SetNextItemWidth(200)
        if imgui.SliderInt('Text size (%)', size, 75, 160) then config.text_size = size[1]; save() end
        font_dropdown()
        checkbox('Have ingredients (including crystal)', 'have')
        desynth_dropdown()
        checkbox('Suggested leveling recipes', 'suggested')
        checkbox('Rank-up recipes only', 'rankups')
        local attempts={math.max(1,math.min(6,math.floor(tonumber(config.attempts) or 1)))}
        config.attempts=attempts[1]
        imgui.SetNextItemWidth(200)
        if imgui.SliderInt('Craft attempts',attempts,1,6) then
            config.attempts=math.max(1,math.min(6,math.floor(attempts[1])));save()
        end
        imgui.TextDisabled('Craft auto-gathers first. Each click starts at most 6 attempts; failures count.')
        if imgui.CollapsingHeader('Storage selection') then
            for _, bag in ipairs(game.bags) do
                local key = tostring(bag[1])
                local value = {config.bags[key] == true}
                if imgui.Checkbox(bag[2], value) then config.bags[key] = value[1]; next_scan = 0; save() end
                if bag[1] ~= 7 and bag[1] ~= 4 then imgui.SameLine() end
            end
            imgui.TextWrapped('Counts items across selected Inventory, Satchel, Sack and Case bags. Gathering moves ingredients into Inventory before crafting.')
        end
        if imgui.Button('Refresh inventory') then next_scan = 0 end
        if inventory_message then imgui.TextWrapped(inventory_message) end
        if crafting.message ~= '' then imgui.TextWrapped(crafting.message) end
        if gathering.message ~= '' then imgui.TextWrapped(gathering.message) end
        if batch.message ~= '' then imgui.TextWrapped(batch.message) end
        if batch.active and imgui.Button('Stop crafting') then batch:cancel() end
        if gathering.active and imgui.Button('Cancel gathering') then gathering:cancel() end
        imgui.Separator()
        local data = {recipes=recipes.list(catalog, stored)}
        do
            local results, error = filter.select(data.recipes, config, skill, inventory)
            if error then imgui.TextWrapped(error) end
            imgui.Text(('%d / %d recipes'):format(#results, #data.recipes))
            imgui.TextDisabled('Max = synthesis sets from selected bags, including crystals; not output quantity.')
            if imgui.BeginChild('recipes', {0, -65}, true) then
                -- Child windows have their own font scale in this runtime.
                imgui.SetWindowFontScale(size[1] / 100)
                action = draw_rows(results, stored) or action
                if #results == 0 then imgui.TextWrapped('No recipes match. Try widening levels, clearing search, or disabling Have ingredients / Suggested leveling recipes / Rank-up recipes only.') end
            end
            imgui.EndChild()
            imgui.TextWrapped('Source: BG Wiki craft pages, CatsEyeXI Systems/Synthesis, and FFXIclopedia Desynthesis (saved pages).')
            if config.craft == 'All crafts' then imgui.TextWrapped('All crafts: level filters match any listed skill requirement; row level is the first listed skill.') end
            imgui.TextWrapped('Uncertain levels use their lower bound; unknown levels appear only with both level boxes blank.')
        end
    end
    imgui.End()
    if font_pushed then imgui.PopFont() end
    if not open[1] then config.visible = false; save() end
    if action then action() end
end
vana.events.on('command', function(e)
    local root, arg = e.command:lower():match('^%s*(%S+)%s*(.-)%s*$')
    if root ~= '/cookbook' and root ~= '/cb' then return end
    e.blocked = true
    if arg == '' then config.visible = not config.visible
    elseif arg == 'show' then config.visible = true
    elseif arg == 'hide' then config.visible = false
    elseif arg == 'refresh' then next_scan = 0
    elseif arg == 'stop' then batch:cancel();gathering:cancel()
    else print('[CookBook] /cb [show|hide|refresh|stop]') end
    save()
end)
-- Packet callbacks only copy data or clear Lua state. In particular, do not
-- query native player/entity managers while a zone packet is being dispatched.
local zone_wait = false
local resume_after = 0
local queued_result = nil
local unavailable = false
local function suspend()
    owned_keys=nil
    skill_progress:reset();skill_packets={}
    batch:cancel('Batch stopped: player/zone unavailable.')
    if gathering.active then gathering:stop('Gathering stopped: player/zone unavailable. Sent transfers may still finish.') end
    crafting:reset()
    queued_result = nil
    inventory = nil
    next_scan = 0
end
vana.events.on('present', function()
    if zone_wait or os.time() < resume_after then return end
    if not game.ready() then
        if not unavailable then suspend() end
        unavailable = true
        return
    end
    unavailable = false
    if config.visible or batch.active then owned_keys=key_items.read() end
    local player_context=game.craft_context()
    local progress_changed=false
    for _,data in ipairs(skill_packets) do
        if skill_progress:apply(data,config.skill_progress,os.time(),player_context and player_context.id) then progress_changed=true end
    end
    skill_packets={}
    for _,craft in ipairs(game.crafts) do
        skill_progress:sync(craft,game.skill(craft),config.skill_progress,os.time())
    end
    if progress_changed then save() end
    crafting:update()
    if queued_result then
        local data = queued_result
        queued_result = nil
        crafting:result(data)
        next_scan = 0
    end
    gathering:update()
    batch:update()
    if config.visible then draw() end
end)
vana.events.on('packet_in', function(e)
    if e.blocked or e.injected then return end
    if e.id == 0x00B then -- zone response: suspend until the next zone update
        zone_wait = true
        suspend()
    elseif e.id == 0x00A then -- zone update: let the client finish rebuilding state
        suspend()
        zone_wait = false
        resume_after = os.time() + 2
    elseif e.id==0x029 and not zone_wait then
        local data=e.data_modified or e.data
        if type(data)=='string' and #data>=28 then
            local message=(data:byte(25)+256*data:byte(26))%32768
            if message==38 or message==310 then skill_packets[#skill_packets+1]=data end
        end
    elseif e.id == 0x06F and not zone_wait then
        local data = e.data_modified or e.data
        if type(data)=='string' and #data>=36 then
            if crafting.pending and not queued_result then queued_result=data end
        end
    end
end)
vana.events.on('packet_out', function(e)
    if e.id == 0x096 and not e.blocked and not game.is_own_synthesis(e) then
        if batch.active and not crafting.pending then batch:cancel('Batch stopped: another synthesis was started.') end
        crafting:observe_synthesis()
    end
end)
vana.events.on('unload', function() save();book.release() end)
