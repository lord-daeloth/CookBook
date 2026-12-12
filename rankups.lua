local M = {}
local key = require('item_names').key
local entries = require('data.rankups')
local function item_key(name)
    local value=key(name)
    if value=='salmon sub sandwich' then return key('Salmon Sub') end
    return value
end
-- Only matching outputs qualify; using a test item as an ingredient does not.
function M.for_recipe(recipe, craft)
    local matches = {}
    if recipe.desynth then return matches end
    for _, entry in ipairs(entries) do
        if (not craft or craft == 'All crafts' or craft == entry.craft)
            and (recipe.craft == entry.craft or (recipe.skills and recipe.skills[entry.craft])) then
            for _, output in ipairs(recipe.outputs or {}) do
                if item_key(output.name) == item_key(entry.item) then
                    matches[#matches + 1] = entry
                    break
                end
            end
        end
    end
    return matches
end
function M.label(matches)
    local labels={}
    for _,entry in ipairs(matches) do labels[#labels+1]=entry.rank end
    return #labels>0 and (' | Rank-up: '..table.concat(labels,', ')) or ''
end
return M
