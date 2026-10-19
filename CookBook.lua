addon.name = 'CookBook'
addon.author = 'Daeloth'
addon.version = '0.8.3'
addon.desc = 'Offline crafting recipe browser with ingredient and skill filters.'

require('common')
local imgui = require('imgui')
local settings = require('settings')
local filter = require('filter')
local leveling = require('leveling')
local game = require('game')
local crafting = require('craft').new({now=os.time, context=game.craft_context,
    snapshot=game.craft_inventory, send=game.send_synthesis})
local gathering = require('gather').new({now=os.time,context=game.craft_context,
    snapshot=game.gather_inventory,send=game.send_move,blocked=function()return crafting:reason()end})
local batch = require('batch').new({now=os.time,context=game.craft_context,
    stored=game.gather_inventory,inventory=game.craft_inventory},crafting,gathering)
local catalog = require('data.catalog')
local recipes = require('recipes')
local config = settings.load(T{
    visible = true, craft = 'Cooking', query = '', by_ingredient = false,
    minimum = '', maximum = '', player_level = false, ahead = '5', have = false,
    attempts = 1, source = 'All recipes', suggested = false,
    bags = {['0']=true, ['5']=true, ['6']=true, ['7']=true},
})
local inventory, inventory_message, next_scan = nil, nil, 0
local function remove_restricted_bags()
    for _,id in ipairs({'1','2','4','9'}) do config.bags[id]=nil end
end
remove_restricted_bags()
local function save() settings.save() end
settings.register('settings', 'cookbook_settings', function(updated)
    if updated then config = updated; remove_restricted_bags(); inventory = nil; next_scan = 0 end
end)
local function checkbox(label, key)
    local value = {config[key]}
    if imgui.Checkbox(label, value) then config[key] = value[1]; save() end
end
local function input(label, key, width)
    local value = {config[key]}
    imgui.SetNextItemWidth(width or 160)
    if imgui.InputText(label, value, 128) then config[key] = value[1]; save() end
