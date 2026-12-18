# 1.2.2 — 2026-12-17

- CookBook checks 48 key items across 571 recipes before gathering or crafting.
- The Craft button and quick-craft bead stay disabled while key item data loads or a required key item is missing. Expand the recipe to see why.
- For example, Lauan Lumber x3 requires Lumberjack. The single-log recipe remains available without it.
- Ingredient counts still reflect materials alone. Subcraft levels remain unchecked.

# 1.2.1 — 2026-12-15

- Added 55 verified item mappings for inventory counts, auto-gather, and crafting. Demon Arrow now recognizes Blk. Chc. Fltchg. and Demon Arrowhd.
- Updated the book artwork in `images/top.png`.

# 1.2.0 — 2026-12-11

- Added 225 desynthesis entries from the saved FFXIclopedia page, grouped into seven crafts (the source has no Cooking section).
- Added All recipes / Desynth only / Hide desynth filtering and desynth-specific craft/bead artwork.
- Desynth rows identify the item consumed; expanded recipes describe possible results, preserving unknown quantities and source uncertainties.
- Desynthesis uses the existing bounded crafting and auto-gather flow. It is excluded from rank-up and suggested leveling matches.

# 1.1.1 — 2026-12-05

- Added craft-specific beads beside recipes with a full set of ingredients. Each click auto-gathers and makes one attempt, independent of the batch slider.
- Ingredient quantities use dark green ink when sufficient and dark red when short, counting selected portable storage and crystals.
- New settings default to Kalam; the original font remains available as System font. Existing font choices are preserved.

# 1.1.0 — 2026-12-02

- Promoted the user-tested native VanaCore port to a stable release. Install under addons/vanacore/CookBook; the v1.0.0 Ashita release remains available separately.
- Native game, inventory, events, packets, settings, and ImGui integration.
- Added craft/title artwork, refined heading placement, and six bundled font choices with licenses.
- Added rank-up labels and filtering from all eight saved craft pages.
- Added saved fractional skill estimates from self-targeted skill-gain messages, including manual crafting. Fractional values may not be fully accurate.
- Retained explicit batches of 1–6 attempts and portable-bag auto-gather; removed manual Gather buttons.

# 1.0.0-vanacore.14

- Fixed fractional tracking to consume self-targeted incoming 0x029 SkillGain/SkillDrop messages, as emitted by LSB, instead of relying on 0x06F fields.
- Ignores other players, injected messages, and whole-level announcements. Synthesis results no longer count toward fractional progress, avoiding double-counting.
- Added regression tests for the reported three +0.3 gains and for manual crafting while hidden.

# 1.0.0-vanacore.13

- Displays fractional crafting skills with an asterisk for uncertain estimates. Tracks self-synthesis packet gains, including manual crafts while hidden, and saves estimates per character.
- Narrows possible totals using whole-level updates; resets certainty after tracking interruptions. Filtering still uses the native skill value.

# 1.0.0-vanacore.12

- Nudged the skill label upward another six design pixels.
- Replaced the Tangerine toggle with a saved font dropdown: Default, Tangerine Bold, Kalam, Great Vibes, Lora, Cormorant Garamond. Migrates the previous toggle and includes font licenses.

# 1.0.0-vanacore.11

- Enlarged the skill label and added a saved Use Tangerine everywhere setting for controls, recipe lists, and tooltips. Image lettering is unchanged.

# 1.0.0-vanacore.10

- Shifted title artwork 30 design pixels left and 10 down. Moved the skill readout to the right of the title and formatted it as ~ 63 (or ~ ? when unavailable).

# 1.0.0-vanacore.9

- Moved title icons into the cleared upper-left page space and aligned the skill readout below the lettering. Included the updated page background.

# 1.0.0-vanacore.8

- Shifted title artwork down and right; moved the skill readout beneath the lettering. Lowered the left-page controls slightly to preserve spacing at larger text sizes.

# 1.0.0-vanacore.7

- Added revised transparent title artwork, including title-all.png and the 2:1 Settings title, preserving proportions and the player skill readout.

# 1.0.0-vanacore.6

- Restored text craft headings with Tangerine Bold and retained the skill readout. Title images are no longer loaded or packaged; source artwork is preserved.
- Craft image buttons and removal of manual Gather buttons remain unchanged.

# 1.0.0-vanacore.5

- Removed manual Gather ingredients / Gather max sets buttons and their recipe help text; Craft auto-gather is unchanged.
- Added title images for all eight crafts, All crafts and Settings; preserved the player skill readout.

# 1.0.0-vanacore.4

- Replaced Craft with skill-specific image buttons, preserving aspect ratio, disabled dimming, and batch limits.
- Artwork follows the recipe's main craft, including All crafts view. Added all eight images to the runtime package.

# 1.0.0-vanacore.3

- Added rank-up labels, expanded turn-in requirements and skill ranges, and a Rank-up recipes only filter.
- Imported 80 BG Wiki rank items across eight crafts; all match the catalog (103 recipe/rank pairs).
- Preserved Expert HQ-crystal/key-item requirements without changing crafting behavior.
- Added reproducible importer, source hashes, matching/filter/UI regression tests.

