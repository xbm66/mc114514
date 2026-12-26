from pad import n,replace
import io,zlib
from pathlib import Path

def install(root):
    sites=[(-66,117,-108),(-54,117,-113),(-35,109,-163),(-37,109,-172)]
    f=root/'region'/'r.-1.-1.mca'
    data=bytearray(f.read_bytes())
    for i,(x,y,z) in enumerate(sites):
        idx=4*(x//16%32+32*(z//16%32))
        off=int.from_bytes(data[idx:idx+3],'big')*4096
        assert off and data[off+4]==2
        ch=n.File.parse(io.BytesIO(zlib.decompress(data[off+5:off+4096*data[idx+3]])))
        e,=[e for e in ch['block_entities'] if tuple(e[k] for k in 'xyz')==(x,y,z)]
        cmd=f'function wi:lift/step{i}'
        assert e['Command'].lstrip('/').startswith('tp @a ') or e['Command']==cmd
        e['Command']=n.String(cmd)
        replace(data,idx,ch)
    f.write_bytes(data)
if __name__=='__main__':
    import replay
    root=next(Path('dev').glob('*任务大厅*alpha5'))
    install(root)
    replay.snapshot(root)
