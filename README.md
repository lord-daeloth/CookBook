# CookBook for VanaCore

A native VanaCore offline recipe browser with 4,134 BG Wiki standard recipes across
eight crafts, plus 98 CatsEyeXI custom recipe entries (95 recipes with alternatives).
Also includes 225 desynthesis entries from FFXIclopedia,
grouped into their existing craft pages (none are listed for Cooking).

Use the **Desynthesis** dropdown to include all recipes, show only desynth, or hide
desynth. Rows name the item being dismantled and use dedicated desynth buttons.
The listed output is the typical result, not a guarantee; expanded recipes show
possible NQ/HQ results and preserve unknown or unverified source information.
Searching finds either the item dismantled or its possible outputs. The existing
one-attempt bead and 1–6 attempt batch limits also apply to desynthesis.

Desynthesis source: [FFXIclopedia contributors](https://ffxiclopedia.fandom.com/wiki/Desynthesis).
The reproducible importer is `tools/import_desynth.py`; row text and source hash
are retained in `data/desynth.json`. Conflicting source entries remain labeled.

![CookBook showing Woodworking recipes and crafting controls](docs/cookbook-screenshot.png)

| Craft | Standard recipes |
| --- | ---: |
| Cooking | 516 |
| Alchemy | 560 |
| Bonecraft | 363 |
| Leathercraft | 446 |
| Clothcraft | 519 |
| Goldsmithing | 628 |
| Smithing | 596 |
| Woodworking | 506 |

All crafts support searching, skill filters, ingredient counts, gathering and the
bounded Craft button. Both the Craft button and quick-craft bead check the listed
key item before gathering. Missing or unavailable key item data disables both
controls. Expand the recipe to see the reason. Subcraft levels are not checked.

## Version 1.2.2

- Checks 48 crafting key items across 571 recipes before gathering or crafting.

- Improved ingredient matching for Demon Arrow and other recipes, and refreshed the book artwork.

- 225 desynthesis recipes, dedicated buttons, and show/hide filtering.

- One-attempt craft beads beside recipes with all ingredients, plus green/red ingredient counts.
- Kalam as the initial font, with the original System font still available.
- Native VanaCore integration with per-character settings.
- Illustrated book, craft/title artwork, animated bookmarks, and image scroll controls.
- Six selectable fonts: System font, Tangerine Bold, Kalam, Great Vibes, Lora, and Cormorant Garamond.
- Rank-up labels and filter covering 80 guild test items across eight crafts.
- Fractional skill tracking, including manual crafting while the window is hidden.
- Up to six craft attempts per click, with automatic ingredient gathering from portable bags.

[Download v1.2.2](https://github.com/lord-daeloth/CookBook/releases/tag/v1.2.2).
This version requires native VanaCore. The [v1.0.0 release](https://github.com/lord-daeloth/CookBook/releases/tag/v1.0.0)
remains available for Ashita v4.

## Install and use

Download `CookBook-Vanacore-1.2.2.zip` from the release above. Extract its `CookBook`
folder into **`VanaCore/addons/vanacore/`** (not `addons/ashita`).
Unload the Ashita version first and relocate its folder outside addon search paths
before loading the native version; both use the CookBook name and `/cb` command.
The development folder is CookBook-Vanacore, but the installed folder must be
`CookBook` to match `CookBook.lua`.

Keep the `data`, `images`, and `fonts` folders alongside `CookBook.lua`.
If updating, unload the addon first, replace its runtime files, then load it again.
The release ZIP excludes development tools, source HTML, and documentation images.
In game:

```text
/addon load CookBook
/cb
/cb show
/cb hide
/cb refresh
/cb stop
```

The window opens on load. `/cookbook` also works. Filters and visibility persist
through VanaCore's per-character settings store. This port starts with fresh settings;
it does not import Ashita configuration. Settings live under
`VanaCore/settings/addons/CookBook/<Character>/settings.json`.

- Click a craft bookmark (or the checklist for all crafts) and search item names (NQ and HQ), or toggle ingredient search.
  Searches are case-insensitive literal substrings; crystals count as ingredients.
- Recipe source selects **All recipes**, **Standard**, or **CatsEyeXI custom**.
  Custom entries carry a **Custom** label; standard versions remain separate.
- **Suggested leveling recipes** filters to the CatsEyeXI Crafting Guide's
  Suggested Recipes section. It combines with craft, source, search, skill-level
  and ingredient filters. Notes labels and tooltips are no longer displayed.
- Minimum/maximum levels are inclusive. Blank fields mean no bound (0–150).
  Invalid ranges show an explanation rather than silently changing the values.
- Player level shows recipes from **0 through your skill plus 5** by default.
  Set Levels below to a number to limit how far below your skill to include;
  leave it blank for all lower levels. Set Levels above to 0 to cap at your skill.
  Manual level boxes
  are ignored while this toggle is enabled. Gear/support are not included.
- Have ingredients includes the crystal and required quantities for one synthesis,
  aggregated across selected bags. Inventory, Satchel, Sack and Case are selected
  initially; these are the only supported bags. Counts refresh every
  two seconds while visible and can be refreshed manually.
- Expand a recipe for NQ/HQ yields, requirements, owned ingredient counts and a
  **Craft** button. The shared Craft attempts slider selects 1–6 attempts (0.5.0).
- Recipe titles show the ingredient-limited maximum, e.g.
  `Lv. 3 | Sweet Lizard x1 | 13 max` (version 0.4.1). This counts complete
  synthesis sets, including crystals, across the selected browsing bags. It
  refreshes with inventory counts; `? max` means Inventory data is unavailable.
  It is not the output quantity or a success guarantee.
  It does not cap the count for Inventory space; it includes selected Inventory
  and portable bags.

Storage reflects client-loaded data. Version 0.6.0 removes Mog Safe, Safe 2, Storage
and Locker entirely, including old saved selections. No browsing, gathering or
crafting scan uses those bags. Items must be in Inventory before synthesis. Temporary
items, wardrobes, delivery boxes and other characters are not scanned. Item names
are matched against English short and singular resource names; unmatched wiki names
conservatively count as missing. The max count and Have ingredients filter reflect
materials only. Key items are checked separately when enabling crafting.

## Craft: 1–6 attempts with auto-gather (0.5.0)

Set **Craft attempts** to 1–6 and click **Craft** on a recipe. One click starts one
bounded batch: the target is the smaller of the selected count and the complete
sets available in Inventory plus selected Satchel/Sack/Case bags, also limited by
Inventory capacity. The UI shows that target. Setting 1 gives one attempt.

Missing ingredients and crystals are gathered for the entire target first. Crafting
starts only after the transfers are confirmed and Inventory has settled. Inventory
is always included, even if excluded from browsing. Leave room for ingredients
plus one result slot and stand idle for
two seconds. Normal success/failure/HQ rules apply and materials can be consumed.

The six-attempt ceiling is enforced in the batch controller, not just the slider.
Failures count as attempts. A running batch cannot be extended by clicking again,
changing the slider, or adding stock. There is no refill loop, persistent queue or
automatic restart. Craft can only send up to six synthesis requests per explicit click.

The addon reserves exact quantities across stacks, excludes locked/equipped and
bazaar items, and re-reads player state and inventory slots immediately before
sending. Crafting name matches are exact English short/singular resource names
(case/spacing ignored), not fuzzy matches. An unknown or ambiguous name disables
crafting for that recipe. Packet ingredients are sorted by resolved item ID,
with each inventory slot kept paired to its item. Recipe display order does not
control packet order; the checksum uses the first item after sorting.

Only one synthesis can be pending. Before each remaining attempt, CookBook waits
for a result, at least four seconds for inventory updates, confirmed crystal
consumption, and an idle player. It then revalidates the recipe against current
Inventory. A normal failed synthesis may continue if ingredients remain. Missing
results, unconfirmed consumption, shortages, full Inventory, movement or zone
changes stop the remaining batch. Failed/uncertain sends are never retried.

**Stop crafting** or `/cb stop` cancels remaining work; an in-flight synthesis or
transfer may finish. The latter command also cancels standalone gathering. The
bounded batch continues if the window is hidden. Reloading/unloading discards the
batch; it never resumes automatically. Results remain in the game's normal log.

This version does not open clusters, select HQ
crystals, or verify subcrafts. Recipes are wiki-sourced and the server
decides whether a synthesis is valid. Packet behavior is covered by offline tests;
actual synthesis still needs in-game testing. Start with a familiar inexpensive
recipe such as Roasted Corn (Fire Crystal + Millioncorn).

## Ingredient gathering

Craft automatically gathers only the ingredients needed for the selected bounded
batch from enabled Satchel, Sack and Case bags. It checks available Inventory
space and waits for transfers to be confirmed before crafting. Manual Gather
buttons have been removed. Cancel gathering or Stop crafting prevents further
work; a transfer or synthesis already sent may still finish.

## Data and provenance

### General packet ordering and item-name audit (0.9.0)

Crafting now sorts resolved ingredient IDs in ascending order, keeping inventory
slots paired, before computing the checksum. LSB enforces this ordering in its
recipe schema. This replaces the per-recipe reference-order fallback and handles
alternate recipes and custom ingredients using their live client IDs. The six-
attempt cap and gathering/revalidation safeguards are unchanged.

The [full LSB audit](data/LSB_ORDER_AUDIT.md) covers all 4,232 entries and lists every
unmatched recipe. It found 482 resolved entries whose previous packet order was
different, including 471 exact LSB matches. It also generates 1,113 explicit
resource-name aliases used consistently by inventory counting, gathering and
crafting. Many are long-form resource names, not distinct affected recipes.
Unknown/ambiguous names and CatsEye-only materials are not guessed. An LSB match
does not prove that CatsEye implements that recipe unchanged.

`data/craft_order.lua` and the old order-import tool are retained for historical
comparison only; the runtime no longer loads or ships that table. Do not run the
old order importer as part of normal recipe updates. Use the pinned source files
and reproduction instructions in the audit report to refresh the new audit and
`data/item_aliases.lua`.

### Earlier targeted fixes

Version 0.8.4 adds an exact-variant packet-order correction for level-28 Vegetable
Gruel (Tarutaru Rice/Batagreens). Its upstream LandSandBoat reference and item
sequence are recorded in `data/craft_order_extra.json`; the order importer validates
craft, level, output, crystal and ingredient quantities before applying it. The
level-26 flour/Beaugreens recipe is unaffected. Item IDs and inventory slots move
together, and the checksum is calculated after ordering. The upstream reference
is not a CatsEye server export; in-game confirmation is still needed.

Version 0.8.3 recognizes `San d'Or. Flour` as `San d'Orian Flour` across inventory
counts, gathering and crafting, along with the cabbage alias. Matching uses an
explicit shared alias table, not fuzzy name guesses; two different item IDs that
resolve to the same name still block actions as ambiguous. Resource short/long
names do not double-count a stack. Reference packet orders are also regenerated
with the flour alias, without changing recipe ingredients or quantities.

Version 0.8.2 fixes Salmon Sub's outgoing ingredient order. The reference uses
`La Theine Cbg.` while the wiki uses `La Theine Cabbage`; the order importer now
recognizes this explicit alias while still requiring identical item quantities
and crystal. Salmon Sub sends Crying Mustard, Apple Vinegar, Black Bread,
La Theine Cabbage, Smoked Salmon and Mithran Tomato, with matching inventory
indices. Code 3 now displays an invalid-recipe rejection instead of a generic
result message. This packet correction requires an in-game confirmation.

### Suggested leveling recipes (0.8.0)

The user-saved [CatsEyeXI Crafting Guide](https://www.bg-wiki.com/ffxi/CatseyeXI_Crafting_Guide)
contains 210 Suggested Recipes entries, mapped to 237 existing recipe variants
(236 standard and one custom). Its Cooking rank-test table is excluded. Every
suggestion resolves; the import fails if a suggestion cannot be matched.

Matching uses craft, NQ output and the listed cap for the seven tables without
ingredient columns. Cooking instead matches its explicit ingredient quantities
and alternatives, including both egg variants. Crafting kits and bulk-processing
variants are excluded because the guide does not specify them. No new synthesis
recipes are invented, and gathering/crafting behavior is unchanged.

The two Goldsmithing “etc.” entries are interpreted as the eight elemental
geode-to-gem recipes at cap 51 and the eight avatarite-to-gem recipes at cap 81.
Matching requires Wind Crystal plus one family material, so unrelated rock-cutting
recipes producing the same gems are excluded. The tooltip states this interpretation.

The guide's **Fried Pototo** is matched to **Fried Popoto** using its ingredients.
For **Jacaranda Lumber**, the guide says cap 104 but the recipe data says 103;
the discrepancy is retained in source notes (not displayed). Guide caps and advice such as “skill up until
level 7” do not override actual recipe levels or the existing player-level filter.
Recommendations belong to the craft the guide lists, not every subcraft of a recipe.

`data/leveling.json` retains all guide entries, notes, match IDs, source hash and
import time. `data/leveling.lua` is the compact runtime lookup. Source HTML stays
in ignored `sources/`. After reimporting recipe data (which can change recipe IDs),
rebuild the guide mapping:

```powershell
python tools/import_leveling.py --html sources/catseye-crafting-guide.html
```

The parser recognizes the distinct three/four-column table headers and Cooking's
extra empty Apple Juice cell. Nonempty extra cells, unknown shorthand, missing
craft tables and unmatched recommendations fail the import before replacing data.

### CatsEyeXI custom recipes (0.7.0)

Custom recipes come from the user-saved BG Wiki
[CatsEyeXI Systems/Synthesis](https://www.bg-wiki.com/ffxi/CatsEyeXI_Systems/Synthesis)
page. The importer reads Custom Materials, Food, Equipment, Guild NMs and Jug Pet
tables: 96 source rows, excluding one desynthesis row, produce 95 synthesis recipes.
Three ingredient alternatives produce 98 runtime entries. Equipment-stat tables
and furnishings explicitly marked as having unchanged ingredients are not imported.
Hidden item tooltips are stripped, while visible requirements and acquisition notes
are preserved. Unlabeled HQ results are marked **HQ (listed)** rather than guessing
their HQ tier. An omitted output quantity is treated as one.

Multi-skill custom recipes appear under every listed skill. The selected craft's
requirement controls its displayed level and level filtering. For example,
Fjoturangon appears at Woodworking 94, Smithing 40 and Goldsmithing 40. **All crafts**
matches a level range against any listed requirement; its row shows the first
listed skill's level. Player-level filtering requires a specific craft. Requirements
are displayed, not checked before synthesis.

Explicit ingredient alternatives appear as separate **Using ...** entries: Arioch
or Bastet Fang, Strider or Trotter Boots, and Herald's or Crier's Gaiters. Each entry's
counts, gathering and batch use only that ingredient choice. They do not pool stocks
across alternatives or switch ingredients during a batch.

Blank Key's **Any Coffer Key** becomes one entry per coffer-key item found in
Inventory or selected Satchel/Sack/Case bags. Selection uses the client's English
item names ending in ` Coffer Key`; chest keys are excluded. Each entry consumes
only its named key. Without a recognized key, the placeholder remains browsable
but cannot be gathered or crafted. No item IDs are guessed for custom materials:
the usual client-resource lookup and missing/ambiguous-name checks still apply.

`data/catseye.json` records source URL, saved-file hash, import time, section counts
and exclusions. Regenerate both JSON and runtime Lua with:

```powershell
python tools/import_catseye.py --html sources/catseye-synthesis.html
```

Custom recipes have automated coverage but still need an in-game smoke test.

### Standard recipe sources

The eight standard datasets were checked against user-saved BG Wiki pages on
2026-10-19 and reimported in 0.7.1, replacing the provisional PegasusXI provenance.
All 4,134 Crafted Items rows were present. The audit corrected Sollerets' crystal
to Earth Crystal and restored seven generic HQ outputs missed by the importer.
See [the audit report](data/BG_WIKI_AUDIT.md) for details. These checks verify the
saved wiki pages, not CatsEyeXI server behavior.

Each `data/<craft>.json` is a readable normalized dataset. Its `.lua` counterpart
is the generated runtime version, requiring no network or Python in game. Metadata records
the actual URL, preferred URL, retrieval timestamp, source SHA-256 and row counts.
Ingredients retain quantities, alternate recipes retain separate stable IDs, and
the complete requirements text preserves key items and subcrafts.

Uncertain level labels such as `98+` and `105~106` remain visible; filtering uses
their lower bound. Unknown levels appear only with both manual bounds blank and
player-level mode off. Retail/tome recipes above 110 remain in the source data.

The source's Nagan recipe lists nine ingredient units; it is retained with a visible
warning and cannot be crafted or gathered until verified. Elemental synthesis
crystals are distinguished from materials such as Emerald Crystal. Source errors
are not silently corrected. Desynthesis and Crafted Sets sections are not imported.

## Refreshing recipe data

Requires Python 3 and `pip install -r requirements-dev.txt` (lupa is for tests).

```powershell
python tools/import_cooking.py
python tools/import_cooking.py --craft Alchemy
# Or use a saved, rendered BG Wiki page when automated access is blocked:
python tools/import_cooking.py --html sources/Cooking.html --url https://www.bg-wiki.com/ffxi/Cooking
# Refresh the item alias audit using the pinned inputs described in the audit report:
python tools/audit_lsb_orders.py
```

The default URL is BG Wiki. The importer accepts rendered HTML, not MediaWiki
wikitext. The current layout is tested against all eight saved BG Wiki pages.
It rejects missing sections, invalid rows, unrecognized output labels, missing crystals
and empty/challenge pages before replacing existing files. Review data diffs after
every import. Unknown numeric levels are preserved explicitly. Keep source HTML in
ignored `sources/` for local reproducibility; attribution remains with the source
wiki and contributors. Review source licensing before redistributing scraped data.

```powershell
python -m unittest discover -s tests -v
python tools/package_addon.py
```

Tests cover parsing, Lua 5.1 loading, filters, quantities, alternate recipes, storage,
packet layout/checksum, stack allocation, revalidation, movement/zoning, duplicate
clicks, result/timeout handling and mocked addon rendering. Live VanaCore UI and
client synthesis behavior still require an in-game smoke test.

## Preferred craft sources

- https://www.bg-wiki.com/ffxi/Alchemy
- https://www.bg-wiki.com/ffxi/Bonecraft
- https://www.bg-wiki.com/ffxi/Leathercraft
- https://www.bg-wiki.com/ffxi/Clothcraft
- https://www.bg-wiki.com/ffxi/Goldsmithing
- https://www.bg-wiki.com/ffxi/Smithing
- https://www.bg-wiki.com/ffxi/Woodworking

## Development history

See [development history](CHANGELOG.md) for earlier milestones. The warp hang
investigated during development was confirmed to originate in a separate addon
and has been resolved; it was unrelated to CookBook.


## Rank-up recipes

Enable **Rank-up recipes only** to show recipes producing guild test items. It
combines with the other filters, including skill level and ingredients. Matching
rows show **Rank-up: Recruit**, etc.; expanded details show the craft, skill range,
and required turn-in. Alternate recipes producing the same item are also marked.

The 80 entries come from the Rank Items tables in the eight saved BG Wiki craft
pages. These are the wiki requirements, not a separate verification of CatsEye
server overrides. Expert entries preserve the HQ-crystal and key-item conditions.
The Craft button still uses the recipe's listed crystal; it does not substitute an
HQ crystal or turn items in. Recipe rank labels do not check your current guild rank.

Regenerate with `python tools/import_rankups.py <saved-html-directory>`.
Source hashes and structured entries are in `data/rankups.json`.

Craft headings use transparent icon-and-text artwork, with Tangerine Bold as a fallback. Manual Gather buttons have been removed; Craft still automatically gathers ingredients for the selected batch.

Settings now include a Font dropdown: System font, Tangerine Bold, Kalam, Great Vibes, Lora, and Cormorant Garamond. Kalam is the default for new settings; existing choices are preserved. The choice is saved per character. The skill label remains Tangerine Bold; title and button lettering is image artwork. All bundled font licenses are in fonts/.

The title skill readout shows tenths, e.g. `~ 64.3`. **Fractional skill levels are
estimates and may not be 100% accurate.** The starting fraction and gains while the
addon is unloaded may be unknown. Self-targeted skill-gain messages are tracked
while loaded, including manual crafts with the window hidden, and estimates are
saved per character. Whole-level updates constrain the estimate. Skill filters
continue using the native skill level.

Recipes with a complete ingredient set show a craft-specific bead on the right. Clicking it auto-gathers and makes one synthesis attempt, regardless of the batch slider. Ingredient lines are dark green when sufficient and dark red when short, including crystals and selected portable bags.
