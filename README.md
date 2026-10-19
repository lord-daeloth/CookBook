# CookBook

An Ashita v4 offline recipe browser with 4,134 provisional standard recipes across
eight crafts, plus 98 CatsEyeXI custom recipe entries (95 recipes with alternatives).

| Craft | Recipes |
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
bounded Craft button. Key items/subcraft requirements are displayed, not validated.

## Install and use

Extract the release ZIP into `Ashita/addons`, or copy this folder to
`Ashita/addons/CookBook`. Runtime files are the root Lua files, all `data/*.lua`
files and `THIRD_PARTY_NOTICES.txt`. In game:

```text
/addon load CookBook
/cb
/cb show
/cb hide
/cb refresh
/cb stop
```

The window opens on load. `/cookbook` also works. Filters and visibility persist
through Ashita's settings library.

- Select a craft and search item names (NQ and HQ), or toggle ingredient search.
  Searches are case-insensitive literal substrings; crystals count as ingredients.
- Recipe source selects **All recipes**, **Standard**, or **CatsEyeXI custom**.
  Custom entries carry a **Custom** label; standard versions remain separate.
- Minimum/maximum levels are inclusive. Blank fields mean no bound (0–150).
  Invalid ranges show an explanation rather than silently changing the values.
- Player level uses the selected craft's base skill through **5 levels above** by
  default. Change “Levels above” to 0 for an exact match. This is a browsing range,
  not a guarantee of skillups or synthesis success; gear/support are not included.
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
  It is not the output quantity or a success guarantee. Unlike Gather max sets,
  it does not cap the count for Inventory space or restrict it to portable bags.

Storage reflects client-loaded data. Version 0.6.0 removes Mog Safe, Safe 2, Storage
and Locker entirely, including old saved selections. No browsing, gathering or
crafting scan uses those bags. Items must be in Inventory before synthesis. Temporary
items, wardrobes, delivery boxes and other characters are not scanned. Item names
are matched against English short and singular resource names; unmatched wiki names
conservatively count as missing. Key items, subcrafts and access restrictions are
displayed but not validated.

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
automatic restart. Standalone Gather max sets may gather more than six sets, but
Craft can only send up to six synthesis requests per explicit click.

The addon reserves exact quantities across stacks, excludes locked/equipped and
bazaar items, and re-reads player state and inventory slots immediately before
sending. Crafting name matches are exact English short/singular resource names
(case/spacing ignored), not fuzzy matches. An unknown or ambiguous name disables
crafting for that recipe. Packet ingredients preserve wiki order except for exact
matches with the supplied Windower Craft reference; `data/craft_order.lua` records
those reference order corrections without changing recipe ingredients.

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
crystals, or verify key items/subcrafts. Recipes remain provisional and the server
decides whether a synthesis is valid. Packet behavior is covered by offline tests;
actual synthesis still needs in-game testing. Start with a familiar inexpensive
recipe such as Roasted Corn (Fire Crystal + Millioncorn).

## Gather ingredients (0.3.0)

Expand a recipe and click **Gather ingredients** to bring the missing crystal and
ingredient quantities for **one synthesis** into Inventory. Enable the desired
Satchel, Sack and Case bags under Storage selection; they are considered in that
order. Inventory is always counted, even when excluded from the browsing filter.
Safe, Safe 2, Storage and Locker are unsupported. Standalone gathering never opens
clusters or starts crafting.

Before moving anything, CookBook checks that all materials are present and there
is capacity for the ingredients plus one free slot for the result. It uses existing
unlocked Inventory stacks when possible, otherwise requests a new slot. Locked,
equipped and bazaar items are excluded. Exact English name matching follows the
Craft button's rules; missing or ambiguous names stop the operation.

Each transfer is revalidated immediately before sending. Only one transfer is in
flight at a time, and both the source bag's quantity decrease and Inventory's
quantity increase must be observed before continuing. Inventory is reread between
transfers so auto-sort and split stacks are handled. Crafting is disabled while
gathering and during the brief settling period afterward.

**Cancel gathering** stops subsequent moves; a move already sent may still finish.
Timeouts, changing characters/zones, movement or becoming busy stop gathering
without retrying. Items already moved remain in Inventory. A hidden CookBook window
continues tracking the operation; unloading/reloading stops tracking, so avoid it
during a transfer. Bag data may be unavailable or server access may reject a move;
in that case the operation stops with a message. Real transfers still require an
in-game smoke test.

### Gather max sets (0.4.0)

**Gather max sets** calculates the maximum number of complete synthesis sets from
usable items in Inventory plus the selected Satchel/Sack/Case bags. It includes
one crystal per synthesis and honors ingredient quantities. For a recipe needing
one A and one B, 6 A and 13 B yield 6 sets (provided you also have 6 crystals).
For two A per synthesis, those same stocks yield 3 sets.

Only missing quantities are moved. If Inventory already has 2 A and 1 B toward a
six-set target, the addon pulls 4 A and 5 B. Surplus already in Inventory stays
there; the addon never moves it out to balance totals. If the batch does not fit,
it gathers the largest complete batch that fits while leaving one result slot
free. The status message reports the target set count and any space limit.

The target is fixed when you click, then revalidated between transfers; new stock
arriving later does not expand the batch. The ordinary Gather ingredients button
still gathers one set. Neither button starts crafting. “Sets” means synthesis
attempts, not output items: normal yield and HQ results determine output quantity.

## Data and provenance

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

The requested sources are the eight BG Wiki craft pages listed below. On
2026-10-19 BG Wiki direct access was blocked, and Cooking browser access was also
blocked by site verification. The bundled **provisional** datasets were therefore
imported from the corresponding PegasusXI craft pages (for example,
[Cooking](https://pegasusxi.com/wiki/Cooking) and [Alchemy](https://pegasusxi.com/wiki/Alchemy)),
which expose the three-column Crafted Items layout. The data has **not**
been verified against BG Wiki or CatsEyeXI server recipes. This fallback is labeled
in the UI and in the data, not represented as a successful BG Wiki scrape.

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
# Optional: rebuild exact-match ordering from the supplied Windower addon:
python tools/import_craft_order.py path/to/craft/recipes.lua
```

The default URL is BG Wiki. The importer accepts rendered HTML, not MediaWiki
wikitext. The current layout was tested against the fallback; a successful BG Wiki
import is still pending. It rejects missing sections, invalid rows, missing crystals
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
clicks, result/timeout handling and mocked addon rendering. Live Ashita UI and
client synthesis behavior still require an in-game smoke test.

## Preferred craft sources

- https://www.bg-wiki.com/ffxi/Alchemy
- https://www.bg-wiki.com/ffxi/Bonecraft
- https://www.bg-wiki.com/ffxi/Leathercraft
- https://www.bg-wiki.com/ffxi/Clothcraft
- https://www.bg-wiki.com/ffxi/Goldsmithing
- https://www.bg-wiki.com/ffxi/Smithing
- https://www.bg-wiki.com/ffxi/Woodworking
