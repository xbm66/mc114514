"""Patch only the generated map. Keep every container, display, and puzzle circuit."""
from audit_final import chunks,read,n,io,zlib
# Two obsolete all-player intros, a repeating daylight override and two old
# cell-one lock buttons. Keep the original titles, puzzles and end-room teleports.
mute={
 (-46,107,7):'/time set day',
 (52,109,-14):'tp @a -36 111 -8',(-31,125,152):'tp @a 131 126 -41',
 (-46,108,3):'clone -44 107 7 -43 109 7 -31 108 -12 replace force',
 (-46,107,5):'clone -44 107 7 -43 109 7 -32 108 -11 replace force',
}
for x,y,z in [(40,109,-4),(-43,125,162)]:
 mute[x,y,z]='effect give @a minecraft:blindness 10 255 false'
 mute[x,y,z+2]='effect give @a minecraft:slowness 10 255'
def patch(dst):
 assert dst.name=='魔女岛 · 任务大厅 0.10.1' and dst.parent.name=='dev'
 changes={};matched=set();removed=0
 for p,i,data in chunks(dst):
  if p.parent.parent!=dst or (b'Command' not in data and b'minecraft:marker' not in data):continue
  ch=read(data);updated=False
  for e in ch.get('block_entities',[]):
   if e.get('id')!='minecraft:command_block':continue
   pos=tuple(int(e[k]) for k in 'xyz')
   if pos not in mute:continue
   assert e['Command'] in ('',mute[pos]),(pos,e['Command'])
   matched.add(pos)
   if not e['Command']:continue
   e['Command']=n.String('');e['auto']=n.Byte(0);e['SuccessCount']=n.Int(0)
   e.pop('LastOutput',None);updated=True
  entities=ch.get('Entities',[])
  for k in reversed(range(len(entities))):
   e=entities[k]
   if e['id']=='minecraft:marker' and set(e.get('Tags',[])) & {'wi.test','wi.memory'}:
    del entities[k];removed+=1;updated=True
  if updated:
   out=io.BytesIO();ch.write(out)
   payload=b'\x02'+zlib.compress(out.getvalue(),9)
   changes.setdefault(p,[]).append((i,len(payload).to_bytes(4,'big')+payload))
 assert matched==set(mute)
 for p,items in changes.items():
  buf=bytearray(p.read_bytes())
  for i,chunk in items:
   off=int.from_bytes(buf[i:i+3],'big')*4096
   slots=buf[i+3]
   if len(chunk)>slots*4096:
    off=len(buf);assert off%4096==0
    slots=(len(chunk)+4095)//4096
    buf[i:i+4]=(off//4096).to_bytes(3,'big')+bytes([slots])
   buf[off:off+slots*4096]=chunk.ljust(slots*4096,b'\x00')
  p.write_bytes(buf)
 print('verified command sites',len(matched),'removed trial markers',removed)
