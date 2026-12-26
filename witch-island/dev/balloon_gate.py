"""Scope the old east wall to the balloon boarding road, preserving the timed gate."""
from pad import n,unpack,pack,replace
import io,zlib
from collections import defaultdict,Counter

changes=defaultdict(dict)
def edit(x,y,z,target):
    changes[x//16,z//16].setdefault(y//16,{})[y%16*256+z%16*16+x%16]=target

for x in range(106,109):
    for z in range(-152,44):
        for y in range(124,143):
            if not (-44<=z<=-39 and y<=128):
                edit(x,y,z,'air')
# Leave the front opening in its current state, including in an active game.
for x in range(106,135):
    for z in range(-45,-37):
        for y in range(124,130):
            if y==129 or z in (-45,-38) or x==134:
                edit(x,y,z,'barrier')
        if x>=131:edit(x,123,z,'barrier')

def patch(xz,sections,key):
    counts=Counter()
    for sec in sections:
        updates=changes[xz].get(int(sec['Y']))
        if not updates:continue
        states=sec[key]
        pal=states['palette']
        bits=max(4,(len(pal)-1).bit_length())
        ids=unpack(states['data'],bits,4096) if len(pal)>1 else [0]*4096
        edited=False
        for i,target in updates.items():
            old=str(pal[ids[i]]['Name'])
            if old!=('minecraft:air' if target=='barrier' else 'minecraft:barrier'):continue
            state=n.Compound(Name=n.String('minecraft:'+target))
            if state not in pal:pal.append(state)
            ids[i]=pal.index(state)
            edited=True
            counts[target]+=1
        if edited:states['data']=pack(ids,max(4,(len(pal)-1).bit_length()))
    return counts

def install(root,template=False):
    counts=Counter()
    for rz in (-1,0):
        f=root/'region'/f'r.0.{rz}.mca'
        raw=bytearray(f.read_bytes())
        for x,z in changes:
            if z//32!=rz:continue
            idx=4*(x+32*(z%32))
            offset=int.from_bytes(raw[idx:idx+3],'big')*4096
            assert offset and raw[offset+4]==2
            ch=n.File.parse(io.BytesIO(zlib.decompress(raw[offset+5:offset+4096*raw[idx+3]])))
            assert (ch['xPos'],ch['zPos'])==(x,z)
            edits=patch((x,z),ch['sections'],'block_states')
            if not edits:continue
            counts.update(edits)
            # Let the game recompute heights and skylight for the reopened columns.
            ch.pop('Heightmaps',None)
            ch.pop('isLightOn',None)
            replace(raw,idx,ch)
        if counts:f.write_bytes(raw)
    print(root,counts)
    if template:
        f=root/'wi-start.nbt'
        doc=n.load(f)
        base=Counter()
        for ch in doc['chunks']:
            xz=int(ch['x']),int(ch['z'])
            if xz in changes:base.update(patch(xz,ch['sections'],'states'))
        assert base==counts,(base,counts)
        if base:doc.save(f,gzipped=True)
