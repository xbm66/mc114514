from pathlib import Path
import sys
sys.path.insert(0,"dev/nbtdeps")
import nbtlib as n
import sys,io,zlib,collections
def chunks(r):
 for p in sorted(r.rglob('*.mca')):
  if p.parent.name not in ('region','entities'):continue
  raw=p.read_bytes()
  for idx in range(0,4096,4):
   off=int.from_bytes(raw[idx:idx+3],'big')*4096
   if not off:continue
   size=int.from_bytes(raw[off:off+4],'big')
   assert raw[off+4]==2
   data=zlib.decompress(raw[off+5:off+4+size])
   yield p,idx,data
def read(data):return n.File.parse(io.BytesIO(data))
if __name__=='__main__':
 r=Path(sys.argv[1])
 b=n.load(r/'data/scoreboard.dat')['data']
 print('objectives',len(b['Objectives']),str(b['Objectives'][:2])[:420],len(b['PlayerScores']))
 print('data',[p.name for p in (r/'data').iterdir()])
 cnt=collections.Counter()
 for p,idx,data in chunks(r):
  cnt[p.parent.name]+=1
  if not any(t in data for t in (b'command_block',b'run_command',b'Command',b'barrel',b'chest',b'lectern',b'written_book')):continue
  ch=read(data)
  for e in ch.get('block_entities',ch.get('Entities',[])):
   id=str(e['id'])[10:]
   pos=tuple(int(e[k]) for k in 'xyz') if 'x' in e else tuple(map(float,e['Pos']))
   if 'command_block' in id or 'Command' in e:
    print(p.parent.parent.name,pos,'A'+str(int(e.get('auto',0))),'P'+str(int(e.get('powered',0))),str(e.get('Command','')))
    cnt['cmd']+=1
   elif 'run_command' in str(e):print('click',pos,str(e)[:190])
   if id in ('barrel','chest','trapped_chest','lectern'):
    cnt[id]+=1
    if e.get('Items') or 'Book' in e or 'LootTable' in e:cnt[id+' full']+=1
 print(cnt)
