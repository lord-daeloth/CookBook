# LSB ingredient-order audit — CookBook 0.9.0

Audited all 4,232 catalog entries against 4,446 active LSB recipe rows.
Commented-out/disabled SQL recipes and desynthesis are not treated as active synthesis references.

- [LSB recipe snapshot](https://github.com/LandSandBoat/server/blob/73e015192696e3208d0e3af46215db8fc79fb49c/sql/synth_recipes.sql)
- [LSB item names](https://github.com/LandSandBoat/server/blob/73e015192696e3208d0e3af46215db8fc79fb49c/sql/item_basic.sql)
- [Windower item names and IDs](https://github.com/Windower/Resources/blob/5f22f380618a15b9895d3151f8be62539a2a20ed/resources_data/items.lua)

## Result

LSB enforces ascending nonzero ingredient IDs in its recipe table. The runtime now sorts resolved item IDs with their inventory slots before computing the checksum. This replaces dependence on per-recipe wiki/Windower order overrides, including for alternate and custom recipes.

482 resolved catalog entries had a different outgoing order in 0.8.4; 471 of those have an exact active LSB ingredient/output match. The other changed entries follow the same packet-order rule but are not claimed as server-verified recipes.

| Catalog | Exact ingredients/output | No exact LSB recipe | Unresolved/ambiguous names | Invalid ingredient count |
| --- | ---: | ---: | ---: | ---: |
| Standard | 3727 | 282 | 124 | 1 |
| CatsEyeXI custom | 11 | 6 | 81 | 0 |

1,113 explicit name aliases are generated from unambiguous item-resource identities used by exactly matched recipes. These include long resource names as well as wiki/client abbreviations; this is not a count of distinct broken recipes. Canonicalization is shared by inventory counts, gathering and crafting.

An exact match here means craft participation, crystal, NQ output ID and the entire ingredient-ID multiset, including quantities. It does not certify CatsEye server availability, skill caps, key items, HQ results or output quantities. LSB cap/yield values are retained in the JSON for comparison; no wiki recipe quantities or caps were overwritten.

## Entries still lacking an exact active LSB match

These remain browsable. Their packets use the general order rule, but missing or ambiguous runtime items still block crafting. Custom CatsEye materials cannot generally be validated against upstream LSB. Nagan remains blocked for listing nine non-crystal ingredient units.

| Source | Craft | Level | Item | Status / unresolved names |
| --- | --- | ---: | --- | --- |
| Standard | Woodworking | -1 | Apathy Gauntlets | unresolved names: Output: Apathy Gauntlets |
| Standard | Woodworking | -1 | Arrogance Shoes | no exact LSB recipe |
| Standard | Woodworking | -1 | Envy Cloak | no exact LSB recipe |
| Standard | Woodworking | 10 | Willow Fishing Rod | unresolved names: Broken Willow Rod |
| Standard | Woodworking | 11 | Bamboo Fishing Rod | unresolved names: Broken Bamboo Rod |
| Standard | Woodworking | 11 | Mandarin | no exact LSB recipe |
| Standard | Woodworking | 20 | Awning | no exact LSB recipe |
| Standard | Woodworking | 20 | Square Jalousie | no exact LSB recipe |
| Standard | Woodworking | 20 | Triangular Jalousie | no exact LSB recipe |
| Standard | Woodworking | 20 | Yew Fishing Rod | unresolved names: Broken Yew Rod |
| Standard | Woodworking | 30 | Transom | no exact LSB recipe |
| Standard | Woodworking | 35 | Exorcismal Oak Lumber | no exact LSB recipe |
| Standard | Woodworking | 35 | Valance | no exact LSB recipe |
| Standard | Woodworking | 43 | Bulky Coffer | no exact LSB recipe |
| Standard | Woodworking | 45 | Puce Chest | no exact LSB recipe |
| Standard | Woodworking | 51 | Fastwater Fishing Rod | unresolved names: Broken Fastwater Rod |
| Standard | Woodworking | 52 | Furusumi | no exact LSB recipe |
| Standard | Woodworking | 53 | Azure Chest | no exact LSB recipe |
| Standard | Woodworking | 53 | Pastoral Staff | no exact LSB recipe |
| Standard | Woodworking | 54 | Amiga Cactus | no exact LSB recipe |
| Standard | Woodworking | 54 | Amigo Cactus | no exact LSB recipe |
| Standard | Woodworking | 60 | Personal Table | no exact LSB recipe |
| Standard | Woodworking | 61 | Gueridon | no exact LSB recipe |
| Standard | Woodworking | 62 | Aureous Chest | no exact LSB recipe |
| Standard | Woodworking | 63 | Tarutaru Fishing Rod | unresolved names: Broken Tarutaru Rod |
| Standard | Woodworking | 64 | Floral Nightstand | no exact LSB recipe |
| Standard | Woodworking | 65 | Gilded Chest | no exact LSB recipe |
| Standard | Woodworking | 66 | Mensa Lunata | no exact LSB recipe |
| Standard | Woodworking | 68 | Bodkin Arrow | unresolved names: Black Chocobo Fletchings |
| Standard | Woodworking | 69 | Demon Arrow | unresolved names: Black Chocobo Fletchings |
| Standard | Woodworking | 70 | Lu Shang's Fishing Rod | unresolved names: Broken Lu Shang's Rod |
| Standard | Woodworking | 70 | Luxurious Chest | no exact LSB recipe |
| Standard | Woodworking | 71 | Bongo Drum | no exact LSB recipe |
| Standard | Woodworking | 72 | Hume Fishing Rod | unresolved names: Broken Hume Rod |
| Standard | Woodworking | 73 | Gilded Shelf | no exact LSB recipe |
| Standard | Woodworking | 74 | Jeunoan Armoire | no exact LSB recipe |
| Standard | Woodworking | 74 | Jeunoan Dresser | no exact LSB recipe |
| Standard | Woodworking | 80 | Semainier | no exact LSB recipe |
| Standard | Woodworking | 83 | Mithran Fishing Rod | unresolved names: Broken Mithran Rod |
| Standard | Woodworking | 90 | Bonfire | no exact LSB recipe |
| Standard | Woodworking | 92 | Barchha | no exact LSB recipe |
| Standard | Woodworking | 95 | Coffee Table | no exact LSB recipe |
| Standard | Woodworking | 96 | Chanar Xyston | no exact LSB recipe |
| Standard | Woodworking | 96 | Malayo Crossbow | no exact LSB recipe |
| Standard | Woodworking | 96 | Marbled Drawers | no exact LSB recipe |
| Standard | Woodworking | 102 | Arasy Bow | no exact LSB recipe |
| Standard | Woodworking | 102 | Arasy Lance | no exact LSB recipe |
| Standard | Woodworking | 103 | Rosschinder | no exact LSB recipe |
| Standard | Woodworking | 105 | Nurigomeyumi | no exact LSB recipe |
| Standard | Woodworking | 110 | Iqonde Crossbow | no exact LSB recipe |
| Standard | Woodworking | 110 | Planus Table | no exact LSB recipe |
| Standard | Woodworking | 110 | Terebrokath | no exact LSB recipe |
| Standard | Woodworking | 111 | Argute Staff | no exact LSB recipe |
| Standard | Woodworking | 111 | Scout's Crossbow | no exact LSB recipe |
| Standard | Woodworking | 111 | Sorcerer's Staff | no exact LSB recipe |
| Standard | Woodworking | 111 | Summoner's Staff | no exact LSB recipe |
| Standard | Woodworking | 113 | Atinian Staff | no exact LSB recipe |
| Standard | Woodworking | 113 | Balsam Staff | no exact LSB recipe |
| Standard | Woodworking | 113 | Echidna's Bow | no exact LSB recipe |
| Standard | Woodworking | 115 | Ames | no exact LSB recipe |
| Standard | Woodworking | 115 | Kendatsuba Hakama | no exact LSB recipe |
| Standard | Woodworking | 115 | Kendatsuba Jinpachi | no exact LSB recipe |
| Standard | Woodworking | 115 | Kendatsuba Samue | no exact LSB recipe |
| Standard | Woodworking | 115 | Kendatsuba Sune-Ate | no exact LSB recipe |
| Standard | Woodworking | 115 | Kendatsuba Tekko | no exact LSB recipe |
| Standard | Woodworking | 115 | Oshosi Gloves | no exact LSB recipe |
| Standard | Woodworking | 115 | Oshosi Leggings | no exact LSB recipe |
| Standard | Woodworking | 115 | Oshosi Mask | no exact LSB recipe |
| Standard | Woodworking | 115 | Oshosi Trousers | no exact LSB recipe |
| Standard | Woodworking | 115 | Oshosi Vest | no exact LSB recipe |
| Standard | Woodworking | 115 | Raetic Arrow x | unresolved names: Output: Raetic Arrow x |
| Standard | Woodworking | 115 | Raetic Bow | no exact LSB recipe |
| Standard | Woodworking | 115 | Raetic Halberd | no exact LSB recipe |
| Standard | Woodworking | 115 | Raetic Staff | no exact LSB recipe |
| Standard | Woodworking | 115 | Was | no exact LSB recipe |
| Standard | Smithing | -1 | Apathy Cuirass | no exact LSB recipe |
| Standard | Smithing | -1 | Cowardice Crown | no exact LSB recipe |
| Standard | Smithing | -1 | Rage Gauntlets | unresolved names: Output: Rage Gauntlets |
| Standard | Smithing | 21 | Pellet Belt | no exact LSB recipe |
| Standard | Smithing | 36 | Lightweight Steel Sheet | unresolved names: Output: Lightweight Steel Sheet |
| Standard | Smithing | 36 | Lightweight Steel Sheet | unresolved names: Output: Lightweight Steel Sheet |
| Standard | Smithing | 39 | Midare | unresolved names: Tokkyu Tama-Hagane |
| Standard | Smithing | 57 | Alumine Solerets | unresolved names: Output: Alumine Solerets |
| Standard | Smithing | 62 | Sakurafubuki | no exact LSB recipe |
| Standard | Smithing | 65 | Fane Baselard | unresolved names: Dark Adaman |
| Standard | Smithing | 73 | Armor Plate III | unresolved names: Dark Adaman Sheet, Output: Armor Plate III |
| Standard | Smithing | 78 | Armor Plate IV | unresolved names: Dark Adaman Sheet, Output: Armor Plate IV |
| Standard | Smithing | 89 | Dark Adaman Sheet | unresolved names: Output: Dark Adaman Sheet |
| Standard | Smithing | 89 | Dark Adaman Sheet | unresolved names: Output: Dark Adaman Sheet |
| Standard | Smithing | 96 | Enju | no exact LSB recipe |
| Standard | Smithing | 96 | Tomonari | no exact LSB recipe |
| Standard | Smithing | 97 | Bandeiras Gun | no exact LSB recipe |
| Standard | Smithing | 97 | Gefechtdiechlings | no exact LSB recipe |
| Standard | Smithing | 97 | Nagan | invalid ingredient count |
| Standard | Smithing | 98 | Aak'ab Scythe | no exact LSB recipe |
| Standard | Smithing | 98 | Gefechtschaller | no exact LSB recipe |
| Standard | Smithing | 98 | Manoples | no exact LSB recipe |
| Standard | Smithing | 100 | Ebon Breastplate | unresolved names: Dark Adaman Sheet |
| Standard | Smithing | 100 | Thurisaz Blade | no exact LSB recipe |
| Standard | Smithing | 101 | Cursed Sabatons | unresolved names: Dark Adaman Sheet |
| Standard | Smithing | 101 | Gefechtschuhs | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Axe | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Claymore | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Gun | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Knife | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Rod | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Sainti | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Sword | no exact LSB recipe |
| Standard | Smithing | 102 | Arasy Tabar | no exact LSB recipe |
| Standard | Smithing | 102 | Ashijiro No Tachi | no exact LSB recipe |
| Standard | Smithing | 102 | Gefechthentzes | no exact LSB recipe |
| Standard | Smithing | 102 | Yoshikiri | no exact LSB recipe |
| Standard | Smithing | 103 | Cursed Gauntlets | unresolved names: Dark Adaman Sheet |
| Standard | Smithing | 103 | Gefechtbrust | no exact LSB recipe |
| Standard | Smithing | 104 | Cursed Breastplate | unresolved names: Dark Adaman Sheet |
| Standard | Smithing | 104 | Voay Staff | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Axe | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Bow | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Claws | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Claymore | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Cleaver | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Crossbow | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Harp | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Knife | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Lance | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Rod | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Scythe | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Shield | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Staff | no exact LSB recipe |
| Standard | Smithing | 105 | Blurred Sword | no exact LSB recipe |
| Standard | Smithing | 105 | Kujaku | no exact LSB recipe |
| Standard | Smithing | 105 | Kunitsuna | no exact LSB recipe |
| Standard | Smithing | 105 | Voay Sword | no exact LSB recipe |
| Standard | Smithing | 107 | Happo Shuriken | no exact LSB recipe |
| Standard | Smithing | 110 | Sukezane | no exact LSB recipe |
| Standard | Smithing | 111 | Assassin's Knife | no exact LSB recipe |
| Standard | Smithing | 111 | Bard's Knife | no exact LSB recipe |
| Standard | Smithing | 111 | Commodore's Knife | no exact LSB recipe |
| Standard | Smithing | 111 | Etoile Knife | no exact LSB recipe |
| Standard | Smithing | 111 | Scout's Bolt | no exact LSB recipe |
| Standard | Smithing | 111 | Warrior's Chopper | no exact LSB recipe |
| Standard | Smithing | 113 | Pamun | no exact LSB recipe |
| Standard | Smithing | 113 | Razorfury | no exact LSB recipe |
| Standard | Smithing | 115 | Barbarity | no exact LSB recipe |
| Standard | Smithing | 115 | Dyrnwyn | no exact LSB recipe |
| Standard | Smithing | 115 | Ea Cuffs | no exact LSB recipe |
| Standard | Smithing | 115 | Ea Hat | no exact LSB recipe |
| Standard | Smithing | 115 | Ea Houppelande | no exact LSB recipe |
| Standard | Smithing | 115 | Ea Pigaches | no exact LSB recipe |
| Standard | Smithing | 115 | Ea Slops | no exact LSB recipe |
| Standard | Smithing | 115 | Jolt Counter | no exact LSB recipe |
| Standard | Smithing | 115 | Malfeasance | no exact LSB recipe |
| Standard | Smithing | 115 | Moonbeam Nodowa | no exact LSB recipe |
| Standard | Smithing | 115 | Raetic Axe | no exact LSB recipe |
| Standard | Smithing | 115 | Raetic Chopper | no exact LSB recipe |
| Standard | Smithing | 115 | Raetic Kris | no exact LSB recipe |
| Standard | Smithing | 115 | Raetic Rod | no exact LSB recipe |
| Standard | Goldsmithing | -1 | Cowardice Cuffs | no exact LSB recipe |
| Standard | Goldsmithing | -1 | Envy Breeches | no exact LSB recipe |
| Standard | Goldsmithing | -1 | Rage Armor | no exact LSB recipe |
| Standard | Goldsmithing | 19 | Brass Chain | no exact LSB recipe |
| Standard | Goldsmithing | 20 | Shower Stand | no exact LSB recipe |
| Standard | Goldsmithing | 24 | Bastokan Leggings | no exact LSB recipe |
| Standard | Goldsmithing | 36 | Griot Belt | unresolved names: Quadav Silver |
| Standard | Goldsmithing | 46 | Silver Mail | no exact LSB recipe |
| Standard | Goldsmithing | 50 | Peridot Earring | no exact LSB recipe |
| Standard | Goldsmithing | 51 | Auto-Repair Kit | no exact LSB recipe |
| Standard | Goldsmithing | 52 | Scope II | unresolved names: Output: Scope II |
| Standard | Goldsmithing | 53 | Resister | unresolved names: Output: Resister |
| Standard | Goldsmithing | 55 | Barrier Module | unresolved names: Output: Barrier Module |
| Standard | Goldsmithing | 55 | Speedloader | unresolved names: Output: Speedloader |
| Standard | Goldsmithing | 57 | Reaver Grip | no exact LSB recipe |
| Standard | Goldsmithing | 57 | Scope III | unresolved names: Output: Scope III |
| Standard | Goldsmithing | 57 | Shock Absorber II | unresolved names: Dark Adaman Sheet, Output: Shock Absorber II |
| Standard | Goldsmithing | 58 | Resister II | unresolved names: Output: Resister II |
| Standard | Goldsmithing | 60 | Speedloader II | unresolved names: Output: Speedloader II |
| Standard | Goldsmithing | 62 | Scope IV | unresolved names: Output: Scope IV |
| Standard | Goldsmithing | 62 | Shock Absorber III | unresolved names: Dark Adaman Sheet, Output: Shock Absorber III |
| Standard | Goldsmithing | 63 | Oberon's Knuckles | unresolved names: Oberon's Gold Ingot |
| Standard | Goldsmithing | 63 | Oberon's Sainti | unresolved names: Oberon's Gold Ingot |
| Standard | Goldsmithing | 66 | Auto-Repair Kit III | unresolved names: Output: Auto-Repair Kit III |
| Standard | Goldsmithing | 68 | Oberon's Rapier | unresolved names: Oberon's Gold Ingot |
| Standard | Goldsmithing | 69 | Mana Jammer II | no exact LSB recipe |
| Standard | Goldsmithing | 69 | Oberon's Gold Ingot | unresolved names: Output: Oberon's Gold Ingot |
| Standard | Goldsmithing | 70 | Oberon's Gold Sheet | unresolved names: Oberon's Gold Ingot, Output: Oberon's Gold Sheet |
| Standard | Goldsmithing | 71 | Auto-Repair Kit IV | unresolved names: Output: Auto-Repair Kit IV |
| Standard | Goldsmithing | 71 | Mana Tank III | unresolved names: Output: Mana Tank III |
| Standard | Goldsmithing | 73 | Accelerator III | unresolved names: Output: Accelerator III |
| Standard | Goldsmithing | 74 | Mana Jammer III | unresolved names: Output: Mana Jammer III |
| Standard | Goldsmithing | 76 | Mana Tank IV | unresolved names: Output: Mana Tank IV |
| Standard | Goldsmithing | 78 | Accelerator IV | unresolved names: Output: Accelerator IV |
| Standard | Goldsmithing | 79 | Mana Jammer IV | unresolved names: Output: Mana Jammer IV |
| Standard | Goldsmithing | 91 | Orichalcum Chain | no exact LSB recipe |
| Standard | Goldsmithing | 92 | Ponderous Lance | unresolved names: Spirit Orichalcum |
| Standard | Goldsmithing | 95 | Tojaku | unresolved names: Spirit Orichalcum |
| Standard | Goldsmithing | 96 | Akua Sainti | no exact LSB recipe |
| Standard | Goldsmithing | 97 | Blizzard Scythe | unresolved names: Frigid Orichalcum |
| Standard | Goldsmithing | 103 | Ugol Salade | no exact LSB recipe |
| Standard | Goldsmithing | 105 | Arasy Scythe | no exact LSB recipe |
| Standard | Goldsmithing | 111 | Duelist's Sword | no exact LSB recipe |
| Standard | Goldsmithing | 111 | Melee Fists | no exact LSB recipe |
| Standard | Goldsmithing | 111 | Mirage Sword | no exact LSB recipe |
| Standard | Goldsmithing | 111 | Pantin Fists | no exact LSB recipe |
| Standard | Goldsmithing | 111 | Valor Sword | no exact LSB recipe |
| Standard | Goldsmithing | 112 | Arrogance Masque | no exact LSB recipe |
| Standard | Goldsmithing | 113 | Sharur | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Balder Earring | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Enriching Sword | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Moonbeam Necklace | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Raetic Baghnakhs | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Raetic Blade | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Ravenous Breastplate | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Turms Cap | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Turms Harness | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Turms Leggings | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Turms Mittens | no exact LSB recipe |
| Standard | Goldsmithing | 115 | Turms Subligar | no exact LSB recipe |
| Standard | Clothcraft | -1 | Arrogance Jacket | no exact LSB recipe |
| Standard | Clothcraft | -1 | Coward. Wai. | no exact LSB recipe |
| Standard | Clothcraft | -1 | Envy Gloves | no exact LSB recipe |
| Standard | Clothcraft | -1 | Rage Leggings | no exact LSB recipe |
| Standard | Clothcraft | 40 | Pet Poultice | no exact LSB recipe |
| Standard | Clothcraft | 53 | Peiste Dart | no exact LSB recipe |
| Standard | Clothcraft | 63 | Hunter's Cotton | unresolved names: Carapace Powder |
| Standard | Clothcraft | 65 | Silk Hat | no exact LSB recipe |
| Standard | Clothcraft | 72 | Black Chocobo Fletchings | unresolved names: Output: Black Chocobo Fletchings |
| Standard | Clothcraft | 72 | Black Chocobo Fletchings | unresolved names: Output: Black Chocobo Fletchings |
| Standard | Clothcraft | 75 | Blue Mahogany Bed | no exact LSB recipe |
| Standard | Clothcraft | 75 | Green Mahogany Bed | no exact LSB recipe |
| Standard | Clothcraft | 75 | Red Mahogany Bed | no exact LSB recipe |
| Standard | Clothcraft | 75 | Yellow Mahogany Bed | no exact LSB recipe |
| Standard | Clothcraft | 77 | Junhanshi Habaki | no exact LSB recipe |
| Standard | Clothcraft | 96 | Yasha Hakama | no exact LSB recipe |
| Standard | Clothcraft | 99 | Revealer's Mitts | no exact LSB recipe |
| Standard | Clothcraft | 100 | Argent Coat | no exact LSB recipe |
| Standard | Clothcraft | 100 | Revealer's Pants | no exact LSB recipe |
| Standard | Clothcraft | 101 | Revealer's Tunic | no exact LSB recipe |
| Standard | Clothcraft | 107 | Seshaw Cape | no exact LSB recipe |
| Standard | Clothcraft | 111 | Bagua Wand | no exact LSB recipe |
| Standard | Clothcraft | 111 | Cleric's Wand | no exact LSB recipe |
| Standard | Clothcraft | 111 | Ogapepo Cape | no exact LSB recipe |
| Standard | Clothcraft | 115 | Baayami Cuffs | no exact LSB recipe |
| Standard | Clothcraft | 115 | Baayami Hat | no exact LSB recipe |
| Standard | Clothcraft | 115 | Baayami Robe | no exact LSB recipe |
| Standard | Clothcraft | 115 | Baayami Sabots | no exact LSB recipe |
| Standard | Clothcraft | 115 | Baayami Slops | no exact LSB recipe |
| Standard | Clothcraft | 115 | Moonbeam Cape | no exact LSB recipe |
| Standard | Clothcraft | 115 | Moonbow Belt | no exact LSB recipe |
| Standard | Clothcraft | 115 | Skrymir Cord | no exact LSB recipe |
| Standard | Leathercraft | -1 | Apathy Masque | no exact LSB recipe |
| Standard | Leathercraft | -1 | Cowardice Coat | unresolved names: Output: Cowardice Coat |
| Standard | Leathercraft | -1 | Envy Leggings | no exact LSB recipe |
| Standard | Leathercraft | -1 | Rage Mask | no exact LSB recipe |
| Standard | Leathercraft | 100 | Revealer's Pumps | no exact LSB recipe |
| Standard | Leathercraft | 102 | Urja Helm | no exact LSB recipe |
| Standard | Leathercraft | 104 | Pak Corselet | no exact LSB recipe |
| Standard | Leathercraft | 111 | Koga Shinobi-Gatana | no exact LSB recipe |
| Standard | Leathercraft | 111 | Saotome-no-tachi | no exact LSB recipe |
| Standard | Leathercraft | 115 | Arke Corazza | no exact LSB recipe |
| Standard | Leathercraft | 115 | Arke Cosciales | no exact LSB recipe |
| Standard | Leathercraft | 115 | Arke Gambieras | no exact LSB recipe |
| Standard | Leathercraft | 115 | Arke Manopolas | no exact LSB recipe |
| Standard | Leathercraft | 115 | Arke Zuchetto | no exact LSB recipe |
| Standard | Leathercraft | 115 | Gerdr Belt | no exact LSB recipe |
| Standard | Leathercraft | 115 | Heyoka Cap | no exact LSB recipe |
| Standard | Leathercraft | 115 | Heyoka Harness | no exact LSB recipe |
| Standard | Leathercraft | 115 | Heyoka Leggings | no exact LSB recipe |
| Standard | Leathercraft | 115 | Heyoka Mittens | no exact LSB recipe |
| Standard | Leathercraft | 115 | Heyoka Subligar | no exact LSB recipe |
| Standard | Bonecraft | -1 | Ap. Cuisses | unresolved names: Output: Ap. Cuisses |
| Standard | Bonecraft | -1 | Arro. Wrist. | no exact LSB recipe |
| Standard | Bonecraft | -1 | Cowardice Shoes | no exact LSB recipe |
| Standard | Bonecraft | -1 | Rage Guards | no exact LSB recipe |
| Standard | Bonecraft | 21 | Carapace Powder | unresolved names: Output: Carapace Powder |
| Standard | Bonecraft | 90 | Vexer Ring | no exact LSB recipe |
| Standard | Bonecraft | 93 | Shadow Throne | no exact LSB recipe |
| Standard | Bonecraft | 97 | Igqira Lappa | unresolved names: Output: Igqira Lappa |
| Standard | Bonecraft | 97 | Sombra Tiara | no exact LSB recipe |
| Standard | Bonecraft | 98 | Sombra Mittens | no exact LSB recipe |
| Standard | Bonecraft | 99 | Sombra Tights | no exact LSB recipe |
| Standard | Bonecraft | 100 | Handgonne | no exact LSB recipe |
| Standard | Bonecraft | 100 | Sombra Leggings | no exact LSB recipe |
| Standard | Bonecraft | 102 | Sombra Harness | no exact LSB recipe |
| Standard | Bonecraft | 104 | Revealer's Crown | no exact LSB recipe |
| Standard | Bonecraft | 106 | Yacuruna Ring | no exact LSB recipe |
| Standard | Bonecraft | 111 | Abyss Scythe | no exact LSB recipe |
| Standard | Bonecraft | 111 | Monster Axe | no exact LSB recipe |
| Standard | Bonecraft | 112 | Bhakazi Sainti | no exact LSB recipe |
| Standard | Bonecraft | 113 | Budliqa | no exact LSB recipe |
| Standard | Bonecraft | 113 | Donderbuss | no exact LSB recipe |
| Standard | Bonecraft | 113 | Lacryma Sickle | no exact LSB recipe |
| Standard | Bonecraft | 115 | Aurgelmir Orb | no exact LSB recipe |
| Standard | Bonecraft | 115 | Raetic Bangles | no exact LSB recipe |
| Standard | Bonecraft | 115 | Raetic Scythe | no exact LSB recipe |
| Standard | Bonecraft | 116 | Moonbeam Ring | no exact LSB recipe |
| Standard | Bonecraft | 116 | Mousai Crackows | no exact LSB recipe |
| Standard | Bonecraft | 116 | Mousai Gages | no exact LSB recipe |
| Standard | Bonecraft | 116 | Mousai Manteel | no exact LSB recipe |
| Standard | Bonecraft | 116 | Mousai Seraweels | no exact LSB recipe |
| Standard | Bonecraft | 116 | Mousai Turban | no exact LSB recipe |
| Standard | Alchemy | -1 | Apathy Shoes | no exact LSB recipe |
| Standard | Alchemy | -1 | Arrogance Trousers | no exact LSB recipe |
| Standard | Alchemy | -1 | Envy Circlet | no exact LSB recipe |
| Standard | Alchemy | 3 | Antidote | unresolved names: San d'Orian Grape |
| Standard | Alchemy | 3 | Antidote | unresolved names: San d'Orian Grape |
| Standard | Alchemy | 21 | Glass Fiber | no exact LSB recipe |
| Standard | Alchemy | 25 | Bathtub | no exact LSB recipe |
| Standard | Alchemy | 29 | Glass Fiber | no exact LSB recipe |
| Standard | Alchemy | 29 | Sairui-Ran | no exact LSB recipe |
| Standard | Alchemy | 44 | Flame Claymore | no exact LSB recipe |
| Standard | Alchemy | 49 | Carbon Fishing Rod | unresolved names: Broken Carbon Rod |
| Standard | Alchemy | 49 | Mana Converter | no exact LSB recipe |
| Standard | Alchemy | 52 | Vulcan Blade | no exact LSB recipe |
| Standard | Alchemy | 53 | Grenade | no exact LSB recipe |
| Standard | Alchemy | 53 | Grenade | no exact LSB recipe |
| Standard | Alchemy | 54 | Arcanic Cell | unresolved names: Output: Arcanic Cell |
| Standard | Alchemy | 54 | Grenade | no exact LSB recipe |
| Standard | Alchemy | 59 | Arcanic Cell II | unresolved names: Output: Arcanic Cell II |
| Standard | Alchemy | 59 | Bastokan Visor | no exact LSB recipe |
| Standard | Alchemy | 59 | Leucous Voulge | no exact LSB recipe |
| Standard | Alchemy | 61 | Stabilizer III | unresolved names: Output: Stabilizer III |
| Standard | Alchemy | 63 | Loudspeaker III | unresolved names: Output: Loudspeaker III |
| Standard | Alchemy | 66 | Battery | no exact LSB recipe |
| Standard | Alchemy | 67 | Bastokan Scale Mail | no exact LSB recipe |
| Standard | Alchemy | 67 | Stabilizer IV | unresolved names: Output: Stabilizer IV |
| Standard | Alchemy | 68 | Loudspeaker IV | unresolved names: Output: Loudspeaker IV |
| Standard | Alchemy | 71 | Stabilizer V | unresolved names: Output: Stabilizer V |
| Standard | Alchemy | 73 | Dynamo II | unresolved names: Output: Dynamo II |
| Standard | Alchemy | 73 | Dynamo III | unresolved names: Output: Dynamo III |
| Standard | Alchemy | 73 | Loudspeaker V | unresolved names: Output: Loudspeaker V |
| Standard | Alchemy | 75 | Lightning Anima | unresolved names: Startling Memory |
| Standard | Alchemy | 78 | Air Rider | no exact LSB recipe |
| Standard | Alchemy | 81 | Gallipot | unresolved names: Karugo-Narugo Clay |
| Standard | Alchemy | 84 | Cermet Kilij | no exact LSB recipe |
| Standard | Alchemy | 86 | Alchemist's Water | unresolved names: Output: Alchemist's Water |
| Standard | Alchemy | 87 | Garden Bangles | unresolved names: Four-Leaf Korringan Bud |
| Standard | Alchemy | 94 | Elixir Tank | no exact LSB recipe |
| Standard | Alchemy | 102 | Pungent Powder | no exact LSB recipe |
| Standard | Alchemy | 102 | Pungent Powder II | no exact LSB recipe |
| Standard | Alchemy | 102 | Pungent Powder III | unresolved names: unknown |
| Standard | Alchemy | 104 | Abrasion Bolt Heads | no exact LSB recipe |
| Standard | Alchemy | 104 | Righteous Bolt Heads | no exact LSB recipe |
| Standard | Alchemy | 111 | Futhark Claymore | no exact LSB recipe |
| Standard | Alchemy | 111 | Wyrm Lance | no exact LSB recipe |
| Standard | Alchemy | 115 | Pinga Crown | no exact LSB recipe |
| Standard | Alchemy | 115 | Pinga Mittens | no exact LSB recipe |
| Standard | Alchemy | 115 | Pinga Pants | no exact LSB recipe |
| Standard | Alchemy | 115 | Pinga Pumps | no exact LSB recipe |
| Standard | Alchemy | 115 | Pinga Tunic | no exact LSB recipe |
| Standard | Alchemy | 115 | Ratri Breastplate | no exact LSB recipe |
| Standard | Alchemy | 115 | Ratri Cuisses | no exact LSB recipe |
| Standard | Alchemy | 115 | Ratri Gadlings | no exact LSB recipe |
| Standard | Alchemy | 115 | Ratri Sallet | no exact LSB recipe |
| Standard | Alchemy | 115 | Ratri Sollerets | no exact LSB recipe |
| Standard | Cooking | -1 | Gyudon | no exact LSB recipe |
| Standard | Cooking | 7 | Cheese Sandwich | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 15 | Slice of Bluetail | unresolved names: Bluetail |
| Standard | Cooking | 15 | Stuffed Pitaru | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 17 | Slice of Carp | unresolved names: Moat Carp |
| Standard | Cooking | 19 | Roast Carp | unresolved names: Moat Carp |
| Standard | Cooking | 29 | Pet Food Gamma | unresolved names: Output: Pet Food Gamma |
| Standard | Cooking | 30 | Poultry Pitaru | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 33 | Lucky Carrot Broth | unresolved names: Output: Lucky Carrot Broth |
| Standard | Cooking | 37 | Dancing Herbal Broth | unresolved names: Output: Dancing Herbal Broth |
| Standard | Cooking | 38 | Miso Soup | no exact LSB recipe |
| Standard | Cooking | 40 | Marinara Pizza | unresolved names: Output: Marinara Pizza |
| Standard | Cooking | 41 | Bubbling Carrion Broth | unresolved names: Output: Bubbling Carrion Broth |
| Standard | Cooking | 45 | Fish Broth | unresolved names: Bluetail |
| Standard | Cooking | 45 | Goblin Bug Broth | unresolved names: Output: Goblin Bug Broth |
| Standard | Cooking | 49 | Fish Mithkabob | unresolved names: Bluetail |
| Standard | Cooking | 49 | Pet Food Epsilon | unresolved names: Output: Pet Food Epsilon |
| Standard | Cooking | 49 | Pet Food Epsilon | unresolved names: Output: Pet Food Epsilon |
| Standard | Cooking | 50 | Grape Juice | unresolved names: San d'Orian Grape |
| Standard | Cooking | 50 | Margherita Pizza | unresolved names: Output: Margherita Pizza |
| Standard | Cooking | 50 | Seafood Pitaru | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 52 | Grasshopper Broth | unresolved names: Output: Grasshopper Broth |
| Standard | Cooking | 54 | Carp Sushi | unresolved names: Moat Carp |
| Standard | Cooking | 57 | Curdled Plasma Broth | unresolved names: Output: Curdled Plasma Broth |
| Standard | Cooking | 58 | Cunning Brain Broth | unresolved names: Output: Cunning Brain Broth |
| Standard | Cooking | 59 | Ham and Ch. Crepe | unresolved names: Output: Ham and Ch. Crepe |
| Standard | Cooking | 59 | Pepperoni Pizza | unresolved names: Output: Pepperoni Pizza |
| Standard | Cooking | 60 | Adoulin Soup | unresolved names: Output: Adoulin Soup |
| Standard | Cooking | 60 | Green Quiche | no exact LSB recipe |
| Standard | Cooking | 62 | C. Grasshopper Broth | unresolved names: Output: C. Grasshopper Broth |
| Standard | Cooking | 63 | Razor Brain Broth | unresolved names: Output: Razor Brain Broth |
| Standard | Cooking | 65 | Konigskuchen | unresolved names: San d'Orian Grape |
| Standard | Cooking | 65 | Savage Mole Broth | unresolved names: Output: Savage Mole Broth |
| Standard | Cooking | 67 | Antica Broth | no exact LSB recipe |
| Standard | Cooking | 67 | Raisin Bread | unresolved names: San d'Orian Grape |
| Standard | Cooking | 68 | Anchovy Pizza | unresolved names: Output: Anchovy Pizza |
| Standard | Cooking | 68 | Burning Carrion Broth | unresolved names: Output: Burning Carrion Broth |
| Standard | Cooking | 70 | Egg Sandwich | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 70 | Mellow Bird Broth | unresolved names: Output: Mellow Bird Broth |
| Standard | Cooking | 78 | Cloudy Wheat Broth | unresolved names: Output: Cloudy Wheat Broth |
| Standard | Cooking | 79 | Senroh Skewer | unresolved names: Bluetail |
| Standard | Cooking | 79 | Senroh Skewer | unresolved names: Bluetail |
| Standard | Cooking | 80 | Witch Nougat | unresolved names: Roasted Almond |
| Standard | Cooking | 88 | Crimson Jelly | unresolved names: San d'Orian Grape |
| Standard | Cooking | 90 | Salt Ramen x | unresolved names: Output: Salt Ramen x |
| Standard | Cooking | 94 | Felicifruit Gelatin | unresolved names: San d'Orian Grape |
| Standard | Cooking | 98 | Seafood Gratin | no exact LSB recipe |
| Standard | Cooking | 101 | Omelette Sandwich | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 102 | Fisherman's Feast | unresolved names: Grauberg Lettuce |
| Standard | Cooking | 102 | Pickled Rarab Tail | no exact LSB recipe |
| Standard | Cooking | 104 | Salt Ramen Soup | unresolved names: Bluetail |
| Standard | Cooking | 105 | Turpid Broth x | unresolved names: Output: Turpid Broth x |
| Standard | Cooking | 115 | R. Pickled R. Tail | no exact LSB recipe |
| CatsEyeXI custom | Goldsmithing | 55 | Blank Key | unresolved names: Any Coffer Key, Output: Blank Key |
| CatsEyeXI custom | Alchemy | 60 | Aether Key | unresolved names: Blank Key, Aether Dust, Output: Aether Key |
| CatsEyeXI custom | Alchemy | 90 | Prismatic Key | unresolved names: Blank Key, Prismatic Cluster, Output: Prismatic Key |
| CatsEyeXI custom | Clothcraft | 105 | Fable Cloth | unresolved names: Fable Thread, Output: Fable Cloth |
| CatsEyeXI custom | Bonecraft | 94 | Dragon Powder | unresolved names: Output: Dragon Powder |
| CatsEyeXI custom | Bonecraft | 103 | Dragon Powder | unresolved names: Wyrm Scale, Output: Dragon Powder |
| CatsEyeXI custom | Bonecraft | 104 | Dragon Powder | unresolved names: Wyrm Tooth, Output: Dragon Powder |
| CatsEyeXI custom | Alchemy | 92 | Dragon Essence | unresolved names: Refined Elementium, Dragon Powder, Output: Dragon Essence |
| CatsEyeXI custom | Goldsmithing | 94 | Elementium Ingot | unresolved names: Output: Elementium Ingot |
| CatsEyeXI custom | Goldsmithing | 95 | Refined Elementium | unresolved names: Elementium Ingot, Output: Refined Elementium |
| CatsEyeXI custom | Woodworking | 94 | Animated Lumber | unresolved names: Refined Elementium, Output: Animated Lumber |
| CatsEyeXI custom | Smithing | 94 | Embersteel Rivet | unresolved names: Embersteel Ingot, Output: Embersteel Rivet |
| CatsEyeXI custom | Smithing | 94 | Elementium Stud | unresolved names: Refined Elementium, Output: Elementium Stud |
| CatsEyeXI custom | Clothcraft | 94 | Elementium Thread | unresolved names: Fable Thread, Refined Elementium, Output: Elementium Thread |
| CatsEyeXI custom | Alchemy | 102 | Ochre Dye | unresolved names: Dragon Powder, Fine Ochre, Output: Ochre Dye |
| CatsEyeXI custom | Alchemy | 94 | Goblin Powder | unresolved names: Goblin Stone, Output: Goblin Powder |
| CatsEyeXI custom | Cooking | 85 | Dragon Fruit Pie | unresolved names: Output: Dragon Fruit Pie |
| CatsEyeXI custom | Cooking | 85 | Rolanberry Cheesecake | unresolved names: Output: Rolanberry Cheesecake |
| CatsEyeXI custom | Clothcraft | 105 | Visionary Obi | unresolved names: Elementium Thread, Output: Visionary Obi |
| CatsEyeXI custom | Goldsmithing | 105 | Companion Belt | unresolved names: Embersteel Rivet, Output: Companion Belt |
| CatsEyeXI custom | Bonecraft | 87 | Anima Earring | unresolved names: Output: Anima Earring |
| CatsEyeXI custom | Bonecraft | 87 | Anima Earring | unresolved names: Output: Anima Earring |
| CatsEyeXI custom | Alchemy | 85 | Elementium Torque | unresolved names: Refined Elementium, Output: Elementium Torque |
| CatsEyeXI custom | Smithing | 70 | Corsair Bulletx33 | unresolved names: Output: Corsair Bulletx33 |
| CatsEyeXI custom | Woodworking | 94 | Fjoturangon | unresolved names: Output: Fjoturangon |
| CatsEyeXI custom | Clothcraft | 106 | Areion Boots | unresolved names: Elementium Thread |
| CatsEyeXI custom | Clothcraft | 106 | Areion Boots | unresolved names: Elementium Thread |
| CatsEyeXI custom | Clothcraft | 108 | Harbinger's Gaiters | unresolved names: Embersteel Rivet, Elementium Thread, Ochre Dye, Output: Harbinger's Gaiters |
| CatsEyeXI custom | Clothcraft | 108 | Harbinger's Gaiters | unresolved names: Embersteel Rivet, Elementium Thread, Ochre Dye, Output: Harbinger's Gaiters |
| CatsEyeXI custom | Goldsmithing | 108 | Flame Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Thunder Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Soil Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Breeze Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Snow Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Aqua Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Light Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 108 | Darkness Earring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Leathercraft | 114 | Voluspa Mantle | unresolved names: Output: Voluspa Mantle |
| CatsEyeXI custom | Leathercraft | 105 | Norn's Grip | unresolved names: Output: Norn's Grip |
| CatsEyeXI custom | Bonecraft | 110 | Ydalir Ring | unresolved names: Output: Ydalir Ring |
| CatsEyeXI custom | Leathercraft | 105 | Titan's Grip | unresolved names: Output: Titan's Grip |
| CatsEyeXI custom | Woodworking | 105 | Valar Bow | unresolved names: Goblin Powder, Output: Valar Bow |
| CatsEyeXI custom | Bonecraft | 109 | Hjaldr Ring | unresolved names: Output: Hjaldr Ring |
| CatsEyeXI custom | Leathercraft | 111 | Longbeard's Grip | unresolved names: Output: Longbeard's Grip |
| CatsEyeXI custom | Woodworking | 110 | Conjurer's Crook | unresolved names: Output: Conjurer's Crook |
| CatsEyeXI custom | Leathercraft | 93 | Reflexive Grip | unresolved names: Omni Grip, Output: Reflexive Grip |
| CatsEyeXI custom | Goldsmithing | 113 | Starfall | unresolved names: Goblin Powder, Output: Starfall |
| CatsEyeXI custom | Leathercraft | 93 | Stormlord Shawl | unresolved names: Elementium Thread, Amphisbaena Hide, Goblin Powder, Output: Stormlord Shawl |
| CatsEyeXI custom | Bonecraft | 93 | Chunin Ring | unresolved names: Battosai Fang, Goblin Powder, Output: Chunin Ring |
| CatsEyeXI custom | Bonecraft | 93 | Askalaphos | unresolved names: Tortuga Shell, Goblin Powder, Output: Askalaphos |
| CatsEyeXI custom | Bonecraft | 95 | Dux Visor | unresolved names: Runic Scales, Elementium Stud |
| CatsEyeXI custom | Bonecraft | 100 | Dux Scale Mail | unresolved names: Runic Scales, Elementium Stud |
| CatsEyeXI custom | Bonecraft | 96 | Dux Finger Gauntlets | unresolved names: Runic Scales, Titanium Ingotx2, Elementium Stud |
| CatsEyeXI custom | Bonecraft | 97 | Dux Cuisses | unresolved names: Runic Scales, Elementium Stud |
| CatsEyeXI custom | Bonecraft | 94 | Dux Greaves | unresolved names: Runic Scales, Elementium Stud |
| CatsEyeXI custom | Clothcraft | 95 | Tempest Bonnet | unresolved names: Geoweave, Fable Cloth, Elementium Thread, Output: Tempest Bonnet |
| CatsEyeXI custom | Clothcraft | 95 | Tempest Jacket | unresolved names: Geoweave, Fable Cloth, Elementium Thread, Output: Tempest Jacket |
| CatsEyeXI custom | Clothcraft | 96 | Tempest Wrists | unresolved names: Geoweave, Fable Cloth, Elementium Thread, Output: Tempest Wrists |
| CatsEyeXI custom | Clothcraft | 97 | Tempest Kecks | unresolved names: Geoweave, Fable Cloth, Elementium Thread, Output: Tempest Kecks |
| CatsEyeXI custom | Clothcraft | 94 | Tempest Gamashes | unresolved names: Geoweave, Fable Cloth, Elementium Thread, Output: Tempest Gamashes |
| CatsEyeXI custom | Smithing | 105 | Blurred Crossbow | unresolved names: Spectral Ore |
| CatsEyeXI custom | Smithing | 105 | Blurred Claws | unresolved names: Spectral Ore |
| CatsEyeXI custom | Smithing | 105 | Blurred Rod | unresolved names: Spectral Ore |
| CatsEyeXI custom | Woodworking | 106 | Exalted Spear | no exact LSB recipe |
| CatsEyeXI custom | Alchemy | 94 | Bismuth Bullet | no exact LSB recipe |
| CatsEyeXI custom | Smithing | 106 | Beryllium Kris | unresolved names: Northern Pearl |
| CatsEyeXI custom | Goldsmithing | 114 | Carbuncle Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Fenrir Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Garuda Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Ifrit Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Leviathan Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Ramuh Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Shiva Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 114 | Titan Ring | unresolved names: Goblin Powder |
| CatsEyeXI custom | Goldsmithing | 106 | Hepatizon Rapier | no exact LSB recipe |
| CatsEyeXI custom | Goldsmithing | 106 | Hepatizon Baghnakhs | no exact LSB recipe |
| CatsEyeXI custom | Leathercraft | 106 | Verse Strap | unresolved names: Behemoth Pelt |
| CatsEyeXI custom | Leathercraft | 106 | Gatta Strap | unresolved names: Behemoth Pelt |
| CatsEyeXI custom | Bonecraft | 106 | Yacuruna Ring | no exact LSB recipe |
| CatsEyeXI custom | Bonecraft | 106 | Maliya Sickle | no exact LSB recipe |
| CatsEyeXI custom | Cooking | 105 | Marzipan Cake | unresolved names: Marzipan, Output: Marzipan Cake |
| CatsEyeXI custom | Clothcraft | 95 | Sage's Hat | unresolved names: Northern Pearl, Crimsonweave, Output: Sage's Hat |
| CatsEyeXI custom | Clothcraft | 95 | Sage's Coat | unresolved names: Crimsonweave, Output: Sage's Coat |
| CatsEyeXI custom | Clothcraft | 96 | Sage's Cuffs | unresolved names: Crimsonweave, Output: Sage's Cuffs |
| CatsEyeXI custom | Clothcraft | 97 | Sage's Pants | unresolved names: Crimsonweave, Output: Sage's Pants |
| CatsEyeXI custom | Clothcraft | 94 | Sage's Sabots | unresolved names: Crimsonweave, Output: Sage's Sabots |
| CatsEyeXI custom | Cooking | 97 | Fun Dip | unresolved names: Output: Fun Dip |

## Reproduction

Save the three pinned upstream files under `sources/lsb-synth_recipes.sql`, `sources/lsb-item_basic.sql`, and `sources/windower-items.lua`. Save the two repository commit IDs in `sources/order-audit-revisions.json`. Run `python tools/audit_lsb_orders.py`. All input hashes, per-recipe outcomes and alias item IDs are in `data/lsb_order_audit.json`. Downloads stay ignored; the audit never executes SQL.

The old `data/craft_order.lua` is retained only as the frozen 0.8.4 comparison baseline, not loaded or shipped by the addon. Do not regenerate it when reproducing this comparison.
