"""Audit local recipe snapshots against saved LSB SQL without executing SQL."""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from lupa.lua51 import LuaRuntime
from import_cooking import CRYSTALS, lua

ROOT = Path(__file__).resolve().parents[1]
CRAFTS = ['Woodworking','Smithing','Goldsmithing','Clothcraft','Leathercraft','Bonecraft','Alchemy','Cooking']

def norm(name):
    # Preserve +: an HQ ingredient is not its NQ counterpart.
    return re.sub(r'[^a-z0-9+?]', '', name.lower())

def read_lua(raw):
    lua = LuaRuntime()
    return lua.eval('function(s) local f=assert(loadstring(s));setfenv(f,{});return f() end')(raw.decode('utf-8-sig'))

def parse_synth(raw):
    rows = []
    for line in raw.decode('utf-8-sig').splitlines():
        if not line.startswith('INSERT INTO `synth_recipes` VALUES '):
            continue  # Disabled/commented recipes are intentionally excluded.
        values = next(csv.reader([line.split('VALUES (',1)[1].rsplit(');',1)[0]],quotechar="'",escapechar='\\'))
        if len(values)!=31:
            raise ValueError('Unexpected recipe schema')
        numbers = list(map(int,values[:29]))
        ids = [x for x in numbers[13:21] if x]
        if ids != sorted(ids):
            raise ValueError('LSB no longer guarantees ascending ingredient IDs')
        rows.append(dict(id=numbers[0],desynth=numbers[1],skills=dict(zip(CRAFTS,numbers[3:11])),
                         crystal=numbers[11],ingredients=ids,output=numbers[21],count=numbers[25],name=values[29]))
    if not rows:
        raise ValueError('No LSB recipes')
    return rows

def name_index(item_raw, resource_raw, used_ids=None):
    names = defaultdict(set)
    def add(name, id):
        if used_ids is not None and id not in used_ids:return
        if name and name not in ('.',''):
            names[norm(name)].add(id)
            # Resource long names explicitly identify both the unit and item.
            expanded=name.replace('_',' ')
            bare=re.sub(r'^(?:bag|sack|piece|length|square|spool|bolt|bottle|flask|jar|pot|clump|handful|chunk|vial|sprig|pinch|sheet|tube|strip|pair|set|cluster|bundle|bunch|box|slice|loaf|stick|cup|bowl|plate|serving|bottle|can|roll) of ', '', expanded, flags=re.I)
            names[norm(bare)].add(id)
    # Only the first two quoted name columns are needed. No SQL is evaluated.
    pattern = r"INSERT INTO `item_basic` VALUES\s*\((\d+),\d+,'((?:\\.|[^'])*)','((?:\\.|[^'])*)'"
    for m in re.finditer(pattern,item_raw.decode('utf-8-sig')):
        for name in m.group(2,3):add(name.replace("\\'", "'"),int(m[1]))
    resources = read_lua(resource_raw)
    if isinstance(resources,tuple):resources=resources[0]
    for id,item in resources.items():
        add(item['en'],id);add(item['enl'],id)
    return names

