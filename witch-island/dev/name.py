from pathlib import Path
import re
src=Path('server_mappings.txt').read_text().splitlines()
C={s.split()[0]:s.split()[-1][:-1] for s in src if s and not s.startswith((' ','#'))}
def typ(t):
 if t.endswith('[]'):return '['+typ(t[:-2])
 return dict(zip('int void char byte long short boolean double float'.split(),'IVCBJSZDF')).get(t,'L'+C.get(t,t).replace('.','/')+';')
t=['v1\tofficial\tnamed']
for s in src:
 if not s or s[0]=='#':continue
 if s[0]!=' ':
  name=s.split()[0];x=C[name].replace('.','/')
  t.append(f'CLASS\t{x}\t{name.replace(".","/")}')
 else:
  s=re.sub(r'^\d+:\d+:','',s.strip())
  typ0,key,_,ob=s.split()
  mode='FIELD';sig=typ(typ0)
  if '(' in key:
   name,args=key.split('(');args=args.split(')')[0];mode='METHOD'
   if name.startswith('<'):continue
   sig='('+''.join(typ(m) for m in args.split(',') if m)+')'+sig;key=name
  t.append('\t'.join([mode,x,sig,ob,key]))
Path('names.tiny').write_text('\n'.join(t)+'\n')
inter={tuple(l.split('\t')[:-1]):l.split('\t')[-1] for l in Path('mappings.tiny').read_text().splitlines()}
for s in t:
 if 'tickServer' in s or s.endswith('\ttickChildren') or s.endswith('\tMobEffects'):print(s,inter.get(tuple(s.split('\t')[:-1])))