# 1.0.0-vanacore.2

- Fixed disabled Craft/Gather buttons: resolve the player entity from party member 1 instead of the selected target returned by game.self().
- Added regression coverage for no target, another target, and unavailable player entries.

# Native VanaCore port: 1.0.0-vanacore.1

- Native events, player/craft snapshots, inventory, packets, completion echo, and per-character settings.
- Preserved book rendering, bundled fonts, recipes, filters, portable gathering, and six-attempt limit.
- Texture loading uses the device bridge used by VanaCore's native auction-house addon.
- Added native inventory, readiness, packet serialization, and own-packet regression tests.
- Fresh settings; no automatic Ashita settings import.
- In-game rendering, gathering, synthesis, reload, and zoning validation remains pending.

Original Ashita history follows.

# Development history

**Resolved, November 26, 2026:** The previously investigated warp hang was
confirmed to originate in a separate addon and has been fully resolved. It was
unrelated to CookBook. The investigation entries below are historical.

These entries record development milestones and investigations before 1.0.0.
Some describe superseded layouts or provisional findings.

## 0.11.4: bundled title font

Craft titles use Tangerine Bold, bundled with its SIL Open Font License in
`fonts/`. No Windows font installation is required. Skill text and controls
keep their normal font; if custom font loading is unavailable, titles fall back
to the normal font. The larger heading and translucent Close button remain.

## 0.11.0: illustrated book interface

The book uses the supplied bottom layer, ten bookmark strips, then the top layer.
Click a craft ribbon to filter its recipes, the checklist for all crafts, or the
gears for Settings. Hovered ribbons ease down 8 artwork pixels; the selected
ribbon stays 24 pixels down. Tooltips identify each craft. Filters and batch
status appear on the left page, with expandable recipes on the right. Both pages
scroll independently. Settings contains text size, book size and storage choices.
Drag an empty part of the book to move it; Close or `/cb hide` hides it without
cancelling a batch. `/cb stop` cancels the batch. Existing filters are preserved
when changing bookmarks. Game snapshots are taken before drawing, and crafting
actions run after both pages close.

The ZIP includes all twelve runtime PNGs; `images/mockup.png` is reference-only.
Textures load once before drawing and release on unload. If loading fails, a
chat diagnostic is printed and the plain interface remains available. This first
book build has mocked rendering/action tests; actual texture rendering, bookmark
feel and layout still need an in-game check on the target runtime.

## 0.10.2: player skill range

The player-skill toggle now sits below the manual Minimum/Maximum row.
In player-skill mode, Levels below appears before Levels above. Leave below
blank to include every lower level, or enter 0–110 to limit the range.
For skill 13, below 5 and above 5 shows levels 8–18; blank below shows 0–18.
The lower limit never goes below zero. Version 0.10.1 also applies text sizing
inside the recipe list, including expanded details and buttons.

## 0.10.0: layout and batch notifications

Craft and recipe source selectors share a padded row. Manual level boxes and the
player-level toggle share another row; the toggle displays the current skill.
Player-level mode includes levels from zero up to skill plus the extra levels.
Notes labels/tooltips are removed. Text size is adjustable from 75-160% and saved.
Text-input cursors are white using VanaCore's dedicated cursor color, with a
text-color fallback for older Ashita. Completed batches issue one local `/echo`
with the number of attempts; cancelled or timed-out batches do not announce
completion. Game reads, packet sends and echoes remain outside UI drawing.

## 0.9.2: separate rendering from native game operations

The follow-up reproduction succeeded after a successful Roasted Corn synthesis
when the window was hidden, with CookBook still loaded. This narrows the issue to
the visible path or its timing, but does not establish the native hang's cause.
Player skill and inventory snapshots are now taken before opening the ImGui
window. Craft/Gather button actions dispatch only after closing it, with the
existing action-time inventory and player revalidation. A regression test rejects
native game reads or synthesis sends inside the window's Begin/End scope.
This is a candidate fix; craft and warp with the window visible to verify in game.
Until confirmed, hiding the window before warping is the tested workaround.

## 0.9.1: zone-transition hardening

CookBook now suspends native reads and rendering on the incoming zone response,
clears synthesis/transfer/batch tracking, and waits until two seconds after the
zone update before checking readiness again. Unavailable player state also stops
controllers before their updates. Synthesis results are copied in the packet
callback and processed on the presentation callback instead of querying native
player/entity state from packet dispatch. No batch resumes across a zone change.

This is a defensive change for the reported Homepoint hang after crafting on
VanaCore 0.7.138 with CookBook 0.8.4. The October 19 logs show a successful warp,
an Iron Bread synthesis, then a hang during the next zone load; Windows records
AppHangB1 without a faulting-module stack. The root cause and effectiveness of
this change remain unconfirmed until tested in game. Restart the client, install
this version in the active VanaCore/addons/ashita/cookbook folder, then repeat
crafting followed by the same Homepoint warp. Preserve fresh logs if it recurs.

