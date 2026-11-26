"""Build a runtime-only release ZIP and verify every archived file."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CRAFTS=('cooking','alchemy','bonecraft','leathercraft','clothcraft','goldsmithing','smithing','woodworking')
FILES = ('CookBook.lua', 'book.lua', 'craft.lua', 'batch.lua', 'gather.lua', 'filter.lua', 'game.lua', 'item_names.lua',
         'recipes.lua', 'leveling.lua', 'data/leveling.lua', 'data/item_aliases.lua', 'data/catseye.lua', 'data/catalog.lua', 'THIRD_PARTY_NOTICES.txt') + tuple('data/'+craft+'.lua' for craft in CRAFTS)
FILES += tuple('images/'+name+'.png' for name in ('bottom','top','all','settings','close','arrow-up','arrow-down') + CRAFTS)
FILES += ('fonts/Tangerine-Bold.ttf', 'fonts/OFL-Tangerine.txt')

def main():
    version = re.search(r"addon.version = '([^']+)'", (ROOT / 'CookBook.lua').read_text())[1]
    output = ROOT.parent / f'CookBook-{version}.zip'
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, 'CookBook/' + name)
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == {'CookBook/' + name for name in FILES}
        for name in FILES:
            assert archive.read('CookBook/' + name) == (ROOT / name).read_bytes()
    print(f'Verified {output}: {len(FILES)} runtime/license files, {output.stat().st_size:,} bytes')

if __name__ == '__main__':
    main()
