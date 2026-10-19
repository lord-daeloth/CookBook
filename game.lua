local normalize = require('filter').normalize
local M = {}
M.crafts = {'Cooking', 'Alchemy', 'Bonecraft', 'Leathercraft', 'Clothcraft', 'Goldsmithing', 'Smithing', 'Woodworking'}
local skill_ids = {Woodworking=1, Smithing=2, Goldsmithing=3, Clothcraft=4, Leathercraft=5, Bonecraft=6, Alchemy=7, Cooking=8}
M.bags = {{0,'Inventory'}, {5,'Satchel'}, {6,'Sack'}, {7,'Case'}, {1,'Mog Safe'}, {9,'Mog Safe 2'}, {2,'Storage'}, {4,'Mog Locker'}}
function M.ready()
    local ok, ready = pcall(function()
        local memory = AshitaCore:GetMemoryManager()
        return memory:GetPlayer():GetLoginStatus() == 2 and memory:GetPlayer():GetIsZoning() == 0
            and memory:GetParty():GetMemberIsActive(0) ~= 0 and memory:GetParty():GetMemberTargetIndex(0) ~= 0
    end)
    return ok and ready
end
function M.skill(craft)
    if not M.ready() then return nil end
    local ok, value = pcall(function() return AshitaCore:GetMemoryManager():GetPlayer():GetCraftSkill(skill_ids[craft]):GetSkill() end)
    if ok and type(value) == 'number' and value >= 0 and value <= 110 then return value end
end
function M.inventory(selected)
    if not M.ready() then return nil, 'Inventory unavailable while logged out or zoning.' end
    local counts, unavailable = {}, {}
    local inventory = AshitaCore:GetMemoryManager():GetInventory()
    local resources = AshitaCore:GetResourceManager()
    for _, bag in ipairs(M.bags) do
        if selected[tostring(bag[1])] then
            local bag_counts = {}
            local ok = pcall(function()
                local maximum = inventory:GetContainerCountMax(bag[1])
                if not maximum or maximum <= 0 then error('Unavailable container') end
                for slot = 1, math.min(maximum, 80) do
                    local entry = inventory:GetContainerItem(bag[1], slot)
                    if entry and entry.Id > 0 and entry.Count > 0 then
                        local resource = resources:GetItemById(entry.Id)
                        if not resource then error('Unavailable item resource') end
                        -- Each stack contributes once per distinct name, even when short/long names agree.
                        local aliases = {}
                        for _, field in ipairs({'Name', 'LogNameSingular'}) do
                            local name = resource[field] and resource[field][1]
                            if name and name ~= '.' then aliases[normalize(name)] = true end
                        end
                        for name in pairs(aliases) do bag_counts[name] = (bag_counts[name] or 0) + entry.Count end
                    end
                end
            end)
            if ok then
                for name, count in pairs(bag_counts) do counts[name] = (counts[name] or 0) + count end
            else unavailable[#unavailable + 1] = bag[2] end
        end
    end
    return counts, #unavailable > 0 and ('Unavailable bags excluded: ' .. table.concat(unavailable, ', ')) or nil
end
return M
