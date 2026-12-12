-- Build a browsing list without mutating the offline catalog or active batches.
local M = {}
local custom = require('data.catseye')
local desynth = require('data.desynth')
local cached_catalog, cached_keys, cached_list
function M.list(catalog, stored)
    local result, keys = {}, {}
    local function scan(snapshot)
        for _, slot in ipairs(snapshot and snapshot.slots or {}) do
            for _, name in ipairs(slot.names or {}) do
                if name:lower():match(' coffer key$') then
                    -- One choice per item ID, even when the resource has aliases.
                    keys[slot.id] = keys[slot.id] or name
                end
            end
        end
    end
    if stored then
        scan(stored.inventory)
        for _, id in ipairs({5,6,7}) do scan((stored.bags or {})[id]) end
    end
    local signature = {}
    for id, name in pairs(keys) do signature[#signature+1] = tostring(id)..':'..name end
    table.sort(signature)
    signature = table.concat(signature, '|')
    if cached_catalog == catalog and cached_keys == signature then return cached_list end
    for _, data in pairs(catalog) do
        for _, recipe in ipairs(data.recipes) do result[#result+1] = recipe end
    end
    for _, recipe in ipairs(desynth.recipes) do result[#result+1] = recipe end
    for _, recipe in ipairs(custom.recipes) do
        local wildcard
        for i, ingredient in ipairs(recipe.ingredients) do
            if ingredient.name == 'Any Coffer Key' then wildcard = i end
        end
        if wildcard and next(keys) then
            for id, name in pairs(keys) do
                local variant = {}
                for k,v in pairs(recipe) do variant[k] = v end
                variant.ingredients = {}
                for i, ingredient in ipairs(recipe.ingredients) do
                    variant.ingredients[i] = {name=i == wildcard and name or ingredient.name, count=ingredient.count}
                end
                variant.variant = name
                variant.id = recipe.id .. '-key-' .. tostring(id)
                result[#result+1] = variant
            end
        else
            result[#result+1] = recipe
        end
    end
    table.sort(result, function(a,b)
        if a.level ~= b.level then return a.level < b.level end
        if a.outputs[1].name ~= b.outputs[1].name then return a.outputs[1].name < b.outputs[1].name end
        return a.id < b.id
    end)
    cached_catalog, cached_keys, cached_list = catalog, signature, result
    return result
end
return M
