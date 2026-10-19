# CookBook

An Ashita v4 offline recipe browser. Cooking has 516 starter recipes; Alchemy,
Bonecraft, Leathercraft, Clothcraft, Goldsmithing, Smithing and Woodworking are placeholders.

## Install and use

Copy this folder to `Ashita/addons/CookBook` (only the Lua files and `data/cooking.lua`
are required). In game:

```text
/addon load CookBook
/cb
/cb show
/cb hide
/cb refresh
```

The window opens on load. `/cookbook` also works. Filters and visibility persist
through Ashita's settings library.

- Select a craft and search item names (NQ and HQ), or toggle ingredient search.
  Searches are case-insensitive literal substrings; crystals count as ingredients.
- Minimum/maximum levels are inclusive. Blank fields mean no bound (0–150).
  Invalid ranges show an explanation rather than silently changing the values.
- Player level uses the selected craft's base skill through **5 levels above** by
  default. Change “Levels above” to 0 for an exact match. This is a browsing range,
  not a guarantee of skillups or synthesis success; gear/support are not included.
- Have ingredients includes the crystal and required quantities for one synthesis,
  aggregated across selected bags. Inventory, Satchel, Sack and Case are selected
  initially; Safe, Safe 2, Storage and Locker can be included. Counts refresh every
  two seconds while visible and can be refreshed manually.
- Expand a recipe for NQ/HQ yields, requirements and owned ingredient counts.

Storage reflects client-loaded data; remote bags can be incomplete or stale until
the game loads them. Items must be moved to Inventory before synthesis. Temporary
items, wardrobes, delivery boxes and other characters are not scanned. Item names
are matched against English short and singular resource names; unmatched wiki names
conservatively count as missing. Key items, subcrafts and access restrictions are
displayed but not validated. No items are moved and no synthesis packets are sent.

## Data and provenance

The requested source is [BG Wiki Cooking](https://www.bg-wiki.com/ffxi/Cooking).
During initial development on 2026-10-19, both direct access (HTTP 403) and browser
access were blocked by site verification. The bundled **provisional** dataset was
therefore imported from [PegasusXI Cooking](https://pegasusxi.com/wiki/Cooking),
which exposes the same three-column Cooking Crafted Items layout. It has **not**
been verified against BG Wiki or CatsEyeXI server recipes. This fallback is labeled
in the UI and in the data, not represented as a successful BG Wiki scrape.

`data/cooking.json` is the readable normalized dataset. `data/cooking.lua` is the
generated runtime version, requiring no network or Python in game. Metadata records
the actual URL, preferred URL, retrieval timestamp, source SHA-256 and row counts.
Ingredients retain quantities, alternate recipes retain separate stable IDs, and
the complete requirements text preserves key items and subcrafts.

Uncertain level labels such as `98+` and `105~106` remain visible; filtering uses
their lower bound. Unknown levels appear only with both manual bounds blank and
player-level mode off. Retail/tome recipes above 110 remain in the source data.

## Refreshing the Cooking data

Requires Python 3 and `pip install -r requirements-dev.txt` (lupa is for tests).

```powershell
python tools/import_cooking.py
# Or use a saved, rendered BG Wiki page when automated access is blocked:
python tools/import_cooking.py --html sources/Cooking.html --url https://www.bg-wiki.com/ffxi/Cooking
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
```

Tests cover parsing, Lua 5.1 loading, filters, quantities, alternate recipes, storage
aggregation, zoning and a mocked addon render/command lifecycle. Live Ashita UI and
client storage behavior still require an in-game smoke test.

## Future craft sources

- https://www.bg-wiki.com/ffxi/Alchemy
- https://www.bg-wiki.com/ffxi/Bonecraft
- https://www.bg-wiki.com/ffxi/Leathercraft
- https://www.bg-wiki.com/ffxi/Clothcraft
- https://www.bg-wiki.com/ffxi/Goldsmithing
- https://www.bg-wiki.com/ffxi/Smithing
- https://www.bg-wiki.com/ffxi/Woodworking
