-- Book artwork and UI-only state. No player/inventory access or packet sends.
local imgui = require('imgui')
local M = {page=nil, offsets={}, textures={}, keep={}, scroll_requests={}}
M.tabs = {
    {'All crafts','all',203,78,356}, {'Alchemy','alchemy',320,77,358},
    {'Bonecraft','bonecraft',435,80,356}, {'Clothcraft','clothcraft',550,81,357},
    {'Cooking','cooking',665,79,358}, {'Goldsmithing','goldsmithing',935,89,356},
    {'Leathercraft','leathercraft',1050,83,356}, {'Smithing','smithing',1165,79,356},
    {'Woodworking','woodworking',1280,78,358}, {'Settings','settings',1415,79,358},
}

-- Load before Begin, once per addon lifetime; keep COM owners alive for every
-- numeric texture handle used by the draw list. Managed D3D8 textures survive reset.
function M.prepare()
    if not M.font_attempted then
        M.font_attempted=true
        if type(imgui.AddFontFromFileTTF)=='function' then
            local path=(addon.path or '')..'fonts/Tangerine-Bold.ttf'
            local file=io.open(path,'rb')
            if file then
                file:close()
                local ok,font=pcall(imgui.AddFontFromFileTTF,path,24)
                if ok and font then M.title_font=font end
            end
        end
    end
    if M.loaded then return true end
    if M.failed then return false end
    local ok, err = pcall(function()
        local ffi = require('ffi')
        local d3d = require('d3d8')
        local device = d3d.get_device()
        if not device then return end
        local names = {'bottom', 'top', 'close', 'arrow-up', 'arrow-down'}
        for _,tab in ipairs(M.tabs) do names[#names+1] = tab[2] end
        for _,name in ipairs(names) do
            if not M.textures[name] then
                local ptr = ffi.new('IDirect3DTexture8*[1]')
                local hr = ffi.C.D3DXCreateTextureFromFileA(device, addon.path..'images/'..name..'.png', ptr)
                assert(hr == 0 and ptr[0] ~= nil, 'Cannot load images/'..name..'.png')
                local owner = ffi.cast('IDirect3DTexture8*', ptr[0])
                M.keep[name] = owner
                M.textures[name] = tonumber(ffi.cast('uint32_t', owner))
            end
        end
        M.loaded = true
    end)
    if not ok then
        M.release()
        M.failed = true
        M.error = tostring(err)
        print('[CookBook] Book artwork unavailable; using the plain window. '..M.error)
    end
    return M.loaded == true
end
function M.release()
    -- Explicit lifetime: never release while a frame can still reference a handle.
    for _,owner in pairs(M.keep) do owner:Release() end
    M.keep={};M.textures={};M.loaded=false
end

function M.approach(current, target, dt)
    return current + (target-current) * (1-math.exp(-14*math.min(math.max(dt,0),0.1)))
end
local function pair(a,b)
    if type(a)=='table' then return a.x or a[1], a.y or a[2] end
    return a,b
end
local function color(name, value)
    local id = _G['ImGuiCol_'..name]
    if id then imgui.PushStyleColor(id,value);M.colors=M.colors+1 end
end
local function image_button(id, texture, x, y, size, tooltip)
    local s=M.scale
    imgui.SetCursorPos({x*s,y*s})
    local clicked=imgui.InvisibleButton(id,{size*s,size*s})
    local hovered=imgui.IsItemHovered()
    local wx,wy=pair(imgui.GetWindowPos())
    -- Square assets retain their proportions; no ImGui button background.
    imgui.GetWindowDrawList():AddImage(M.textures[texture],
        {wx+x*s,wy+y*s},{wx+(x+size)*s,wy+(y+size)*s})
    if hovered then
        imgui.BeginTooltip();imgui.TextUnformatted(tooltip);imgui.EndTooltip()
    end
    return clicked
end
function M.begin(config)
    M.scale = math.max(0.45,math.min(1,tonumber(config.book_scale) or 0.7))
    local s = M.scale
    M.colors=0
    color('WindowBg',{0,0,0,0});color('ChildBg',{0,0,0,0})
    color('Text',{0.20,0.10,0.045,1});color('TextDisabled',{0.40,0.25,0.12,1})
    color('FrameBg',{0.30,0.16,0.06,0.18});color('FrameBgHovered',{0.50,0.29,0.09,0.28})
    color('FrameBgActive',{0.50,0.29,0.09,0.38});color('CheckMark',{0.40,0.12,0.04,1})
    color('Header',{0.43,0.22,0.07,0.20});color('HeaderHovered',{0.55,0.28,0.08,0.35})
    color('HeaderActive',{0.46,0.15,0.04,0.45});color('Button',{0.43,0.22,0.07,0.23})
    color('ButtonHovered',{0.55,0.28,0.08,0.40});color('ButtonActive',{0.46,0.15,0.04,0.50})
    color('PopupBg',{0.91,0.77,0.54,1});color('Border',{0.35,0.18,0.07,0.35})
    color('SliderGrab',{0.49,0.22,0.06,1});color('SliderGrabActive',{0.65,0.30,0.08,1})
    color('ScrollbarBg',{0.35,0.18,0.07,0.08});color('ScrollbarGrab',{0.35,0.18,0.07,0.40})
    imgui.SetNextWindowSize({1672*s,1080*s},ImGuiCond_Always)
    local flags = (ImGuiWindowFlags_NoTitleBar or 0)+(ImGuiWindowFlags_NoResize or 0)
        +(ImGuiWindowFlags_NoScrollbar or 0)+(ImGuiWindowFlags_NoScrollWithMouse or 0)
        +(ImGuiWindowFlags_NoBackground or 0)
    local visible = imgui.Begin('CookBook folio###CookBookBook',{true},flags)
    if not visible then return false end
    local x,y = pair(imgui.GetWindowPos())
    local dl = imgui.GetWindowDrawList()
    local function image(name,px,py,w,h)
        dl:AddImage(M.textures[name],{x+px*s,y+py*s},{x+(px+w)*s,y+(py+h)*s})
    end
    image('bottom',0,0,1672,1080)
    local now = imgui.GetTime()
    local dt = M.last_time and now-M.last_time or 1/60
    M.last_time = now
    local changed, hovered
    for _,tab in ipairs(M.tabs) do
        local name,key,px,w,h = unpack(tab)
        local offset = M.offsets[key] or 0
        -- Only the exposed tail is clickable. The top artwork covers the strip.
        imgui.SetCursorPos({px*s,(913+offset)*s})
        local clicked = imgui.InvisibleButton('bookmark##'..key,{w*s,(680+h-913)*s})
        local over = imgui.IsItemHovered()
        if clicked then
            M.page = name=='Settings' and 'Settings' or nil
            if name~='Settings' then config.craft=name end
            changed=true
        end
        local active = M.page=='Settings' and name=='Settings'
            or M.page~='Settings' and config.craft==name
        offset = M.approach(offset,active and 24 or (over and 8 or 0),dt)
        M.offsets[key]=offset
        image(key,px,680+offset,w,h)
        if over then hovered=name end
    end
    image('top',0,0,1672,1080)
    if hovered then imgui.BeginTooltip();imgui.TextUnformatted(hovered);imgui.EndTooltip() end
    imgui.SetWindowFontScale(s)
    if image_button('Close##book','close',1515,60,44,'Close book') then config.visible=false;changed=true end
    imgui.SetWindowFontScale(1)
    return true,changed
end
function M.heading(config,skill)
    local s=M.scale
    local text=math.max(75,math.min(160,tonumber(config.text_size) or 100))/100
    imgui.SetCursorPos({400*s,90*s})
    local fancy=M.title_font and pcall(imgui.PushFont,M.title_font)
    -- Cap the title at the largest text setting so it stays above the skill line.
    imgui.SetWindowFontScale(math.min((fancy and 1.7 or 2.15)*text, fancy and 2.2 or 3.2)*s)
    imgui.TextUnformatted(M.page or config.craft)
    if fancy then imgui.PopFont() end
    if M.page~='Settings' and config.craft~='All crafts' then
        imgui.SetCursorPos({402*s,150*s})
        imgui.SetWindowFontScale(1.05*s*text)
        imgui.TextUnformatted('Skill '..(skill~=nil and tostring(skill) or 'unavailable'))
    end
    imgui.SetWindowFontScale(1)
end
function M.page_begin(side, text_size)
    local s = M.scale
    local left=side=='left'
    imgui.SetCursorPos({(left and 250 or 890)*s,185*s})
    local shown=imgui.BeginChild('book_'..side,{(left and 510 or 610)*s,600*s},false,
        ImGuiWindowFlags_NoScrollbar or 0)
    M.current_page={side=side,shown=shown}
    if shown and M.scroll_requests[side] then
        imgui.SetScrollY(M.scroll_requests[side])
        M.scroll_requests[side]=nil
    end
    imgui.SetWindowFontScale(text_size/100)
    -- Text/TextDisabled also honor this scope; zero is the page's right edge.
    imgui.PushTextWrapPos(0)
    return shown
end
function M.page_end()
    local page=M.current_page
    local y,maximum=0,0
    if page.shown then
        -- Let the final lines rise into the clear upper portion of the paper.
        imgui.Dummy({0,520*M.scale})
        y=tonumber(imgui.GetScrollY()) or 0
        maximum=tonumber(imgui.GetScrollMaxY()) or 0
    end
    imgui.PopTextWrapPos();imgui.EndChild()
    if page.shown then
        local s=M.scale
        local x=page.side=='left' and 480 or 1160
        if y>1 then
            if image_button('^##scroll_up_'..page.side,'arrow-up',x,797,32,'Scroll up') then
                M.scroll_requests[page.side]=math.max(0,y-240*s)
            end
        end
        if y<maximum-1 then
            if image_button('v##scroll_down_'..page.side,'arrow-down',x+42,797,32,'Scroll down') then
                M.scroll_requests[page.side]=math.min(maximum,y+240*s)
            end
        end
    end
end
function M.finish()
    imgui.End()
    if M.colors>0 then imgui.PopStyleColor(M.colors) end
end
return M
