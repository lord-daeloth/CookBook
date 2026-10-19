local M = {}
local function key(s) return s:lower():gsub('^%s+', ''):gsub('%s+$', ''):gsub('%s+', ' ') end
local function usable(s) return s.flags == 0 and s.price == 0 and s.count > 0 end
local function total(bag, id)
    local n=0
    for _,s in ipairs(bag and bag.slots or {}) do if s.id==id then n=n+s.count end end
    return n
end
function M.plan(recipe, snapshot, sets)
    if not snapshot then return nil, 'Inventory is unavailable.' end
    local names, needs, order, stacks = {}, {}, {}, {}
    local function index(bag)
        for _,s in ipairs(bag and bag.slots or {}) do
            if usable(s) then
                stacks[s.id]=s.stack or 1
                for _,name in ipairs(s.names) do
                    local k=key(name); names[k]=names[k] or {}; names[k][s.id]=true
                end
            end
        end
    end
    index(snapshot.inventory)
    for _,bag in ipairs({5,6,7}) do index(snapshot.bags[bag]) end
    local units=0
    for _,ing in ipairs(recipe.ingredients) do
        if type(ing.count)~='number' or ing.count<1 or ing.count>8 or ing.count%1~=0 then return nil,'Invalid recipe quantity.' end
        units=units+ing.count
        local matches=names[key(ing.name)] or {}; local id=next(matches)
        if not id then return nil,'Not available in Inventory or selected Satchel/Sack/Case: '..ing.name end
        if next(matches,id) then return nil,'Ambiguous item name: '..ing.name end
        if not needs[id] then order[#order+1]=id;needs[id]=0 end
        needs[id]=needs[id]+ing.count
    end
    if units>9 then return nil,'Recipe exceeds one synthesis.' end
    if units<1 then return nil,'Recipe has no ingredients.' end
    if sets=='max' then
        local maximum=math.huge
        for _,id in ipairs(order) do
            local stock=0
            local function count(bag)
                for _,s in ipairs(bag and bag.slots or {}) do
                    if s.id==id and usable(s) then stock=stock+s.count end
                end
            end
            count(snapshot.inventory)
            for _,bag in ipairs({5,6,7}) do count(snapshot.bags[bag]) end
            maximum=math.min(maximum,math.floor(stock/needs[id]))
        end
        if maximum<1 then return nil,'Not enough ingredients for one complete set.' end
        -- Capacity grows monotonically with set count. Keep the largest complete
        -- batch that fits, reserving a result slot just like single-set gathering.
        local low,high,best=1,maximum,nil
        while low<=high do
            local mid=math.floor((low+high)/2)
            local candidate=M.plan(recipe,snapshot,mid)
            if candidate then best=candidate;low=mid+1 else high=mid-1 end
        end
        if not best then return nil,'Not enough Inventory space for one complete set plus a free result slot.' end
        best.available_sets=maximum
        best.space_limited=best.sets<maximum
        return best
    end
    sets=sets or 1
    if type(sets)~='number' or sets<1 or sets%1~=0 or sets==math.huge then return nil,'Invalid set count.' end
    local first, extra_slots, missing = nil,0,0
    for _,id in ipairs(order) do
        local have,room,target=0,0,nil
        for _,s in ipairs(snapshot.inventory.slots) do
            if s.id==id and usable(s) then
                have=have+s.count
                local space=math.max(0,(s.stack or 1)-s.count)
                room=room+space
                if space>0 and not target then target={slot=s.slot,room=space} end
            end
        end
        local deficit=math.max(0,needs[id]*sets-have)
        if deficit>0 then
            missing=missing+deficit
            local stock,source=0,nil
            for _,bag in ipairs({5,6,7}) do
                for _,s in ipairs(snapshot.bags[bag] and snapshot.bags[bag].slots or {}) do
                    if s.id==id and usable(s) then
                        stock=stock+s.count
                        if not source then source={bag=bag,slot=s.slot,count=s.count} end
                    end
                end
            end
            if stock<deficit then return nil,'Not enough ingredients in the selected portable bags.' end
            local stack=stacks[id]
            if type(stack)~='number' or stack<1 or stack%1~=0 then return nil,'Item stack size unavailable.' end
            extra_slots=extra_slots+math.ceil(math.max(0,deficit-room)/stack)
            if not first then first={id=id,bag=source.bag,slot=source.slot,
                count=math.min(deficit,source.count,target and target.room or stack),target=target and target.slot or 0x52} end
        end
    end
    if snapshot.inventory.free < extra_slots+1 then return nil,'Not enough Inventory space; gathering must leave one slot free for crafting.' end
    return {move=first,missing=missing,sets=sets}
end
function M.packet(move)
    local n=move.count
    return {0,0,0,0,n%256,math.floor(n/256)%256,0,0,move.bag,0,move.slot,move.target}
end
function M.new(env)
    local self={active=nil,message='',cooldown=0}
    function self:busy() return self.active~=nil or env.now()<self.cooldown end
    function self:stop(message,outcome)
        self.active=nil;self.message=message;self.outcome=outcome or 'stopped';self.cooldown=env.now()+4
    end
    function self:cancel()
        if self.active and self.active.pending then
            self.active.cancelled=true;self.message='Stopping after the in-flight transfer settles...'
        elseif self.active then self:stop('Gathering cancelled. Already moved items remain in Inventory.') end
    end
    function self:start(recipe,selected,mode)
        if self:busy() then return false end
        local reason=env.blocked(); if reason then self.message=reason;return false end
        local context=env.context()
        if not context or not context.idle then self.message='Player state unavailable or busy.';return false end
        local bags={};for k,v in pairs(selected) do bags[k]=v end
        local sets=mode or 1
        if sets~='max' and (type(sets)~='number' or sets<1 or sets>6 or sets%1~=0) then
            self.message='Craft gathering must be between 1 and 6 sets.';return false
        end
        self.outcome=nil
        local plan,error=M.plan(recipe,env.snapshot(bags),sets)
        if not plan then self.message=error;return false end
        if not plan.move then self.message=('Ingredients for %d complete set(s) are already in Inventory.'):format(plan.sets);self.outcome='complete';return false end
        self.active={recipe=recipe,bags=bags,id=context.id,zone=context.zone,next_tick=0,sets=plan.sets}
        self.message=('Gathering %d complete set(s)%s...'):format(plan.sets,
            plan.space_limited and (' (Inventory space limits the '..plan.available_sets..' available sets)') or '')
        self:update();return true
    end
    function self:update()
        local a=self.active;if not a or env.now()<a.next_tick then return end
        a.next_tick=env.now()+1
        local context=env.context()
        if not context or not context.idle or context.id~=a.id or context.zone~=a.zone or env.blocked() then
            self:stop('Gathering stopped: player state changed. Already sent transfers may still finish.')
            self.cooldown=env.now()+12;return
        end
        local snapshot=env.snapshot(a.bags)
        if a.pending then
            local p=a.pending
            if snapshot and snapshot.bags[p.move.bag]
                and total(snapshot.inventory,p.move.id)>=p.inventory+p.move.count
                and total(snapshot.bags[p.move.bag],p.move.id)<=p.source-p.move.count then
                a.pending=nil
                if a.cancelled then self:stop('Gathering cancelled. Already moved items remain in Inventory.');return end
                self.message=('Transfer confirmed; gathering %d complete set(s)...'):format(a.sets)
                return -- allow an additional tick for auto-sort to settle
            elseif env.now()>=p.deadline then
                self:stop('Transfer not confirmed; gathering stopped without retrying. Check your bags.')
                self.cooldown=env.now()+12
            end
            return
        end
        local plan,error=M.plan(a.recipe,snapshot,a.sets)
        if not plan then self:stop(error);return end
        if not plan.move then self:stop(('Ingredients for %d complete set(s) gathered.'):format(a.sets),'complete');return end
        local fresh=env.snapshot(a.bags)
        local verify=M.plan(a.recipe,fresh,a.sets)
        local current=env.context()
        if not verify or not verify.move or not current or not current.idle or current.id~=a.id or current.zone~=a.zone then
            self:stop('Inventory or player state changed; gathering stopped.');return
        end
        for _,field in ipairs({'id','bag','slot','count','target'}) do
            if verify.move[field]~=plan.move[field] then self:stop('Inventory changed; gathering stopped.');return end
        end
        local move=verify.move
        a.pending={move=move,inventory=total(fresh.inventory,move.id),source=total(fresh.bags[move.bag],move.id),deadline=env.now()+10}
        local ok,result=pcall(env.send,M.packet(move))
        if not ok or result==false then a.cancelled=true;self.message='Transfer send uncertain; waiting for confirmation before stopping.' end
    end
    return self
end
return M
