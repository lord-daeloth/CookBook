-- Explicit wiki/client equivalences; no prefix or fuzzy matching.
local M = {}
local aliases = {
    ["san d'or. flour"] = "san d'orian flour",
    ['la theine cbg.'] = 'la theine cabbage',
}
function M.key(name)
    local value = (name or ''):lower():gsub('^%s+', ''):gsub('%s+$', ''):gsub('%s+', ' ')
    return aliases[value] or value
end
return M
