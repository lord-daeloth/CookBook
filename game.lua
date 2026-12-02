local normalize = require('filter').normalize
local M = {}
M.crafts = {'Cooking', 'Alchemy', 'Bonecraft', 'Leathercraft', 'Clothcraft', 'Goldsmithing', 'Smithing', 'Woodworking'}
local skill_ids = {Woodworking=1, Smithing=2, Goldsmithing=3, Clothcraft=4, Leathercraft=5, Bonecraft=6, Alchemy=7, Cooking=8}
M.bags = {{0,'Inventory'}, {5,'Satchel'}, {6,'Sack'}, {7,'Case'}}
function M.ready()
    local ok, ready = pcall(function()
        return not vana.game.zoning() and vana.game.self() ~= nil
    end)
    return ok and ready
end
function M.skill(craft)
    local id=skill_ids[craft]
    if not id or not M.ready() then return nil end
    local ok,value=pcall(function() return vana.game.crafts()[id].skill end)
    if ok and type(value)=='number' and value>=0 and value<=110 then return value end
end
function M.craft_context()
    if not M.ready() then return nil end
    local ok, context=pcall(function()
        local id,zone,_,_,_,_,status,_,_,_,_,hpp=vana.game.self()
        -- self() returns the selected target, not the player's entity index.
        local party=vana.game.party()
        local me=party and party.members and party.members[1]
        assert(me and me.target_index and me.target_index>0,'Player entity unavailable')
        local e=vana.game.entity(me.target_index)
        assert(e and e.id==id and e.x and e.y and e.z)
        return {id=id,zone=zone,idle=status==0 and hpp>0,x=e.x,y=e.y,z=e.z}
    end)
    if ok and context.id and context.id>0 and context.zone and context.zone>0 then return context end
end
function M.craft_inventory(container)
    container=container or 0
    if container~=0 and container~=5 and container~=6 and container~=7 then return nil end
    if not M.ready() then return nil end
    local ok,snapshot=pcall(function()
        local bag=vana.game.container(container)
        assert(bag and type(bag.capacity)=='number' and bag.capacity>=2 and bag.capacity<=81)
        local result={slots={},free=0}
        for slot=1,bag.capacity-1 do
            local item=bag[slot]
            assert(item and type(item.id)=='number','Inventory slot unavailable')
            if item.id==0 then result.free=result.free+1
            else
                local resource=vana.gamedata.items[item.id]
                assert(resource and resource.name and resource.stack,'Item resource unavailable')
                local names={resource.name}
                if resource.log_name and resource.log_name~='' then names[#names+1]=resource.log_name end
                assert(type(item.count)=='number' and item.count>0 and item.flags~=nil and item.price~=nil)
                result.slots[#result.slots+1]={slot=slot,id=item.id,count=item.count,
                    flags=item.flags,price=item.price,names=names,stack=resource.stack}
            end
        end
        return result
    end)
    if ok then return snapshot end
end
function M.inventory(selected)
    if not M.ready() then return nil,'Inventory unavailable while logged out or zoning.' end
    local counts,unavailable={},{}
    for _,bag in ipairs(M.bags) do
        if selected[tostring(bag[1])] then
            local snapshot=M.craft_inventory(bag[1])
            if snapshot then
                for _,item in ipairs(snapshot.slots) do
                    local aliases={}
                    for _,name in ipairs(item.names) do aliases[normalize(name)]=true end
                    for name in pairs(aliases) do counts[name]=(counts[name] or 0)+item.count end
                end
            else unavailable[#unavailable+1]=bag[2] end
        end
    end
    return counts,#unavailable>0 and ('Unavailable bags excluded: '..table.concat(unavailable,', ')) or nil
end
function M.gather_inventory(selected)
    local result = {inventory=M.craft_inventory(), bags={}}
    if not result.inventory then return nil end
    for _, id in ipairs({5,6,7}) do
        if selected[tostring(id)] then result.bags[id] = M.craft_inventory(id) end
    end
    return result
end
-- Native injection takes a complete byte string, including four header placeholders.
local function bytes(packet,length)
    assert(type(packet)=='table' and #packet==length,'Invalid packet length')
    local out={}
    for i=1,length do
        local v=packet[i]
        assert(type(v)=='number' and v>=0 and v<=255 and v==math.floor(v),'Invalid packet byte')
        out[i]=string.char(v)
    end
    return table.concat(out)
end
local sent_synthesis={}
function M.is_own_synthesis(e)
    if not e.injected then return false end
    local data=e.data_modified or e.data
    local now=os.time()
    for i=#sent_synthesis,1,-1 do
        local sent=sent_synthesis[i]
        if now-sent.at>10 then table.remove(sent_synthesis,i)
        elseif type(data)=='string' and data:sub(5)==sent.payload then
            table.remove(sent_synthesis,i)
            return true
        end
    end
    return false
end
function M.send_move(packet)
    return vana.packets.inject(false,0x029,bytes(packet,12))
end
function M.batch_complete(attempts)
    vana.chat.run(('/echo [CookBook] Crafting batch complete: %d attempt(s).'):format(attempts),1)
end
function M.send_synthesis(packet)
    local data=bytes(packet,36)
    -- Record before injection in case dispatch happens synchronously. Keep only recent sends.
    local now=os.time()
    for i=#sent_synthesis,1,-1 do
        if now-sent_synthesis[i].at>10 then table.remove(sent_synthesis,i) end
    end
    sent_synthesis[#sent_synthesis+1]={payload=data:sub(5),at=now}
    return vana.packets.inject(false,0x096,data)
end
return M
