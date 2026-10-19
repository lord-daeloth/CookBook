"""Match the saved CatsEyeXI Suggested Recipes tables to existing recipe IDs."""
import argparse
import hashlib
import itertools
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
from import_cooking import lua, item, text

ROOT = Path(__file__).resolve().parents[1]
CRAFTS = ('Woodworking', 'Smithing', 'Goldsmithing', 'Clothcraft', 'Leathercraft', 'Bonecraft', 'Alchemy', 'Cooking')
SOURCE = 'https://www.bg-wiki.com/ffxi/CatseyeXI_Crafting_Guide'
GEODES = {'Flame Geode','Snow Geode','Breeze Geode','Soil Geode','Thunder Geode','Aqua Geode','Light Geode','Shadow Geode'}
AVATARITES = {'Ifritite','Shivite','Garudite','Titanite','Ramuite','Leviatite','Carbite','Fenrite'}
BATCH_MATERIALS = {'Bundling Twine','Workshop Anvil','Mandrel','Spindle','Zephyr Thread','Tanning Vat','Shagreen File','Triturator'}

def normalize(name):
    return re.sub(r'[^a-z0-9]', '', name.lower())

def parse(raw):
    soup = BeautifulSoup(raw, 'html.parser')
    for node in soup.select('.hidden, script, style'):
        node.decompose()
    start = soup.find(id='Suggested_Recipes')
    if not start:
        raise ValueError('Suggested Recipes section missing')
    entries, found = [], set()
    for element in start.parent.find_next_siblings():
        if element.name in ('h1','h2'):
            break
        tables = [element] if element.name == 'table' else element.find_all('table')
        for table in tables:
            craft = text(table.find('th'))
            if craft not in CRAFTS or craft in found:
                raise ValueError('Unexpected/duplicate craft table: '+craft)
            found.add(craft)
            columns = None
            for row in table.find_all('tr'):
                headers = [text(c) for c in row.find_all('th', recursive=False)]
                if headers[:2] == ['Natural Cap','Recipe']:
                    if headers not in (['Natural Cap','Recipe','Notes'], ['Natural Cap','Recipe','Ingredients','Notes']):
                        raise ValueError('Unknown columns: '+str(headers))
                    columns = headers
                    continue
                cells = row.find_all('td', recursive=False)
                if not cells or columns is None:
                    continue  # Cooking rank tests precede the Natural Cap header.
                # The saved Apple Juice row has an extra empty trailing cell.
                while len(cells) > len(columns) and not text(cells[-1]):
                    cells.pop()
                if len(cells) != len(columns):
                    raise ValueError('Unexpected row width: '+text(row))
                fields = dict(zip(columns,cells))
                cap = int(text(fields['Natural Cap']))
                recipe_text = text(fields['Recipe'])
                link = fields['Recipe'].find('a')
                name = text(link) if link else recipe_text
                entry = dict(craft=craft, cap=cap, name=name, recipe_text=recipe_text, notes=text(fields['Notes']))
                if 'Ingredients' in fields:
                    choices = []
                    for li in fields['Ingredients'].find_all('li'):
                        # Parenthesized numbers are variant skill caps, not quantities.
                        value = re.sub(r'\(\d+\)', '', text(li))
                        choices.append([item(v.strip()) for v in value.split(' or ')])
                    if not choices:
                        raise ValueError('Cooking ingredients missing: '+name)
                    entry['ingredient_options'] = list(map(list,itertools.product(*choices)))
                entries.append(entry)
    if found != set(CRAFTS) or any(not any(e['craft']==c for e in entries) for c in CRAFTS):
        raise ValueError('Incomplete craft tables')
    return entries

def ingredients_key(ingredients):
    result = Counter()
    for ing in ingredients:
        result[normalize(ing['name'])] += ing['count']
    return result

