"""Compare the final layout to the unpacked author map without opening either world."""
from audit_final import chunks,read,n
from clean_final import mute,protected,reserves,seal,decorate,fix_frame,rewrite_recipe
from pathlib import Path
import collections,hashlib,pad
def inventory(root):
    result={}
    commands={}
    displays=collections.Counter()
    for p,i,raw in chunks(root):
        if p.parent.name=='entities':
            for e in read(raw).get('Entities',[]):
                if e['id']=='minecraft:marker' and set(e.get('Tags',[])) & {'wi.test','wi.memory'}:
                    assert root.name=='rar-final'
                    continue
                if root==src:fix_frame(e);pad.animal(e)
                displays[e.snbt()]+=1
        elif b'block_entities' in raw and any(k in raw for k in (b'Command',b'Items',b'Book',b'minecraft:barrel',b'minecraft:chest',b'minecraft:sign')):
            for e in read(raw).get('block_entities',[]):
                xyz=tuple(int(e[k]) for k in 'xyz')
                if root==src:decorate(e);rewrite_recipe(e)
                if root==dst and p.parent.parent==root and xyz in (set(protected)|reserves):
                    assert e.pop('lock')==seal
                if 'Command' in e:commands[xyz]=str(e['Command'])
                else:result[str(p.parent.parent.relative_to(root)),xyz]=e.snbt()
    return result,commands,displays
src=Path('dev/rar-final')
dst=Path('dev/魔女岛 · 任务大厅 0.16.0-alpha5')
template=n.load(dst/'wi-start.nbt')
assert template['format']==1 and len(template['chunks'])==676
assert sum(len(c.get('actors',[])) for c in template['chunks'])==390
assert all(len(c['sections'])==8 for c in template['chunks'])
assert all(80<=e['y']<=207 for c in template['chunks'] for e in c['tiles'])
a,b,c=inventory(src)
x,y,z=inventory(dst)
c[pad.goat['Entities'][0].snbt()]+=1
import mapcheck
studio=Path('dev/editor-backup-135')
mapcheck.r=studio
inside=lambda k:k[0]=='.' and -3<=k[1][0]//16<3 and -5<=k[1][2]//16<2
assert {k:v for k,v in a.items() if not inside(k)}=={k:v for k,v in x.items() if not inside(k)}
for cx in range(-3,3):
    for cz in range(-5,2):
        scene=mapcheck.chunk(cx,cz)
        edited=next(j for j in template['chunks'] if j['x']==cx and j['z']==cz)
        assert [s['block_states'].snbt() for s in scene['sections'] if 5<=s['Y']<=12]==[s['states'].snbt() for s in edited['sections']]
        for tile in edited['tiles']:
            if tuple(int(tile[k]) for k in 'xyz')==(28,162,-41):
                assert tile.pop('lock')==seal
                cpt=tile['Items'][0]['components']
                assert cpt.pop('minecraft:custom_data')['wi_gust']==1 and cpt.pop('minecraft:use_cooldown')['seconds']==5
                assert cpt.pop('minecraft:max_stack_size')==1 and cpt.pop('minecraft:lore')
            if tuple(int(tile[k]) for k in 'xyz')==(-20,122,-15):
                item=tile['Items'][0]['components']
                assert item.pop('minecraft:custom_data')['wi_eye']==1 and item.pop('minecraft:item_model')=='wi:iris'
        assert scene['block_entities'].snbt()==edited['tiles'].snbt()
mapcheck.chunk.cache_clear()
rules=n.load(dst/'level.dat')['Data']['game_rules']
assert not rules['minecraft:locator_bar']
assert rules['minecraft:fire_damage'] and not rules['minecraft:natural_health_regeneration']
def by_id(counts):
    return {tuple(e['UUID']):e for e in map(n.parse_nbt,counts)}
removed,added=by_id(c-z),by_id(z-c)
assert sorted(e['id'] for k,e in removed.items() if k not in added)==['minecraft:armor_stand']*3+['minecraft:item_frame']*2
assert [e['id'] for k,e in added.items() if k not in removed]==['minecraft:painting']
author={tuple(e['UUID']):e.snbt() for p,i,raw in chunks(studio/'entities') for e in read(raw)['Entities']}
assert all(author[k]==e.snbt() for k,e in added.items())
print('verified studio terrain, containers, painting and health rules')
assert sum(v for k,v in z.items() if 'wi.balloon_pig' in k)==1
assert sum(v for k,v in z.items() if 'wi.pad_goat' in k)==1
import mapcheck
mapcheck.r=dst
assert all(mapcheck.block(*k)==state['Name'][10:] for k,state in pad.blocks.items())
assert all(mapcheck.block(143,122,z)=='air' for z in (-145,-146))
assert all(mapcheck.block(x,123,-146)!='air' for x in range(121,139))
assert all(mapcheck.block(x,y,-146)=='air' for x in range(121,131) for y in (124,125))
assert all(mapcheck.block(x,y,z) not in ('glass','light_gray_stained_glass') for x in range(131,148) for y in range(123,136) for z in range(-154,-136))
assert all(mapcheck.block(131,123,z)=='grass_block' for z in range(-154,-136))
assert mapcheck.block(-75,125,76)=='chiseled_tuff_bricks' and mapcheck.block(-75,124,77)=='iron_door'
assert mapcheck.block(-74,125,76)=='air'
print('verified open pad, grass, animal tags and ship entrance')
lift={(-66,117,-108):'/tp @a -41 108 -140',(-54,117,-113):'/tp @a -36 108 -140',(-35,109,-163):'tp @a -55 116 -92',(-37,109,-172):'tp @a -62 116 -92'}
assert b.keys()==y.keys() and {k:v for k,v in b.items() if v!=y[k]}=={**mute,**lift}
assert all(y[k]==f'function wi:lift/step{i}' for i,k in enumerate(lift))
assert all(y[k]=='' for k in mute)
assert not (dst/'data/command_storage_wi.dat').exists()
assert not any(n.load(dst/'data/scoreboard.dat')['data'].values())
assert 'Player' not in n.load(dst/'level.dat')['Data']
assert not (dst/'playerdata').exists()
assert not any((dst/'datapacks').glob('*Trial*'))
assert all(p.read_bytes()==(dst/'data'/p.name).read_bytes() for p in (src/'data').glob('map_*.dat'))
print('matched after expected trophy, frame and lock changes',len(x),'entities',sum(z.values()),'commands',len(b),'muted',len(mute))
