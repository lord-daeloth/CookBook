"""Build a runtime-only release ZIP and verify every archived file."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CRAFTS=('cooking','alchemy','bonecraft','leathercraft','clothcraft','goldsmithing','smithing','woodworking')
FILES = ('CookBook.lua', 'native_ui.lua', 'book.lua', 'craft.lua', 'batch.lua', 'gather.lua', 'filter.lua', 'game.lua', 'item_names.lua',
         'skill_progress.lua', 'rankups.lua', 'data/rankups.lua', 'recipes.lua', 'leveling.lua', 'data/leveling.lua', 'data/item_aliases.lua', 'data/catseye.lua', 'data/catalog.lua', 'THIRD_PARTY_NOTICES.txt') + tuple('data/'+craft+'.lua' for craft in CRAFTS)
FILES += tuple('images/'+name+'.png' for name in ('bottom','top','all','settings','close','arrow-up','arrow-down') + CRAFTS)
FILES += tuple('images/craft-'+craft+'.png' for craft in CRAFTS)
FILES += tuple('images/bead-'+craft+'.png' for craft in CRAFTS)
FILES += ('key_items.lua', 'data/desynth.lua', 'images/bead-desynth.png', 'images/craft-desynth.png')
FILES += tuple('images/title-'+name+'.png' for name in CRAFTS+('all','settings'))
FILES += tuple('fonts/'+name for name in ('Tangerine-Bold.ttf','OFL-Tangerine.txt','Kalam-Regular.ttf','OFL-kalam.txt','GreatVibes-Regular.ttf','OFL-greatvibes.txt','Lora[wght].ttf','OFL-lora.txt','CormorantGaramond[wght].ttf','OFL-cormorantgaramond.txt','SOURCES.txt'))

def main():
    version = re.search(r"addon.version = '([^']+)'", (ROOT / 'CookBook.lua').read_text())[1]
    output = ROOT.parent / f'CookBook-Vanacore-{version}.zip'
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
