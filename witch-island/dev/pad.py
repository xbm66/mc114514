"""Import only the chosen blocks, animal and trophy from the December 23 map."""
from pathlib import Path
import io,json,zlib
from audit_final import n

data=json.loads(Path(__file__).with_name('pad.json').read_text('utf8'))
pig_id=(-860024431,1716473833,-1325638972,313803361)
goat=n.parse_nbt(data['goat'])
blocks={tuple(p):n.parse_nbt(state) for state,points in data['states'].items() for p in points}
assert len(blocks)==1471 and all('command_block' not in b['Name'] for b in blocks.values())

# Keep the aircraft glazing, remove only the outer shell and replace its footing.
grass=next(v for v in blocks.values() if v['Name']=='minecraft:grass_block')
for xyz,state in list(blocks.items()):
    if state['Name'] in ('minecraft:glass','minecraft:light_gray_stained_glass'):
        if xyz[1]==123:blocks[xyz]=grass
        else:del blocks[xyz]
assert len(blocks)==507

def animal(e):
    if e['id']!='minecraft:pig' or tuple(e['UUID'])!=pig_id:return False
    e['CustomName']=goat['Entities'][0]['CustomName']
    e.setdefault('Tags',n.List[n.String]())
    if 'wi.balloon_pig' not in e['Tags']:e['Tags'].append(n.String('wi.balloon_pig'))
    return True

def bucket(e):
    if tuple(int(e[k]) for k in 'xyz')!=(-33,108,-54):return
    assert len(e['Items'])==1 and e['Items'][0]['Slot']==13
    e['Items'][0]=n.parse_nbt(data['bucket'])

def unpack(words,bits,size):
    per=64//bits
    return [(int(words[i//per])>>((i%per)*bits))&((1<<bits)-1) for i in range(size)]

def pack(ids,bits):
    per=64//bits
    words=[0]*((len(ids)+per-1)//per)
    for i,value in enumerate(ids):words[i//per]|=value<<((i%per)*bits)
    return n.LongArray([x if x<2**63 else x-2**64 for x in words])

def replace(buf,i,chunk):
    out=io.BytesIO()
    chunk.write(out)
    body=b'\x02'+zlib.compress(out.getvalue(),9)
    raw=len(body).to_bytes(4,'big')+body
    pages=(len(raw)+4095)//4096
    at=int.from_bytes(buf[i:i+3],'big')*4096
    if pages>buf[i+3]:
        at=len(buf)
        assert not at%4096
        buf[i:i+4]=(at//4096).to_bytes(3,'big')+bytes([pages])
    buf[at:at+pages*4096]=raw.ljust(pages*4096,b'\0')

def install(dst):
    assert dst.parent.name=='dev' and dst.name=='魔女岛 · 任务大厅 0.16.0-alpha5'
    p=dst/'region/r.0.-1.mca'
    buf=bytearray(p.read_bytes())
    for cx in (8,9):
        for cz in (-10,-9):
            idx=4*(cx+32*(cz%32))
            at=int.from_bytes(buf[idx:idx+3],'big')*4096
            assert at and buf[at+4]==2
            ch=n.File.parse(io.BytesIO(zlib.decompress(buf[at+5:at+4096*buf[idx+3]])))
            heights={}
            for sec in ch['sections']:
                if sec['Y'] not in (7,8):continue
                bs=sec['block_states']
                pal=bs['palette']
                ids=unpack(bs['data'],max(4,(len(pal)-1).bit_length()),4096) if len(pal)>1 else [0]*4096
                for (x,y,z),state in blocks.items():
                    if (x//16,y//16,z//16)!=(cx,sec['Y'],cz):continue
                    col=z%16*16+x%16
                    heights[col]=max(heights.get(col,0),y+65)
                    j=y%16*256+col
                    assert pal[ids[j]]['Name']=='minecraft:air' or pal[ids[j]]==state,(x,y,z)
                    if state not in pal:pal.append(state)
                    ids[j]=pal.index(state)
                bs['data']=pack(ids,max(4,(len(pal)-1).bit_length()))
            for key,words in ch['Heightmaps'].items():
                vals=unpack(words,9,256)
                for i,h in heights.items():vals[i]=max(vals[i],h)
                ch['Heightmaps'][key]=pack(vals,9)
            ch.pop('isLightOn',None)
            replace(buf,idx,ch)
    p.write_bytes(buf)
    p=dst/'entities/r.0.-1.mca'
    buf=bytearray(p.read_bytes())
    idx=4*(8+32*(-10%32))
    if buf[idx+3]:
        at=int.from_bytes(buf[idx:idx+3],'big')*4096
        old=n.File.parse(io.BytesIO(zlib.decompress(buf[at+5:at+4096*buf[idx+3]])))
        assert old.snbt()==goat.snbt()
    else:
        replace(buf,idx,n.File(goat))
        p.write_bytes(buf)
