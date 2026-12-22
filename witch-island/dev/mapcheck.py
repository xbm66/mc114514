import sys,io,zlib,functools,collections
from pathlib import Path
sys.path.insert(0,'dev/nbtdeps')
import nbtlib as n
r=next(Path('dev/rar-v4').iterdir())
@functools.lru_cache(300)
def chunk(cx,cz):
 f=r/'region'/f'r.{cx//32}.{cz//32}.mca'
 with f.open('rb') as t:
  t.seek(4*(cx%32+32*(cz%32)));off=int.from_bytes(t.read(3),'big')
  if not off:return {}
  t.seek(4096*off);size=int.from_bytes(t.read(4),'big');kind=t.read(1)
  return n.File.parse(io.BytesIO(zlib.decompress(t.read(size-1))))
def block(x,y,z):
 for sec in chunk(x//16,z//16).get('sections',[]):
  if sec['Y']!=y//16: continue
  b=sec['block_states'];pal=b['palette'];i=(y%16)*256+(z%16)*16+x%16
  bits=max(4,(len(pal)-1).bit_length());n=64//bits
  return str(pal[0 if len(pal)==1 else (int(b['data'][i//n])>>(i%n*bits))%2**bits]['Name'])[10:]
 return 'air'
if __name__=='__main__':
 for x,z in [(-43,146),(0,-22),(34,-26)]:
  print(x,z,[(y,block(x,y,z)) for y in range(99,145) if block(x,y,z)!='air'][-13:])
 beds=[];counts=collections.Counter()
 for a in range(-5,5):
  for b in range(-6,5):
   for e in chunk(a,b).get('block_entities',[]):
    x,y,z=map(int,[e['x'],e['y'],e['z']]);kind=e['id'][10:];counts[kind]+=1
    if kind=='bed':beds.append((x,y,z))
    if 'command_block' in kind: print('cmd',x,y,z,str(e.get('Command',''))[:65])
    if 'sign' in kind and y<118: print(x,y,z,''.join(str(t.get('text','')) if isinstance(t,dict) else str(t) for t in e['front_text']['messages'])[:24])
 print(counts);print(beds[:80])