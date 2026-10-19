-- Explicit wiki/client equivalences; no prefix or fuzzy matching.
local M = {}
local verified = require('data.item_aliases')
local aliases = {
    ["san d'or. flour"] = "san d'orian flour",
    ['la theine cbg.'] = 'la theine cabbage',
}
function M.key(name)
    local value = (name or ''):lower():gsub('^%s+', ''):gsub('%s+$', ''):gsub('%s+', ' ')
    value = aliases[value] or value
    return verified[value] or value
end
return M
