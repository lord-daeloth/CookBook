-- Track estimated totals and their possible range in integer tenths.
local M={}
local crafts={'Woodworking','Smithing','Goldsmithing','Clothcraft','Leathercraft','Bonecraft','Alchemy','Cooking'}
-- Incoming 0x029: actor, target, skill ID, gain in tenths, message ID.
-- LSB emits SkillGain (38) separately from the 0x06F synthesis result.
local function uint(data,offset,count)
    local n=0
    for i=count-1,0,-1 do n=n*256+data:byte(offset+i+1) end
    return n
end
function M.gains(data,player_id)
    local result={}
    if type(data)~='string' or #data<28 or not player_id or player_id<=0 then return result end
    if uint(data,4,4)~=player_id or uint(data,8,4)~=player_id then return result end
    local message=uint(data,24,2)%32768
    if message~=38 and message~=310 then return result end
    local craft=crafts[uint(data,12,4)-48]
    local gain=uint(data,16,4)
    if craft and gain>0 and gain<=1100 then result[craft]=message==310 and -gain or gain end
    return result
end
function M.new()
    local self={states={}}
    function self:reset() self.states={} end
    function self:sync(craft,level,saved,now)
        if type(level)~='number' or level<0 or level>110 then return end
        local base=math.floor(level)*10
        local s=self.states[craft]
        if not s then
            local old=tonumber(saved[craft])
            s={low=base,high=base+9,value=base+(old and math.floor(old)%10 or 0)}
            self.states[craft]=s
        elseif not s.wait or now>=s.wait then
            local low,high=math.max(s.low,base),math.min(s.high,base+9)
            if low>high then low,high=base,base+9 end -- missed gains or a skill reset
            s.low,s.high=low,high
            s.value=math.max(low,math.min(high,s.value))
            s.wait=nil
        end
        -- If a future API supplies an actual fractional total, trust that value.
        if level~=math.floor(level) then
            s.value=math.floor(level*10+0.5);s.low=s.value;s.high=s.value
        end
        saved[craft]=s.value
    end
    function self:apply(data,saved,now,player_id)
        local changed=false
        for craft,gain in pairs(M.gains(data,player_id)) do
            local s=self.states[craft]
            if s then
                s.low=s.low+gain;s.high=s.high+gain;s.value=s.value+gain
                s.wait=now+2 -- allow the client's whole-level update to arrive
                saved[craft]=s.value;changed=true
            end
        end
        return changed
    end
    function self:label(craft,level)
        if level==nil then return '?' end
        local s=self.states[craft]
        if not s then return ('%.1f'):format(level) end
        local value=s.value
        -- Anchor the visible whole part to the authoritative level even while updates settle.
        if math.floor(value/10)~=math.floor(level) then value=math.floor(level)*10 end
        return ('%.1f'):format(value/10)
    end
    return self
end
return M
