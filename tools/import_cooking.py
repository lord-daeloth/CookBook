"""Import rendered Crafted Items tables for any of the eight crafts; never silently skip a recipe."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_URL = 'https://www.bg-wiki.com/ffxi/Cooking'
CRYSTALS = {element+' Crystal' for element in ('Fire','Ice','Wind','Earth','Lightning','Water','Light','Dark')}

def text(node):
    return ' '.join(node.get_text(' ', strip=True).split())

def item(value):
    match = re.fullmatch(r'(.+?)(?:\s*[x×]\s*(\d+))?', value.strip())
    if not match:
        raise ValueError('Invalid item: ' + value)
    name, count = match.groups()
    return {'name': name.strip(), 'count': int(count or 1)}

def parse(html, craft='Cooking'):
    soup = BeautifulSoup(html, 'html.parser')
    start = soup.find(id=craft+'_Crafted_Items')
    if start is None and craft=='Bonecraft':
        start=soup.find(id='Bonecrafting_Crafted_Items')
    if start is None:
        raise ValueError(craft+' Crafted Items section missing (possibly a challenge page).')
    recipes, errors, candidates = [], [], 0
    for element in start.parent.find_next_siblings():
        if element.name == 'h1':
            break
        if element.name != 'table':
            continue
        for row in element.find_all('tr'):
            cells = row.find_all('td', recursive=False)
            if not cells:
                continue
            candidates += 1
            try:
                if len(cells) != 3:
                    raise ValueError('Expected three recipe columns')
                requirements = text(cells[1])
                craft_pattern='(?:Smithing|Blacksmithing)' if craft=='Smithing' else re.escape(craft)
                level = re.search(r'Main Craft:\s*'+craft_pattern+r'\s*-\s*\(([^)]*)\)', requirements)
                if not level:
                    raise ValueError('Missing '+craft+' level: ' + requirements)
                label = level[1].strip()
                if label and not re.fullmatch(r'\d+(?:\+|~\d+)?', label):
                    raise ValueError('Unrecognized level: ' + label)
                numbers = [int(n) for n in re.findall(r'\d+', label)]
                outputs = []
                for li in cells[0].find_all('li'):
                    match = re.fullmatch(r'(NQ|HQ[123]?):\s*(.+)', text(li))
                    if not match:
                        raise ValueError('Unrecognized output: ' + text(li))
                    outputs.append(dict(item(match[2]), quality=match[1]))
                if not outputs or outputs[0]['quality'] != 'NQ':
                    raise ValueError('Missing NQ output')
                ingredients = [item(text(li)) for li in cells[2].find_all('li')]
                crystals = [x for x in ingredients if x['name'] in CRYSTALS]
                if len(crystals) != 1 or len(ingredients) < 2:
                    raise ValueError('Missing/ambiguous crystal or ingredients')
                recipe = {'craft': craft, 'level': numbers[0] if numbers else -1,
                          'level_label': label or 'Unknown',
                          'level_max': numbers[-1] if numbers else -1, 'outputs': outputs,
                          'ingredients': ingredients, 'requirements': requirements}
                units=sum(x['count'] for x in ingredients if x['name'] not in CRYSTALS)
                if units>8:
                    recipe['warning']='Source lists more than eight ingredient units. Crafting is unavailable pending recipe verification.'
                signature = json.dumps(recipe, sort_keys=True, ensure_ascii=False)
                recipe['id'] = hashlib.sha256(signature.encode()).hexdigest()[:12]
                recipes.append(recipe)
            except ValueError as error:
                errors.append(f'Row {candidates}: {error}')
    if errors or not recipes:
        raise ValueError('\n'.join(errors) or 'No recipes found; existing data retained.')
    # Identical duplicate tables are harmless; distinct ingredient variants are retained.
    unique = {r['id']: r for r in recipes}
    return sorted(unique.values(), key=lambda r: (r['level'], r['outputs'][0]['name'], r['id'])), candidates

def lua(value):
    if isinstance(value, str):
        return '"' + value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return '{' + ','.join(lua(x) for x in value) + '}'
    if isinstance(value, dict):
        return '{' + ','.join('[' + lua(k) + ']=' + lua(v) for k, v in value.items()) + '}'
    raise TypeError(type(value))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, help='Saved rendered HTML; avoids any network request')
    parser.add_argument('--craft', default='Cooking', choices=['Cooking','Alchemy','Bonecraft','Leathercraft','Clothcraft','Goldsmithing','Smithing','Woodworking'])
    parser.add_argument('--url', help='Actual source URL (also recorded for saved HTML)')
    args = parser.parse_args()
    preferred='https://www.bg-wiki.com/ffxi/'+args.craft
    args.url=args.url or preferred
    raw = args.html.read_bytes() if args.html else urlopen(Request(args.url, headers={'User-Agent': 'CookBook recipe importer/0.1'}), timeout=30).read()
    recipes, candidates = parse(raw,args.craft)
    data = {'source': args.url, 'preferred_source': preferred,
            'retrieved_at': datetime.now(timezone.utc).isoformat(),
            'source_sha256': hashlib.sha256(raw).hexdigest(),
            'candidate_rows': candidates, 'recipe_count': len(recipes), 'recipes': recipes}
    output = ROOT / 'data'
    output.mkdir(exist_ok=True)
    # Parse and serialize everything before touching the last known good files.
    stem=args.craft.lower()
    serialized = {stem+'.json': json.dumps(data, ensure_ascii=False, indent=2) + '\n',
                  stem+'.lua': '-- Generated by tools/import_cooking.py; see corresponding JSON for provenance.\nreturn ' + lua(data) + '\n'}
    for name, content in serialized.items():
        temporary = output / (name + '.tmp')
        temporary.write_text(content, encoding='utf-8')
        temporary.replace(output / name)
    print(f'Imported {len(recipes)} recipes from {candidates} rows; source: {args.url}')

if __name__ == '__main__':
    main()
