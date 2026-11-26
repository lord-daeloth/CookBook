-- Synthesis packet checksum adapted from Mojo's Craft; see THIRD_PARTY_NOTICES.txt.
local M = {}
local crystals = {['Fire Crystal']=4096, ['Ice Crystal']=4097, ['Wind Crystal']=4098,
    ['Earth Crystal']=4099, ['Lightning Crystal']=4100, ['Water Crystal']=4101,
    ['Light Crystal']=4102, ['Dark Crystal']=4103}
local key = require('item_names').key
local function integer(n, low, high)
    return type(n) == 'number' and n == math.floor(n) and n >= low and n <= high
end
function M.checksum(crystal, first, count)
    local c = ((crystal % 6506) % 4238) % 4096
    return (((c + 1) * 6 + 77) * first + (c + 1) * 42 + 31
        + (8 * c + 26 + (first - 1) * (c + 35)) * (count - 1)) % 127
end

-- snapshot is a copy of Inventory (bag 0), never the browsing bag totals.
function M.plan(recipe, snapshot)
    if not snapshot then return nil, 'Inventory is unavailable.' end
    if not snapshot.free or snapshot.free < 1 then return nil, 'Keep one Inventory slot free for the result.' end
    local names, available = {}, {}
    for _, slot in ipairs(snapshot.slots) do
        if integer(slot.id, 1, 65534) and integer(slot.slot, 1, 80)
            and integer(slot.count, 1, 999) and slot.flags == 0 and slot.price == 0 then
            available[slot.slot] = slot.count
            for _, name in ipairs(slot.names) do
                local k = key(name)
                names[k] = names[k] or {}
                names[k][slot.id] = true
            end
        end
    end
    local function take(id)
        for _, slot in ipairs(snapshot.slots) do
            if slot.id == id and (available[slot.slot] or 0) > 0 then
                available[slot.slot] = available[slot.slot] - 1
                return slot.slot
            end
        end
    end
    local crystal, crystal_slot, ids, slots = nil, nil, {}, {}
    for _, ingredient in ipairs(recipe.ingredients or {}) do
        if not integer(ingredient.count, 1, 8) then return nil, 'Invalid ingredient quantity.' end
        local crystal_id = crystals[ingredient.name]
        if crystal_id then
            if crystal or ingredient.count ~= 1 then return nil, 'Recipe must have exactly one crystal.' end
            crystal = crystal_id
            crystal_slot = take(crystal)
            if not crystal_slot then return nil, 'Move an available ' .. ingredient.name .. ' into Inventory.' end
        else
            local matches = names[key(ingredient.name)] or {}
            local id = next(matches)
            if not id then return nil, 'Missing in Inventory: ' .. ingredient.name .. ' (or unrecognized item name).' end
            if next(matches, id) then return nil, 'Ambiguous item name: ' .. ingredient.name end
            for _ = 1, ingredient.count do
                local slot = take(id)
                if not slot then return nil, 'Not enough available in Inventory: ' .. ingredient.name end
                ids[#ids + 1], slots[#slots + 1] = id, slot
            end
        end
    end
    if not crystal or #ids < 1 or #ids > 8 then return nil, 'Recipe needs one crystal and 1-8 ingredient units.' end
    -- LSB's synth_recipes schema requires ascending item IDs. Resolve names
    -- first, then move each ID together with its inventory index. This also
    -- covers alternate/custom recipes absent from the old Windower reference.
    local order = {}
    for i = 1, #ids do order[i] = i end
    table.sort(order, function(a,b)
        if ids[a] ~= ids[b] then return ids[a] < ids[b] end
        return a < b -- Preserve allocation order for duplicate ingredient units.
    end)
    local sorted_ids, sorted_slots = {}, {}
    for i, index in ipairs(order) do
        sorted_ids[i], sorted_slots[i] = ids[index], slots[index]
    end
    ids, slots = sorted_ids, sorted_slots
    local packet = {}
    for i = 1, 36 do packet[i] = 0 end
    local function u16(offset, n) packet[offset + 1], packet[offset + 2] = n % 256, math.floor(n / 256) end
    packet[5] = M.checksum(crystal, ids[1], #ids)
    u16(6, crystal)
    packet[9], packet[10] = crystal_slot, #ids
    for i, id in ipairs(ids) do u16(10 + (i - 1) * 2, id); packet[26 + i] = slots[i] end
    return packet
end

local function same_position(a, b)
    return a and b and a.id == b.id and a.zone == b.zone
        and a.x == b.x and a.y == b.y and a.z == b.z
end
function M.new(env)
    local self = {message='', pending=nil, results=0, cooldown=env.now() + 2, stationary_since=env.now()}
    function self:reset()
        if self.pending then self.message = 'Synthesis tracking stopped: player/zone unavailable. No retry was sent.' end
        self.pending = nil
        self.context = nil
        self.cooldown = env.now() + 4
        self.stationary_since = env.now()
    end
    function self:update()
        local now, context = env.now(), env.context()
        if not context or not context.idle or not same_position(self.context, context) then self.stationary_since = now end
        self.context = context
        if self.pending and (not context or context.id ~= self.pending.id or context.zone ~= self.pending.zone) then
            self.pending = nil; self.cooldown = now + 30
            self.message = 'Character/zone changed; request tracking stopped. No retry was sent.'
        elseif self.pending and now >= self.pending.deadline then
            self.pending = nil; self.cooldown = now + 4
            self.message = 'No synthesis result received. Check the game log and Inventory before trying again.'
        end
    end
    function self:reason()
        if self.pending then return 'Waiting for the synthesis result...' end
        if env.now() < self.cooldown then return 'Waiting for synthesis/inventory to settle...' end
        if not self.context or not self.context.idle then return 'You must be alive, idle, and outside zoning to craft.' end
        if env.now() - self.stationary_since < 2 then return 'Stand still for two seconds to craft.' end
    end
    function self:preview(recipe, snapshot)
        local reason = self:reason()
        if reason then return nil, reason end
        return M.plan(recipe, snapshot)
    end
    function self:attempt(recipe)
        self:update()
        local packet, reason = self:preview(recipe, env.snapshot())
        if not packet then self.message = reason; return false end
        local context = self.context
        -- Re-read immediately before enqueueing: cached UI eligibility never authorizes a send.
        local fresh_context = env.context()
        local fresh, error = M.plan(recipe, env.snapshot())
        if not fresh_context or not fresh_context.idle or not same_position(context, fresh_context) then
            self.message = 'Player state changed; click Craft again when idle.'; return false
        end
        if not fresh then self.message = error; return false end
        for i = 1, 36 do
            if fresh[i] ~= packet[i] then self.message = 'Inventory changed; click Craft again.'; return false end
        end
        -- Lock before send; even an exception may happen after the request was queued.
        self.pending = {id=context.id, zone=context.zone, deadline=env.now() + 30}
        self.cooldown = env.now() + 4
        local ok, result = pcall(env.send, fresh)
        if not ok or result == false then
            self.message = 'Could not confirm the synthesis request was queued. Waiting before another attempt.'
            return false
        end
        self.message = 'Synthesis requested: ' .. recipe.outputs[1].name .. '. Waiting for the game result.'
        return true
    end
    function self:result(data)
        if not self.pending or type(data) ~= 'string' or #data < 36 then return end
        self:update()
        if not self.pending then return end
        self.pending = nil; self.cooldown = env.now() + 4
        self.results = self.results + 1
        -- Result codes vary across server implementations; leave success/failure wording to the game.
        self.message = 'Synthesis result received (code ' .. data:byte(5) .. '). Check the game log.'
        if data:byte(5) == 3 then
            self.message = 'Synthesis cancelled: server rejected the recipe (code 3). Check ingredients and packet order; this is not a normal synthesis break.'
        end
    end
    function self:observe_synthesis()
        -- A manual synth or another addon must also prevent a second request from this UI.
        if not self.pending then self.cooldown = env.now() + 24 end
    end
    return self
end
return M
