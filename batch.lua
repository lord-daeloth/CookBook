-- One explicit click authorizes at most six sends, including failed syntheses.
local gather = require('gather')
local craft = require('craft')
local M = {}
local function valid(n) return type(n)=='number' and n>=1 and n<=6 and n%1==0 end
local function total(snapshot,id)
    if not snapshot then return nil end
    local n=0
    for _,s in ipairs(snapshot.slots) do if s.id==id then n=n+s.count end end
    return n
end
function M.new(env,crafting,gathering)
    local self={active=nil,message=''}
    function self:preview(recipe,requested,snapshot)
        local missing = env.requirement and env.requirement(recipe)
        if missing then return nil,missing end
        if not valid(requested) then return nil,'Choose between 1 and 6 attempts.' end
        if self.active then return nil,'A crafting batch is already running.' end
        if gathering:busy() then return nil,'Waiting for gathering to settle...' end
        local reason=crafting:reason();if reason then return nil,reason end
        local error
        for n=requested,1,-1 do
            local plan,why=gather.plan(recipe,snapshot,n)
            if plan then return plan end
            error=why
        end
        return nil,error
    end
    function self:cancel(message)
        if not self.active then return end
        if self.active.phase=='gathering' then gathering:cancel() end
        local sent=self.active.sent
        self.active=nil
        self.message=message or ('Batch stopped after %d request(s). An in-flight action may still finish.'):format(sent)
    end
    function self:start(recipe,requested,selected)
        if self.active then return false end
        crafting:update()
        local bags={};for k,v in pairs(selected) do bags[k]=v end
        local plan,error=self:preview(recipe,requested,env.stored(bags))
        if not plan then self.message=error;return false end
        local context=env.context()
        if not context or not context.idle then self.message='Player is not ready.';return false end
        self.active={recipe=recipe,target=plan.sets,sent=0,phase='ready',anchor=context,
            deadline=env.now()+30}
        self.message=('Batch: up to %d attempt(s), including failures.'):format(plan.sets)
        if plan.move then
            self.active.phase='gathering'
            local started=gathering:start(recipe,bags,plan.sets)
            if not started and gathering.outcome~='complete' then self:cancel('Auto-gather could not start: '..gathering.message);return false end
        end
        self:update()
        return self.active~=nil
    end
    function self:update()
        local a=self.active;if not a then return end
        local missing = env.requirement and env.requirement(a.recipe)
        if missing then self:cancel('Batch stopped: '..missing);return end
        local c=env.context();local anchor=a.anchor
        if not c or c.id~=anchor.id or c.zone~=anchor.zone
            or c.x~=anchor.x or c.y~=anchor.y or c.z~=anchor.z then
            self:cancel('Batch stopped: player moved, zoned, or changed character.');return
        end
        if a.phase=='gathering' then
            if gathering.active then return end
            if gathering.outcome~='complete' then self:cancel('Batch stopped: auto-gather did not complete.');return end
            if gathering:busy() then return end
            a.phase='ready';a.deadline=env.now()+30
        end
        if a.phase=='waiting' then
            if crafting.results==a.results then
                if not crafting.pending then self:cancel('Batch stopped: synthesis result was not confirmed.');end
                return
            end
            if a.sent>=a.target then
                self.active=nil;self.message=('Batch finished: %d attempt(s). Check the game log for results.'):format(a.sent)
                if env.complete then env.complete(a.sent) end
                return
            end
            -- A result alone is not enough: wait for the consumed crystal to be
            -- reflected in Inventory before any subsequent request.
            if crafting:reason() then
                if env.now()>=a.deadline then self:cancel('Batch stopped: player did not become ready.');end
                return
            end
            local count=total(env.inventory(),a.crystal)
            if not count or count>=a.crystals_before then
                if env.now()>=a.deadline then self:cancel('Batch stopped: crystal consumption was not confirmed.');end
                return
            end
            a.phase='ready'
        end
        if crafting:reason() then
            if env.now()>=a.deadline then self:cancel('Batch stopped: player is not ready.');end
            return
        end
        if a.sent>=a.target or a.sent>=6 then self:cancel('Batch limit reached.');return end
        local inventory=env.inventory()
        local packet,error=craft.plan(a.recipe,inventory)
        if not packet then self:cancel('Batch stopped: '..error);return end
        a.crystal=packet[7]+packet[8]*256
        a.crystals_before=total(inventory,a.crystal)
        a.results=crafting.results
        -- Count the attempt before dispatch; an uncertain send must never retry.
        a.sent=a.sent+1
        if not crafting:attempt(a.recipe) then self:cancel('Batch stopped: '..crafting.message);return end
        a.phase='waiting';a.deadline=env.now()+60
        self.message=('Crafting attempt %d of %d: %s'):format(a.sent,a.target,a.recipe.outputs[1].name)
    end
    return self
end
return M
