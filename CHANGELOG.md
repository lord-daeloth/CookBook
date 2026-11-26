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

