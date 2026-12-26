# Transplant construction only. Never use the editor's level, players or scoreboard.
from audit_final import chunks,read,n,Path
from pad import replace
import mapcheck
def install(dst):
    src=Path('dev/editor-backup-135')
    assert dst.name.endswith('0.16.0-alpha5') and src.is_dir()
    mapcheck.r=src
    mapcheck.chunk.cache_clear()
    buffers={}
    for x in range(-3,3):
        for z in range(-5,2):
            c=mapcheck.chunk(x,z)
            assert c['Status']=='minecraft:full'
            path=dst/'region'/f'r.{x//32}.{z//32}.mca'
            if path not in buffers:buffers[path]=bytearray(path.read_bytes())
            i=4*(x%32+32*(z%32))
            for e in c['block_entities']:
                if tuple(int(e[k]) for k in 'xyz')==(28,162,-41):
                    charge=e['Items'][0]
                    assert e['id']=='minecraft:barrel' and charge['id']=='minecraft:wind_charge' and charge['Slot']==0
                    e['lock']=n.parse_nbt('{items:"minecraft:barrier"}')
                    cpt=charge['components']
                    cpt['minecraft:custom_data']=n.parse_nbt('{wi_gust:1b}')
                    cpt['minecraft:use_cooldown']=n.parse_nbt('{seconds:5.0f,cooldown_group:"wi:gust"}')
                    cpt['minecraft:max_stack_size']=n.Int(1)
                    cpt['minecraft:lore']=n.List[n.String]([n.String('漂浮专属 · 无限使用 · 冷却 5 秒')])
                if tuple(int(e[k]) for k in 'xyz')==(-20,122,-15):
                    eye=e['Items'][0]
                    assert eye['id']=='minecraft:ender_eye'
                    eye['components']['minecraft:custom_data']=n.parse_nbt('{wi_eye:1b}')
                    eye['components']['minecraft:item_model']=n.String('wi:iris')
            replace(buffers[path],i,c)
    # Keep placed decorations, omit loose items and projectiles. Retain original animals.
    placed={'minecraft:painting','minecraft:item_frame','minecraft:glow_item_frame','minecraft:armor_stand'}
    scene={}
    for p,i,b in chunks(src/'entities'):
        scene[p.name,i]=[e for e in read(b)['Entities'] if e['id'] in placed]
    for p,i,b in chunks(dst/'entities'):
        c=read(b)
        if (p.name,i) not in scene:continue
        actors=c['Entities']
        new=scene[p.name,i]
        if {tuple(e['UUID']) for e in actors if e['id'] in placed}=={tuple(e['UUID']) for e in new}:continue
        c['Entities']=n.List[n.Compound]([e for e in actors if e['id'] not in placed]+new)
        if p not in buffers:buffers[p]=bytearray(p.read_bytes())
        replace(buffers[p],i,c)
    for path,buf in buffers.items():path.write_bytes(buf)
    mapcheck.chunk.cache_clear()
