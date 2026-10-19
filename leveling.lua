local data = require('data.leveling').by_recipe
local M = {}
function M.suggested(recipe, craft)
    local entry = data[recipe.id]
    return entry ~= nil and (craft == 'All crafts' or entry[craft] ~= nil)
end
function M.notes(recipe, craft)
    local parts = {}
    if recipe.notes and recipe.notes ~= '' then
        parts[#parts+1] = 'Recipe notes: '..recipe.notes
    end
    local entries = data[recipe.id] or {}
    local crafts = {}
    for name in pairs(entries) do
        if craft == 'All crafts' or craft == name then crafts[#crafts+1] = name end
    end
    table.sort(crafts)
    for _, name in ipairs(crafts) do
        local entry = entries[name]
        local notes = {}
        if entry.notes ~= '' then notes[#notes+1] = entry.notes end
        if entry.explanation ~= '' then notes[#notes+1] = entry.explanation end
        if #notes > 0 then
            parts[#parts+1] = ('Leveling guide (%s, listed cap %d):\n%s'):format(name,entry.cap,table.concat(notes,'\n'))
        end
    end
    return table.concat(parts, '\n\n')
end
return M