def audit(recipes, rows, names, old_orders):
    index = defaultdict(list)
    for row in rows:
        if not row['desynth']:
            index[(row['crystal'],tuple(row['ingredients']),row['output'])].append(row)
    used_ids={id for r in rows for id in [r['output'],r['crystal']]+r['ingredients']}
    def resolve(name):
        candidates=names.get(norm(name),set())
        used=candidates & used_ids
        return used if len(candidates)>1 and len(used)==1 else candidates
    records = []
    for recipe in recipes:
        record = dict(id=recipe['id'],craft=recipe['craft'],level=recipe['level'],
                      output=recipe['outputs'][0]['name'],source_kind=recipe.get('source_kind','Standard'))
        ids, crystals, unresolved = [], [], []
        for ing in recipe['ingredients']:
            matches = resolve(ing['name'])
            if len(matches)!=1:
                unresolved.append(ing['name']);continue
            id = next(iter(matches))
            if ing['name'] in CRYSTALS:crystals.extend([id]*ing['count'])
            else:ids.extend([id]*ing['count'])
        output = resolve(recipe['outputs'][0]['name'])
        if len(output)!=1:unresolved.append('Output: '+recipe['outputs'][0]['name'])
        record['unresolved_names'] = unresolved
        if unresolved:
            record['status']='unresolved names'
        elif len(crystals)!=1 or not 1<=len(ids)<=8:
            record['status']='invalid ingredient count'
        else:
            record['wiki_ids']=ids
            record['ordered_ids']=sorted(ids)
            previous = old_orders.get(recipe['id'])
            old = [ids[i-1] for i in previous] if previous else ids
            record['previous_packet_order_changed']=old!=sorted(ids)
            record['crystal_id']=crystals[0]
            record['output_id']=next(iter(output))
            candidates=index.get((crystals[0],tuple(sorted(ids)),next(iter(output))),[])
            candidates=[r for r in candidates if r['skills'][recipe['craft']]>0]
            record['lsb_recipe_ids']=[r['id'] for r in candidates]
            record['status']='exact ingredient match' if candidates else 'no exact LSB recipe'
            if candidates:
                record['lsb_levels']=sorted({r['skills'][recipe['craft']] for r in candidates})
                record['lsb_yields']=sorted({r['count'] for r in candidates})
        records.append(record)
    return records

def runtime_aliases(recipes, records, names, resource_raw):
    resources=read_lua(resource_raw)
    if isinstance(resources,tuple):resources=resources[0]
    verified={r['id'] for r in records if r['status']=='exact ingredient match'}
    proposals=defaultdict(set)
    evidence={}
    def key(s):return ' '.join(s.lower().split())
    for recipe in recipes:
        if recipe['id'] not in verified:continue
        for ing in recipe['ingredients']:
            ids=names.get(norm(ing['name']),set())
            # Do not infer aliases where multiple physical items share a name.
            if len(ids)!=1:continue
            id=next(iter(ids));resource=resources[id]
            if resource is None:continue
            canonical=key(resource['en'])
            for name in [ing['name'],resource['en'],resource['enl']]:
                if not name:continue
                proposals[key(name)].add(canonical)
                evidence[key(name)]=id
    aliases={name:next(iter(values)) for name,values in proposals.items() if len(values)==1 and name!=next(iter(values))}
    return aliases,{name:evidence[name] for name in aliases}

