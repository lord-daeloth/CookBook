"""Import CatsEyeXI synthesis tables from a locally saved BG Wiki page."""
import argparse
import copy
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
from import_cooking import lua, CRYSTALS

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://www.bg-wiki.com/ffxi/CatsEyeXI_Systems/Synthesis'
SECTIONS = {'Custom Materials', 'Custom Recipes (Food)', 'Custom Recipes (Equipment)',
            'Custom Recipes (Guild NMs)', 'Custom Recipes (Jug Pet)'}
CRAFT = r'(Cooking|Alchemy|Bonecraft|Leathercraft|Clothcraft|Goldsmithing|Smithing|Woodworking)\s+(\d+)'

def lines(cell):
    return [' '.join(line.split()) for line in cell.get_text().splitlines() if line.strip()]

def item(value):
    value = ' '.join(value.replace('*', '').split())
    match = re.fullmatch(r'(.+?)\s+x(\d+)', value)
    return {'name': match[1] if match else value, 'count': int(match[2]) if match else 1}

def parse(raw):
    soup = BeautifulSoup(raw, 'html.parser')
    for node in soup.select('.hidden, script, style'):
        node.decompose()
    for node in soup.find_all('br'):
        node.replace_with('\n')
    recipes, counts, excluded = [], {}, []
    for table in soup.find_all('table'):
        heading = table.find_previous(['h2', 'h3'])
        if not heading:
            continue
        section = heading.get_text(' ', strip=True).replace('[ edit ]', '').strip()
        # Saved MediaWiki headings include an edit control outside the headline.
        headline = heading.select_one('.mw-headline')
        if headline:
            section = headline.get_text(' ', strip=True)
        if section not in SECTIONS:
            continue
        counts.setdefault(section, 0)
        for row in table.find_all('tr'):
            cells = row.find_all('td', recursive=False)
            if not cells:
                continue
            if len(cells) != 4:
                raise ValueError(f'{section}: expected four cells')
            counts[section] += 1
            requirements = ' '.join(lines(cells[1]))
            if 'Desynthesis' in requirements:
                excluded.append({'section': section, 'reason': 'Desynthesis, not synthesis',
                                 'output': ' '.join(lines(cells[0]))})
                continue
            skills = dict((name, int(level)) for name, level in re.findall(CRAFT, requirements))
            if not skills or re.sub(CRAFT, '', requirements).strip():
                raise ValueError('Unrecognized skills: ' + requirements)
            outputs = []
            output_lines = lines(cells[0])
            for index, value in enumerate(output_lines):
                match = re.fullmatch(r'(NQ|HQ[123]):\s*(.+)', value)
                quality = match[1] if match else ('NQ' if index == 0 else 'HQ (listed)')
                outputs.append(dict(item(match[2] if match else value), quality=quality))
            ingredients = [item(value) for value in lines(cells[2])]
            notes = ' '.join(lines(cells[3]))
            if not outputs or len(ingredients) < 2:
                raise ValueError('Empty recipe')
            crystal = [i for i in ingredients if i['name'] in CRYSTALS]
            if len(crystal) != 1 or crystal[0]['count'] != 1:
                raise ValueError('Invalid crystal: ' + str(ingredients))
            craft, level = next(iter(skills.items()))
            base = dict(source_kind='CatsEyeXI custom', source=SOURCE, section=section,
                        craft=craft, skills=skills, level=level, level_label=str(level),
                        level_max=level, outputs=outputs, ingredients=ingredients,
                        requirements=requirements, notes=notes)
            variants = [base]
            for index, ingredient in enumerate(ingredients):
                alternatives = ingredient['name'].split(' or ')
                if ingredient['name'] == 'Strider Boots' and 'Trotter Boots can also be used' in notes:
                    alternatives.append('Trotter Boots')
                if ingredient['name'] == "Herald's Gaiters" and "Crier's Gaiters can also be used" in notes:
                    alternatives.append("Crier's Gaiters")
                if len(alternatives) > 1:
                    expanded = []
                    for recipe in variants:
                        for name in alternatives:
                            variant = copy.deepcopy(recipe)
                            variant['ingredients'][index]['name'] = name
                            variant['variant'] = name
                            expanded.append(variant)
                    variants = expanded
            for recipe in variants:
                if sum(i['count'] for i in recipe['ingredients']) > 9:
                    raise ValueError('Too many ingredient units: ' + str(recipe))
                if any(i['count'] < 1 or not i['name'] for i in recipe['ingredients']):
                    raise ValueError('Invalid ingredient')
                recipe['id'] = 'ce-' + hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()[:12]
                recipes.append(recipe)
    if set(counts) != SECTIONS or not recipes:
        raise ValueError('Missing custom recipe sections; existing data retained')
    return recipes, counts, excluded

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    args = parser.parse_args()
    raw = args.html.read_bytes()
    recipes, counts, excluded = parse(raw)
    data = dict(source=SOURCE, retrieved_at=datetime.now(timezone.utc).isoformat(),
                source_sha256=hashlib.sha256(raw).hexdigest(), section_rows=counts,
                excluded=excluded, recipe_count=len(recipes), recipes=recipes)
    serialized = {'catseye.json': json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                  'catseye.lua': '-- Generated by tools/import_catseye.py.\nreturn '+lua(data)+'\n'}
    for name, content in serialized.items():
        path = ROOT/'data'/name
        temporary = path.with_suffix(path.suffix+'.tmp')
        temporary.write_text(content, encoding='utf-8')
        temporary.replace(path)
    print(f'Imported {len(recipes)} variants from {sum(counts.values())} rows; excluded {len(excluded)} desynthesis row(s).')

if __name__ == '__main__':
    main()
