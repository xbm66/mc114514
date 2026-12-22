"""Read-only inventory of barrel block entities, including unnamed items and loot tables."""
import io,sys,zlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'nbtdeps'))
import nbtlib as n
def scan(root):
    barrels=[]
    count=regions=0
    for file in sorted(root.rglob('region/*.mca')):
        regions+=1
        with file.open('rb') as f:
            table=f.read(4096)
            for i in range(0,4096,4):
                offset=int.from_bytes(table[i:i+3],'big')
                if not offset:continue
                f.seek(4096*offset)
                size=int.from_bytes(f.read(4),'big')
                mode=f.read(1)[0]
                raw=f.read(size-1)
                if mode!=3:raw=zlib.decompress(raw,{1:31,2:15}[mode])
                count+=1
                if b'minecraft:barrel' not in raw:continue
                data=n.File.parse(io.BytesIO(raw))
                for e in data.get('block_entities',[]):
                    if e['id']=='minecraft:barrel':
                        barrels.append(dict(dim=str(file.parent.parent.relative_to(root)),**e.unpack()))
    return dict(regions=regions,chunks=count,barrels=sorted(barrels,key=lambda e:(e['dim'],e['y'],e['x'],e['z'])))
if __name__=='__main__':
    result=scan(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=lambda v:v.tolist()),encoding='utf8')
    print(result['regions'],result['chunks'],len(result['barrels']),sum(bool(e.get('Items')) for e in result['barrels']))
