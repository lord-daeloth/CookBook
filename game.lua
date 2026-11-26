local normalize = require('filter').normalize
local M = {}
M.crafts = {'Cooking', 'Alchemy', 'Bonecraft', 'Leathercraft', 'Clothcraft', 'Goldsmithing', 'Smithing', 'Woodworking'}
local skill_ids = {Woodworking=1, Smithing=2, Goldsmithing=3, Clothcraft=4, Leathercraft=5, Bonecraft=6, Alchemy=7, Cooking=8}
M.bags = {{0,'Inventory'}, {5,'Satchel'}, {6,'Sack'}, {7,'Case'}}
function M.ready()
    local ok, ready = pcall(function()
        local memory = AshitaCore:GetMemoryManager()
        return memory:GetPlayer():GetLoginStatus() == 2 and memory:GetPlayer():GetIsZoning() == 0
            and memory:GetParty():GetMemberIsActive(0) ~= 0 and memory:GetParty():GetMemberTargetIndex(0) ~= 0
    end)
    return ok and ready
end
function M.skill(craft)
    if not skill_ids[craft] then return nil end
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
function M.craft_context()
    if not M.ready() then return nil end
    local ok, context = pcall(function()
        local memory = AshitaCore:GetMemoryManager()
        local party, entity = memory:GetParty(), memory:GetEntity()
        local index = party:GetMemberTargetIndex(0)
        return {id=party:GetMemberServerId(0), zone=party:GetMemberZone(0),
            idle=entity:GetStatus(index) == 0 and entity:GetHPPercent(index) > 0,
            x=entity:GetLocalPositionX(index), y=entity:GetLocalPositionY(index), z=entity:GetLocalPositionZ(index)}
    end)
    if ok and context.id and context.id > 0 and context.zone and context.zone > 0 then return context end
end
function M.craft_inventory(container)
    container = container or 0
    if container~=0 and container~=5 and container~=6 and container~=7 then return nil end
    if not M.ready() then return nil end
    local ok, snapshot = pcall(function()
        local inv, resources = AshitaCore:GetMemoryManager():GetInventory(), AshitaCore:GetResourceManager()
        local maximum = inv:GetContainerCountMax(container)
        assert(maximum and maximum > 0 and maximum <= 80)
        local result = {slots={}, free=0}
        for slot = 1, maximum do
            local item = inv:GetContainerItem(container, slot)
            assert(item, 'Inventory slot unavailable')
            if item.Id == 0 then result.free = result.free + 1
            else
                local resource = resources:GetItemById(item.Id)
                assert(resource, 'Item resource unavailable')
                local names = {}
                for _, field in ipairs({'Name', 'LogNameSingular'}) do
                    local name = resource[field] and resource[field][1]
                    if name and name ~= '.' then names[#names + 1] = name end
                end
                result.slots[#result.slots + 1] = {slot=slot, id=item.Id, count=item.Count,
                    flags=item.Flags, price=item.Price, names=names, stack=resource.StackSize or 1}
            end
        end
        return result
    end)
    if ok then return snapshot end
end
function M.gather_inventory(selected)
    local result = {inventory=M.craft_inventory(), bags={}}
    if not result.inventory then return nil end
    for _, id in ipairs({5,6,7}) do
        if selected[tostring(id)] then result.bags[id] = M.craft_inventory(id) end
    end
    return result
end
function M.send_move(packet)
    return AshitaCore:GetPacketManager():AddOutgoingPacket(0x029, packet)
end
function M.batch_complete(attempts)
    AshitaCore:GetChatManager():QueueCommand(1,
        ('/echo [CookBook] Crafting batch complete: %d attempt(s).'):format(attempts))
end
function M.send_synthesis(packet)
    return AshitaCore:GetPacketManager():AddOutgoingPacket(0x096, packet)
end
return M
