local M = {}
local leveling = require('leveling')
local rankups = require('rankups')
local item_names = require('item_names')
function M.normalize(value)
    return item_names.key(value):gsub('[%p%s]', '')
end
function M.required(recipe)
    local result = {}
    for _, ingredient in ipairs(recipe.ingredients) do
        local key = M.normalize(ingredient.name)
        result[key] = (result[key] or 0) + ingredient.count
    end
    return result
end
function M.have(recipe, inventory)
    if not inventory then return false end
    for name, count in pairs(M.required(recipe)) do
        if (inventory[name] or 0) < count then return false end
    end
    return true
end
function M.max_sets(recipe, inventory)
    if not inventory then return nil end
    local maximum = math.huge
    for name, count in pairs(M.required(recipe)) do
        if count <= 0 then return 0 end
        maximum = math.min(maximum, math.floor((inventory[name] or 0) / count))
    end
    return maximum == math.huge and 0 or maximum
end
function M.range(options, skill)
    if options.player_level then
        if skill == nil then return nil, nil, 'Player skill unavailable.' end
        local ahead = tonumber(options.ahead)
        if not ahead or ahead < 0 or ahead > 110 or ahead % 1 ~= 0 then
            return nil, nil, 'Levels above must be a whole number from 0 to 110.'
        end
        local low = 0
        local below_text = tostring(options.below or ''):match('^%s*(.-)%s*$')
        if below_text ~= '' then
            local below = tonumber(below_text)
            if not below or below < 0 or below > 110 or below % 1 ~= 0 then
                return nil, nil, 'Levels below must be blank or a whole number from 0 to 110.'
            end
            low = math.max(0, math.floor(skill) - below)
        end
        return low, math.min(150, math.floor(skill) + ahead)
    end
    local low = options.minimum == '' and 0 or tonumber(options.minimum)
    local high = options.maximum == '' and 150 or tonumber(options.maximum)
    if not low or not high or low < 0 or high > 150 or low > high or low % 1 ~= 0 or high % 1 ~= 0 then
        return nil, nil, 'Enter whole levels from 0 to 150, with minimum <= maximum.'
    end
    return low, high
end
function M.select(recipes, options, skill, inventory)
    if options.player_level and options.craft == 'All crafts' then
        return {}, 'Choose a specific craft to use your player skill level.'
    end
    local low, high, error = M.range(options, skill)
    if error then return {}, error end
    local result, query = {}, (options.query or ''):lower()
    for _, recipe in ipairs(recipes) do
        local level = recipe.skills and recipe.skills[options.craft] or recipe.level
        local unknown = level < 0 and not options.player_level and options.minimum == '' and options.maximum == ''
        local level_match = unknown or (level >= low and level <= high)
        if options.craft == 'All crafts' and recipe.skills then
            level_match = false
            for _, required in pairs(recipe.skills) do
                if required >= low and required <= high then level_match = true end
            end
        end
        local craft_match = options.craft == 'All crafts' or recipe.craft == options.craft
            or (recipe.skills and recipe.skills[options.craft] ~= nil)
        local source_match = not options.source or options.source == 'All recipes'
            or options.source == (recipe.source_kind or 'Standard')
        local suggested_match = not options.suggested or leveling.suggested(recipe, options.craft)
        local desynth_match = (options.desynth ~= 'Desynth only' or recipe.desynth)
            and (options.desynth ~= 'Hide desynth' or not recipe.desynth)
        if craft_match and source_match and level_match and suggested_match and desynth_match
            and (not options.rankups or #rankups.for_recipe(recipe, options.craft)>0) then
            local matches = query == ''
            for _, entry in ipairs(options.by_ingredient and recipe.ingredients or recipe.outputs) do
                if entry.name:lower():find(query, 1, true) then matches = true end
            end
            if recipe.desynth and not options.by_ingredient
                and recipe.ingredients[2].name:lower():find(query,1,true) then matches = true end
            if matches and (not options.have or M.have(recipe, inventory)) then result[#result + 1] = recipe end
        end
    end
    return result
end
return M
