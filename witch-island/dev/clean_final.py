"""Patch only the generated map. Keep every container, display, and puzzle circuit."""
from audit_final import chunks,read,n,io,zlib
# Two obsolete all-player intros, a repeating daylight override and two old
# cell-one lock buttons. Keep the original titles, puzzles and end-room teleports.
mute={
 (109,124,-42):'/tp @n -35.5 108 -10',
 (-46,107,7):'/time set day',
 (52,109,-14):'tp @a -36 111 -8',(-31,125,152):'tp @a 131 126 -41',
 (-46,108,3):'clone -44 107 7 -43 109 7 -31 108 -12 replace force',
 (-46,107,5):'clone -44 107 7 -43 109 7 -32 108 -11 replace force',
}
for x,y,z in [(40,109,-4),(-43,125,162)]:
 mute[x,y,z]='effect give @a minecraft:blindness 10 255 false'
 mute[x,y,z+2]='effect give @a minecraft:slowness 10 255'
from pathlib import Path
import runpy,pad
ingredients=runpy.run_path(str(Path(__file__).resolve().parents[1]/'ingredients.py'))
archive=(-15,125,-11)
protected={archive:('paper',1,'档案残片4')}
protected.update({src:(item,count,ingredients['supply_name']) for src,_,item,count,_ in ingredients['supplies']})
protected[(-20,125,-15)]=('disc_fragment_5',1,'唱片残片3')
reserves={(34,107,z) for z in [*range(-25,-18),-17]}
trophies={'雪莉的放大镜','艾玛的花头饰','希罗的钢笔','成就——云华的（）','1994年的树','阿能的。。。','成就——一箱土豆','你掉的是这个金斧头还是铁斧头','汉娜的衣服','成就——13号药剂','烧火棍','成就——简易长矛'}
def rewrite_recipe(e):
 if tuple(int(e[k]) for k in 'xyz')!=(-5,138,-63):return False
 book=e['Items'][0]['components']['minecraft:written_book_content']
 page=book['pages'][0]
 assert '基础配方' in page['raw'] and '毕业蛋糕' in page['raw']
 page['raw']=n.String(str(page['raw']).replace('十二人份的毕业蛋糕','毕业蛋糕'))
 book['title']['raw']=n.String('毕业蛋糕')
 return True
def decorate(e):
 pad.bucket(e)
 names=set()
 for item in e.get('Items',[]):
  c=item.get('components',{})
  text=c.get('minecraft:custom_name','')
  name=str(text.get('text','') if isinstance(text,dict) else text).removesuffix(' · 成就道具')
  if name in trophies:
   names.add(name)
   c['minecraft:custom_name']=n.Compound(text=n.String(name+' · 成就道具'),color=n.String('gold'),bold=n.Byte(1),italic=n.Byte(0))
   c['minecraft:enchantment_glint_override']=n.Byte(1)
 return names
def fix_frame(e):
 name=str(e.get('Item',{}).get('components',{}).get('minecraft:custom_name',''))
 if e['id'] in ('minecraft:item_frame','minecraft:glow_item_frame') and name.startswith(('唱片残片','档案残片')):
  e['Fixed']=n.Byte(1)
  return True
 return False
seal=n.Compound(items=n.String('minecraft:barrier'))
def patch(dst):
 sealed=set();awards=set();frames=0
 assert dst.name=='魔女岛 · 任务大厅 0.16.0-alpha5' and dst.parent.name=='dev'
 changes={};matched=set();removed=0
 for p,i,data in chunks(dst):
  if p.parent.parent!=dst or (b'minecraft:pig' not in data and b'Items' not in data and b'item_frame' not in data and b'Command' not in data and b'minecraft:marker' not in data and b'minecraft:barrel' not in data and b'minecraft:shulker_box' not in data):continue
  ch=read(data);updated=False
  for e in ch.get('block_entities',[]):
   pos=tuple(int(e[k]) for k in 'xyz')
   if rewrite_recipe(e):updated=True
   names=decorate(e)
   if names:awards.update(names);updated=True
   if pos in reserves:
    assert e['id']=='minecraft:shulker_box'
    e['lock']=seal;updated=True
   if pos in protected:
    item,count,name=protected[pos]
    assert e.get('lock',seal)==seal and e['id'] in ('minecraft:barrel','minecraft:shulker_box','minecraft:chest')
    assert any(i['id']=='minecraft:'+item and i['count']==count and i['components']['minecraft:custom_name']==name for i in e['Items']),pos
    e['lock']=seal
    sealed.add(pos);updated=True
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
   if pad.animal(e):updated=True
   if fix_frame(e):frames+=1;updated=True
   if e['id']=='minecraft:marker' and set(e.get('Tags',[])) & {'wi.test','wi.memory'}:
    del entities[k];removed+=1;updated=True
  if updated:
   out=io.BytesIO();ch.write(out)
   payload=b'\x02'+zlib.compress(out.getvalue(),9)
   changes.setdefault(p,[]).append((i,len(payload).to_bytes(4,'big')+payload))
 assert frames==9 and awards==trophies,(frames,awards)
 assert sealed==set(protected) and matched==set(mute)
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
