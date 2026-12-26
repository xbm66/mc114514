from audit_final import *
import numpy as np,json
R=Path('dev/compare1223')
A=Path('dev/rar-final')
def index(root):
 return {(str(p.relative_to(root)),i):d for p,i,d in chunks(root)}
a=index(A);b=index(R)
print(len(a),len(b),len(b.keys()-a.keys()),len(a.keys()-b.keys()),sum(v!=b.get(k) for k,v in a.items()),flush=True)
def norm(x):
 if isinstance(x,dict):return {k:norm(v) for k,v in sorted(x.items())}
 if isinstance(x,(list,np.ndarray)):return list(map(norm,x))
 return x
def state(q):
 bs=q.get('block_states',{});p=bs.get('palette',[{'Name':'minecraft:air'}])
 names=[str(v['Name'])[10:]+(' '+','.join(k+'='+str(v['Properties'][k]) for k in sorted(v['Properties'])) if v.get('Properties') else '') for v in p]
 if len(p)==1:return names,np.zeros(4096,dtype=int)
 bits=max(4,(len(p)-1).bit_length());per=64//bits
 return names,((np.array(bs['data'],dtype='>i8').astype('uint64')[:,None]>>np.arange(per,dtype='uint64')*bits)&((1<<bits)-1)).flatten()[:4096]
D=[];E=[{},{}];B=[{},{}]
for key in a.keys()|b.keys():
 d=a.get(key);e=b.get(key)
 if d==e:continue
 u,v=[read(w) if w else {} for w in (d,e)]
 for i,c in enumerate((u,v)):
  for o in c.get('block_entities',[]):B[i][tuple(int(o[k]) for k in 'xyz')]=norm(o)
  for o in c.get('Entities',[]):E[i][str(o.get('UUID'))]=norm(o)
 if not d or not e:
  print(key,(u or v).get('Status'),len((u or v).get('sections',[])));continue
 if u.get('Status')!=v.get('Status') :
  if not any(('minecraft:'+w).encode() in e for w in ('glass','black_concrete','command_block','planks','stone_bricks','barrel','chest','grass_block')):continue
 q,t=[{int(h['Y']):h for h in c.get('sections',[])} for c in (u,v)]
 for y in q.keys()|t.keys():
  f,g=q.get(y,{}),t.get(y,{})
  if f.get('block_states',{}).get('palette')==g.get('block_states',{}).get('palette') and np.array_equal(f.get('block_states',{}).get('data'),g.get('block_states',{}).get('data')):continue
  l,x=state(f);m,z=state(g)
  names=sorted(set(l+m));r,s=[np.array([names.index(i) for i in p])[idx] for p,idx in [(l,x),(m,z)]]
  for j in np.where(r!=s)[0]:
   if u.get('Status')!=v.get('Status') and names[s[j]].split()[0] in ('water','deepslate','stone','dirt','gravel','bedrock','grass_block') and names[r[j]]=='air':continue
   D.append([int(u['xPos'])*16+int(j%16),y*16+int(j//256),int(u['zPos'])*16+int(j//16%16),names[r[j]],names[s[j]]])
def diff(X):return [[i.get(k) for i in X] for k in X[0].keys()|X[1].keys() if X[0].get(k)!=X[1].get(k)]
for name,L in [('blocks',D),('objects',diff(B)),('actors',diff(E))]:
 print(name,len(L),flush=True)
 (R/(name+'.json')).write_text(json.dumps(L,ensure_ascii=False,default=int),encoding='utf8')