end
local function draw()
    imgui.SetNextWindowSize({780, 620}, ImGuiCond_FirstUseEver)
    local open = {config.visible}
    if imgui.Begin('CookBook', open) then
        imgui.SetNextItemWidth(200)
        if imgui.BeginCombo('Crafting skill', config.craft) then
            if imgui.Selectable('All crafts', config.craft == 'All crafts') then config.craft = 'All crafts'; save() end
            for _, craft in ipairs(game.crafts) do
                if imgui.Selectable(craft, config.craft == craft) then config.craft = craft; save() end
            end
            imgui.EndCombo()
        end
        imgui.SetNextItemWidth(200)
        if imgui.BeginCombo('Recipe source', config.source or 'All recipes') then
            for _, source in ipairs({'All recipes', 'Standard', 'CatsEyeXI custom'}) do
                if imgui.Selectable(source, config.source == source) then config.source = source; save() end
            end
            imgui.EndCombo()
        end
        input('Search', 'query', 300)
        imgui.SameLine(); checkbox('Search ingredients', 'by_ingredient')
        checkbox('Use player skill level', 'player_level')
        local skill = game.skill(config.craft)
        if config.player_level then
            input('Levels above player skill', 'ahead', 90)
            local low, high = filter.range(config, skill)
            if low then imgui.Text(('Current: %d | Showing: %d-%d'):format(skill, low, high)) end
        else
            input('Minimum level', 'minimum', 90); imgui.SameLine(); input('Maximum level', 'maximum', 90)
        end
        checkbox('Have ingredients (including crystal)', 'have')
        checkbox('Suggested leveling recipes', 'suggested')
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
        if os.time() >= next_scan then inventory, inventory_message = game.inventory(config.bags); next_scan = os.time() + 2 end
        if inventory_message then imgui.TextWrapped(inventory_message) end
        if crafting.message ~= '' then imgui.TextWrapped(crafting.message) end
        if gathering.message ~= '' then imgui.TextWrapped(gathering.message) end
        if batch.message ~= '' then imgui.TextWrapped(batch.message) end
        if batch.active and imgui.Button('Stop crafting') then batch:cancel() end
        if gathering.active and imgui.Button('Cancel gathering') then gathering:cancel() end
        imgui.Separator()
        local stored = game.gather_inventory(config.bags)
        local data = {recipes=recipes.list(catalog, stored)}
        do
            local results, error = filter.select(data.recipes, config, skill, inventory)
            if error then imgui.TextWrapped(error) end
            imgui.Text(('%d / %d recipes'):format(#results, #data.recipes))
            imgui.TextDisabled('Max = synthesis sets from selected bags, including crystals; not output quantity.')
            if imgui.BeginChild('recipes', {0, -65}, true) then
                for _, recipe in ipairs(results) do
                    local nq = recipe.outputs[1]
                    local maximum = filter.max_sets(recipe, inventory)
                    -- Keep expansion state stable when the visible quantity changes.
                    local level = recipe.skills and recipe.skills[config.craft] or recipe.level_label
                    local label = ('Lv. %s | %s x%d | %s max%s%s###%s'):format(
                        tostring(level), nq.name, nq.count, maximum == nil and '?' or tostring(maximum),
                        recipe.source_kind and ' | Custom' or '',
                        recipe.variant and (' | Using '..recipe.variant) or '', recipe.id)
                    local notes = leveling.notes(recipe, config.craft)
                    if notes ~= '' then
                        imgui.TextDisabled('Notes')
                        if imgui.IsItemHovered() then
                            imgui.BeginTooltip()
                            imgui.PushTextWrapPos(450)
                            imgui.TextUnformatted(notes)
                            imgui.PopTextWrapPos()
                            imgui.EndTooltip()
                        end
                    else
                        -- Reserve exactly the same font-scaled space without a tooltip.
                        imgui.PushStyleVar(ImGuiStyleVar_Alpha, 0)
                        imgui.TextDisabled('Notes')
                        imgui.PopStyleVar()
                    end
                    imgui.SameLine()
                    if imgui.CollapsingHeader(label) then
                        if recipe.warning then imgui.TextWrapped(recipe.warning) end
                        imgui.TextWrapped(recipe.requirements)
                        if recipe.variant then imgui.TextWrapped('Ingredient option: '..recipe.variant..'. This batch uses only this option.') end
                        if recipe.ingredients[2] and recipe.ingredients[2].name == 'Any Coffer Key' then
                            imgui.TextWrapped('Carry a coffer key in a selected bag to show its craftable variant.')
                        end
                        for _, output in ipairs(recipe.outputs) do
                            imgui.Text(('%s: %s x%d'):format(output.quality, output.name, output.count))
                        end
                        imgui.Separator()
                        for _, ingredient in ipairs(recipe.ingredients) do
                            local owned = inventory and inventory[filter.normalize(ingredient.name)] or 0
                            imgui.Text(('%s x%d | Have: %d'):format(ingredient.name, ingredient.count, owned))
                        end
                        imgui.TextDisabled('Key items and subcraft requirements are displayed, not checked.')
                        local plan, reason = batch:preview(recipe,config.attempts,stored)
                        if not plan then imgui.PushStyleVar(ImGuiStyleVar_Alpha, 0.45) end
                        local clicked = imgui.Button('Craft##' .. recipe.id)
                        if not plan then imgui.PopStyleVar() end
                        if clicked and plan then batch:start(recipe,config.attempts,config.bags); next_scan = 0 end
                        if plan then imgui.SameLine();imgui.Text(('Up to %d attempt(s), auto-gather included'):format(plan.sets)) end
                        if reason then imgui.TextWrapped(reason) end
                        local can_gather=not batch.active and not gathering:busy() and not crafting:reason()
                        if not can_gather then imgui.PushStyleVar(ImGuiStyleVar_Alpha,0.45) end
                        local gather_clicked=imgui.Button('Gather ingredients##'..recipe.id)
                        if not can_gather then imgui.PopStyleVar() end
                        if gather_clicked and can_gather then gathering:start(recipe,config.bags);next_scan=0 end
                        imgui.SameLine()
                        local can_max=not batch.active and not gathering:busy() and not crafting:reason()
                        if not can_max then imgui.PushStyleVar(ImGuiStyleVar_Alpha,0.45) end
                        local max_clicked=imgui.Button('Gather max sets##'..recipe.id)
                        if not can_max then imgui.PopStyleVar() end
                        if max_clicked and can_max then gathering:start(recipe,config.bags,'max');next_scan=0 end
                        imgui.TextDisabled('Gather uses selected Satchel/Sack/Case bags; does not craft automatically.')
                        imgui.TextDisabled('Max sets includes crystals and existing Inventory; limited to what fits.')
                        imgui.TextDisabled('Craft uses Inventory after gathering; it never refills or extends a running batch.')
                    end
                end
                if #results == 0 then imgui.TextWrapped('No recipes match. Try widening levels, clearing search, or disabling Have ingredients / Suggested leveling recipes.') end
            end
            imgui.EndChild()
            imgui.TextWrapped('Source: BG Wiki craft pages and CatsEyeXI Systems/Synthesis (saved pages).')
            if config.craft == 'All crafts' then imgui.TextWrapped('All crafts: level filters match any listed skill requirement; row level is the first listed skill.') end
            imgui.TextWrapped('Uncertain levels use their lower bound; unknown levels appear only with both level boxes blank.')
        end
    end
    imgui.End()
    if not open[1] then config.visible = false; save() end
end
ashita.events.register('command', 'cookbook_command', function(e)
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
ashita.events.register('d3d_present', 'cookbook_present', function()
    crafting:update()
    gathering:update()
    batch:update()
    if not game.ready() then inventory = nil; next_scan = 0; return end
    if config.visible then draw() end
end)
ashita.events.register('packet_in', 'cookbook_synthesis_result', function(e)
    if e.id == 0x06F and not e.blocked and not e.injected then
        crafting:result(e.data_modified or e.data); next_scan = 0
    end
end)
ashita.events.register('packet_out', 'cookbook_synthesis_observer', function(e)
    if e.id == 0x096 and not e.blocked then
        if batch.active and not crafting.pending then batch:cancel('Batch stopped: another synthesis was started.') end
        crafting:observe_synthesis()
    end
end)
ashita.events.register('unload', 'cookbook_unload', save)