def report(data):
    records=data['recipes']
    changed=sum(r.get('previous_packet_order_changed',False) for r in records)
    confirmed=sum(r.get('previous_packet_order_changed',False) and r['status']=='exact ingredient match' for r in records)
    lsb=data['revisions']['LandSandBoat/server']
    windower=data['revisions']['Windower/Resources']
    lines=['# LSB ingredient-order audit — CookBook 0.9.0','',
           f'Audited all {len(records):,} catalog entries against {data["lsb_rows"]:,} active LSB recipe rows.',
           'Commented-out/disabled SQL recipes and desynthesis are not treated as active synthesis references.', '',
           f'- [LSB recipe snapshot](https://github.com/LandSandBoat/server/blob/{lsb}/sql/synth_recipes.sql)',
           f'- [LSB item names](https://github.com/LandSandBoat/server/blob/{lsb}/sql/item_basic.sql)',
           f'- [Windower item names and IDs](https://github.com/Windower/Resources/blob/{windower}/resources_data/items.lua)', '',
           '## Result','',
           'LSB enforces ascending nonzero ingredient IDs in its recipe table. The runtime now sorts resolved item IDs with their inventory slots before computing the checksum. This replaces dependence on per-recipe wiki/Windower order overrides, including for alternate and custom recipes.', '',
           f'{changed} resolved catalog entries had a different outgoing order in 0.8.4; {confirmed} of those have an exact active LSB ingredient/output match. The other changed entries follow the same packet-order rule but are not claimed as server-verified recipes.', '',
           '| Catalog | Exact ingredients/output | No exact LSB recipe | Unresolved/ambiguous names | Invalid ingredient count |',
           '| --- | ---: | ---: | ---: | ---: |']
    for kind,counts in data['summary'].items():
        lines.append('| '+kind+' | '+' | '.join(str(counts.get(k,0)) for k in ['exact ingredient match','no exact LSB recipe','unresolved names','invalid ingredient count'])+' |')
    lines += ['',f'{len(data["runtime_aliases"]):,} explicit name aliases are generated from unambiguous item-resource identities used by exactly matched recipes. These include long resource names as well as wiki/client abbreviations; this is not a count of distinct broken recipes. Canonicalization is shared by inventory counts, gathering and crafting.', '',
              'An exact match here means craft participation, crystal, NQ output ID and the entire ingredient-ID multiset, including quantities. It does not certify CatsEye server availability, skill caps, key items, HQ results or output quantities. LSB cap/yield values are retained in the JSON for comparison; no wiki recipe quantities or caps were overwritten.', '',
              '## Entries still lacking an exact active LSB match','',
              'These remain browsable. Their packets use the general order rule, but missing or ambiguous runtime items still block crafting. Custom CatsEye materials cannot generally be validated against upstream LSB. Nagan remains blocked for listing nine non-crystal ingredient units.', '',
              '| Source | Craft | Level | Item | Status / unresolved names |',
              '| --- | --- | ---: | --- | --- |']
    for r in records:
        if r['status']=='exact ingredient match':continue
        detail=r['status']
        if r['unresolved_names']:detail+=': '+', '.join(r['unresolved_names'])
        lines.append(f'| {r["source_kind"]} | {r["craft"]} | {r["level"]} | {r["output"]} | {detail} |')
    lines += ['', '## Reproduction','',
              'Save the three pinned upstream files under `sources/lsb-synth_recipes.sql`, `sources/lsb-item_basic.sql`, and `sources/windower-items.lua`. Save the two repository commit IDs in `sources/order-audit-revisions.json`. Run `python tools/audit_lsb_orders.py`. All input hashes, per-recipe outcomes and alias item IDs are in `data/lsb_order_audit.json`. Downloads stay ignored; the audit never executes SQL.', '',
              'The old `data/craft_order.lua` is retained only as the frozen 0.8.4 comparison baseline, not loaded or shipped by the addon. Do not regenerate it when reproducing this comparison.', '']
    return '\n'.join(lines)

def main():
    sources={name:(ROOT/'sources'/name).read_bytes() for name in ['lsb-synth_recipes.sql','lsb-item_basic.sql','windower-items.lua']}
    recipes=[]
    for stem in [c.lower() for c in CRAFTS]+['catseye']:
        recipes.extend(json.loads((ROOT/'data'/f'{stem}.json').read_text(encoding='utf-8'))['recipes'])
    old = read_lua((ROOT/'data/craft_order.lua').read_bytes())
    orders={id:list(order.values()) for id,order in old.items()}
    rows=parse_synth(sources['lsb-synth_recipes.sql'])
    names=name_index(sources['lsb-item_basic.sql'],sources['windower-items.lua'])
    records=audit(recipes,rows,names,orders)
    aliases,alias_ids=runtime_aliases(recipes,records,names,sources['windower-items.lua'])
    summary={kind:dict(Counter(r['status'] for r in records if r['source_kind']==kind)) for kind in ['Standard','CatsEyeXI custom']}
    data=dict(audited_at=datetime.now(timezone.utc).isoformat(),
              sources={name:hashlib.sha256(raw).hexdigest() for name,raw in sources.items()},
              revisions=json.loads((ROOT/'sources/order-audit-revisions.json').read_text()),
              lsb_rows=len(rows),summary=summary,runtime_aliases=aliases,alias_item_ids=alias_ids,recipes=records)
    (ROOT/'data/lsb_order_audit.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    (ROOT/'data/LSB_ORDER_AUDIT.md').write_text(report(data),encoding='utf-8')
    (ROOT/'data/item_aliases.lua').write_text('-- Generated by tools/audit_lsb_orders.py; provenance in data/lsb_order_audit.json.\nreturn '+lua(aliases)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
    print('Previously incorrect orders:',sum(r.get('previous_packet_order_changed',False) for r in records))
    print('Verified runtime name aliases:',len(aliases))
    print('Full unresolved list: data/LSB_ORDER_AUDIT.md')

if __name__=='__main__':main()
