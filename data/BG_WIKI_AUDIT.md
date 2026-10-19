# Standard recipe audit — 2026-10-19

Compared the eight user-supplied saved BG Wiki craft pages against CookBook 0.7.0.
Every data row in each Crafted Items section was counted independently of the
importer's NQ detection. All 4,134 rows are represented, with no missing recipes
or duplicate-row losses. Desynthesis and Crafted Sets remain outside this dataset.

| Craft | Source rows / imported recipes |
| --- | ---: |
| Cooking | 516 |
| Alchemy | 560 |
| Bonecraft | 363 |
| Leathercraft | 446 |
| Clothcraft | 519 |
| Goldsmithing | 628 |
| Smithing | 596 |
| Woodworking | 506 |

## Corrections

- Goldsmithing, Sollerets (46): changed Fire Crystal to **Earth Crystal**, matching
  the saved BG Wiki page. Greaves and two Mythril Sheets are unchanged.
- Goldsmithing, Tension Spring V (76): removed an extra space in the source's
  requirements text. No material, quantity or skill change.
- Fixed an importer omission for generic `HQ:` labels. Preserved the unspecified
  HQ tier rather than assigning it to HQ1. Restored these seven outputs:

| Craft | Recipe | Restored HQ output |
| --- | --- | --- |
| Cooking | Date Tea | Caravan Tea |
| Alchemy | Silence Dagger | Silence Dagger +1 |
| Alchemy | Bee Spatha | Bee Spatha +1 |
| Alchemy | Poison Dagger | Poison Dagger +1 |
| Alchemy | Poison Knife | Poison Knife +1 |
| Alchemy | Mokuto | Mokuto +1 |
| Bonecraft | Darksteel Jambiya | Darksteel Jambiya +1 |

No other normalized recipe differences were found. Nagan still lists nine
non-crystal ingredient units on BG Wiki; its existing warning and action block
remain. Wiki consistency does not establish CatsEyeXI server behavior.

## Provenance and verification

All eight datasets now use `https://www.bg-wiki.com/ffxi/<Craft>` as their actual
source. Each JSON records the saved HTML's SHA-256 and import timestamp. Original
HTML copies stay in ignored `sources/<craft>-bg-wiki.html`; no network fetch was
needed. Custom CatsEyeXI data is unchanged.

Regression checks compare parsed data to every bundled record and saved-file
hash, count every recipe row and output list entry independently, and verify
generic HQ parsing. Unknown output labels now fail the import instead of being
silently skipped. Exact-match packet ingredient ordering was regenerated against
the supplied Windower reference: 2,400 matching recipes, 900 order overrides.