def match(entries, recipes):
    by_recipe = {}
    for entry in entries:
        craft, cap, name = entry['craft'], entry['cap'], entry['name']
        notes, explanation = entry['notes'], ''
        family = None
        if craft == 'Goldsmithing' and name == 'Sardonyx' and 'Flame Geode' in entry['recipe_text']:
            family = GEODES
            explanation = 'Guide shorthand interpreted as all eight elemental geode-to-gem recipes at cap 51; not rock-cutting recipes.'
        elif craft == 'Goldsmithing' and name == 'Zircon' and 'Shivite' in entry['recipe_text']:
            family = AVATARITES
            explanation = 'Guide shorthand interpreted as all eight avatarite-to-gem recipes at cap 81; not rock-cutting recipes.'
        elif 'etc.' in entry['recipe_text']:
            raise ValueError('Unrecognized shorthand: '+entry['recipe_text'])
        if name == 'Fried Pototo' and craft == 'Cooking':
            name = 'Fried Popoto'
            explanation = 'The guide spells this Fried Pototo; matched to Fried Popoto using its listed ingredients.'
        expected_cap = cap
        if craft == 'Woodworking' and name == 'Jacaranda Lumber' and cap == 104:
            expected_cap = 103
            explanation = 'The guide lists natural cap 104; the BG Wiki recipe lists 103. Level filtering uses the recipe cap 103.'
        matches = []
        for recipe in recipes:
            level = recipe.get('skills', {}).get(craft, recipe['level'] if recipe['craft']==craft else None)
            if level is None:
                continue
            names = {i['name'] for i in recipe['ingredients']}
            if any(' Kit ' in n for n in names) or names & BATCH_MATERIALS:
                continue
            if family:
                if level != expected_cap or len(recipe['ingredients']) != 2 or not names & family:
                    continue
                if not any(i['name']=='Wind Crystal' and i['count']==1 for i in recipe['ingredients']):
                    continue
                if any(i['count']!=1 for i in recipe['ingredients']):
                    continue
            else:
                if normalize(recipe['outputs'][0]['name']) != normalize(name):
                    continue
                if 'ingredient_options' in entry:
                    if ingredients_key(recipe['ingredients']) not in [ingredients_key(x) for x in entry['ingredient_options']]:
                        continue
                elif level != expected_cap:
                    continue
            matches.append(recipe['id'])
            info = dict(cap=cap, name=entry['name'], notes=notes, explanation=explanation)
            by_recipe.setdefault(recipe['id'], {})[craft] = info
        if not matches or (family and len(matches)!=8):
            raise ValueError(f'Unresolved guide entry: {craft} {entry["recipe_text"]} ({len(matches)} matches)')
        entry['matched_ids'] = matches
    return by_recipe

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    args = parser.parse_args()
    raw = args.html.read_bytes()
    entries = parse(raw)
    recipes = []
    for stem in [c.lower() for c in CRAFTS]+['catseye']:
        recipes.extend(json.loads((ROOT/'data'/f'{stem}.json').read_text(encoding='utf-8'))['recipes'])
    mapping = match(entries, recipes)
    data = dict(source=SOURCE, source_sha256=hashlib.sha256(raw).hexdigest(),
                imported_at=datetime.now(timezone.utc).isoformat(), entry_count=len(entries),
                matched_recipe_count=len(mapping), entries=entries, by_recipe=mapping)
    runtime = dict(source=SOURCE, by_recipe=mapping)
    for name, content in {'leveling.json':json.dumps(data,ensure_ascii=False,indent=2)+'\n',
                          'leveling.lua':'-- Generated by tools/import_leveling.py.\nreturn '+lua(runtime)+'\n'}.items():
        path = ROOT/'data'/name
        temporary = path.with_suffix(path.suffix+'.tmp')
        temporary.write_text(content,encoding='utf-8')
        temporary.replace(path)
    print(f'Matched all {len(entries)} guide entries to {len(mapping)} recipe variants.')

if __name__ == '__main__':
    main()
