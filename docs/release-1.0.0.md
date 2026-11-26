# CookBook 1.0.0

First public release of CookBook, an illustrated crafting companion for Ashita v4 and VanaCore.

- Animated bookmarks for all eight crafts, All crafts, and Settings.
- 4,134 standard recipes and 98 CatsEyeXI custom entries.
- Item/ingredient search, skill ranges, available-ingredient and leveling filters.
- Ingredient gathering from Inventory, Satchel, Sack and Case.
- Bounded batches of 1-6 crafting attempts with auto-gather and completion echoes.
- Adjustable book/text sizing, wrapped details and image scroll controls.
- Bundled Tangerine Bold font and license.

## Install

Extract `CookBook-1.0.0.zip` into `VanaCore/addons/ashita` or `Ashita/addons`.
Load with `/addon load cookbook`; toggle with `/cb`.

Key items and subcraft requirements are displayed, not automatically validated.
An intermittent VanaCore warp hang was reported during development; its cause remains unconfirmed. See README troubleshooting.

Validation: 93 automated tests passed; the runtime ZIP is checked file-for-file.
