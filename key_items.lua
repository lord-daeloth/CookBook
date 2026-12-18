-- Recipe requirements matched to VanaCore's English gamedata.key_items IDs.
local ids = {
    ["Alchemist's argentum tome"] = 1982,
    ["Alchemist's aurum tome"] = 1983,
    ["Wood Purification"] = 1984,
    ["Wood Ensorcellment"] = 1985,
    ["Lumberjack"] = 1986,
    ["Boltmaker"] = 1987,
    ["Carpenter's argentum tome"] = 1989,
    ["Carpenter's aurum tome"] = 1990,
    ["Metal Purification"] = 1992,
    ["Metal Ensorcellment"] = 1993,
    ["Chainwork"] = 1994,
    ["Sheeting"] = 1995,
    ["Blacksmith's argentum tome"] = 1997,
    ["Blacksmith's aurum tome"] = 1998,
    ["Gold Purification"] = 2000,
    ["Gold Ensorcellment"] = 2001,
    ["Clockmaking"] = 2002,
    ["Goldsmith's argentum tome"] = 2004,
    ["Goldsmith's aurum tome"] = 2005,
    ["Cloth Purification"] = 2008,
    ["Cloth Ensorcellment"] = 2009,
    ["Spinning"] = 2010,
    ["Fletching"] = 2011,
    ["Weaver's argentum tome"] = 2013,
    ["Weaver's aurum tome"] = 2014,
    ["Leather Purification"] = 2016,
    ["Leather Ensorcellment"] = 2017,
    ["Tanning"] = 2018,
    ["Tanner's argentum tome"] = 2020,
    ["Tanner's aurum tome"] = 2021,
    ["Bone Purification"] = 2024,
    ["Bone Ensorcellment"] = 2025,
    ["Filing"] = 2026,
    ["Boneworker's argentum tome"] = 2028,
    ["Boneworker's aurum tome"] = 2029,
    ["Anima Synthesis"] = 2032,
    ["Alchemic Purification"] = 2033,
    ["Alchemic Ensorcellment"] = 2034,
    ["Trituration"] = 2035,
    ["Concoction"] = 2036,
    ["Iatrochemistry"] = 2037,
    ["Miasmal counteragent recipe"] = 2038,
    ["Raw Fish Handling"] = 2040,
    ["Noodle Kneading"] = 2041,
    ["Patissier"] = 2042,
    ["Stewpot Mastery"] = 2043,
    ["Culinarian's argentum tome"] = 2045,
    ["Culinarian's aurum tome"] = 2046,
}
local M = {}

function M.read()
    local ok, bits = pcall(function() return vana.game.key_items() end)
    if ok and type(bits)=='string' and #bits==512 then return bits end
end

function M.reason(recipe, bits)
    local name = (recipe.requirements or ''):match('Key Item: (.+)$')
    -- The wiki labels this pair of subcraft levels as a key item.
    if not name or name=='Leathercraft - (7), Woodworking - (4)' then return end
    local id = ids[name]
    if not id then return 'Unknown key item: '..name end
    local byte = bits and bits:byte(math.floor(id / 8) + 1)
    if not byte then return 'Waiting for key item data: '..name end
    if math.floor(byte / 2^(id % 8)) % 2 == 0 then
        return 'Missing key item: '..name
    end
end

return M
