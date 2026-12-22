from pathlib import Path
import os,sys,json,subprocess,zipfile,shutil
os.chdir(Path(__file__).resolve().parent.parent)
dev=Path('dev')
lib=Path(os.environ['WIMC'])/'libraries'
def path(name):
 a,b,c=name.split(':')
 return lib/a.replace('.','/')/b/c/f'{b}-{c}.jar'
deps=[path(e['name']) for e in json.loads((dev/'profile.json').read_text())['libraries']]+list((dev/'libraries').rglob('*.jar'))
if __name__=='__main__':
 tmp=dev/'classes';tmp.mkdir(exist_ok=True)
 subprocess.run(['javac','--release','21','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[dev/'cnamed.jar',dev/'named.jar',*deps])),'-d',tmp,'fabric/Island.java','fabric/TrialAuto.java','fabric/CardScreen.java','fabric/Powers.java','fabric/SkinMixin.java','fabric/Hooks.java','fabric/QA.java'],check=True)
 with zipfile.ZipFile(dev/'raw.jar','w') as z:
  for p in (tmp/'wi').rglob('*.class'):z.write(p,p.relative_to(tmp).as_posix())
 def remap(source,dest,m,src,tar,cp):
  subprocess.run(['java','-jar',dev/'tr.jar',dev/source,dev/dest,dev/m,src,tar,dev/cp,'--ignoreConflicts'],check=True)
 remap('raw.jar','obf.jar','cnames.tiny','named','official','cnamed.jar')
 client=lib.parent/'versions/1.21.11-Fabric 0.20.1/1.21.11-Fabric 0.20.1.jar'
 remap('obf.jar','mod.jar','mappings.tiny','official','intermediary',client.resolve())
 out=Path('dist/WitchIsland-Fabric-1.21.11.jar')
 with zipfile.ZipFile(dev/'mod.jar') as src, zipfile.ZipFile(out,'w',compression=8) as prod, zipfile.ZipFile(dev/'testonly.jar','w') as qa:
  for key in src.namelist():
   if key.endswith('.class'):(qa if key.startswith('wi/qa/') else prod).writestr(key,src.read(key))
  qa.writestr('fabric.mod.json',json.dumps(dict(schemaVersion=1,id='wi_qa',name='QA',version='1.0.0',environment='server',mixins=['qa.mixins.json'])))
  qa.writestr('qa.mixins.json',json.dumps(dict(required=True,package='wi.qa',compatibilityLevel='JAVA_21',mixins=['Entry','QA'],injectors={'defaultRequire':1})))
 with zipfile.ZipFile(out,'a',compression=8) as z:
  def add(p,v):z.writestr(p,json.dumps(v,ensure_ascii=False).encode('utf8'))
  add('fabric.mod.json',dict(schemaVersion=1,id='witch_island',name='Witch Island',version='0.10.1',environment='*',mixins=['wi.mixins.json'],depends=dict(minecraft='1.21.11',java='>=21',fabricloader='>=0.18.4')))
  add('wi.mixins.json',dict(required=True,package='wi.mixins',compatibilityLevel='JAVA_21',mixins=['EffectsMixin','TickMixin','InventoryMixin','BoundSelectionMixin','BoundMenuMixin','RespawnMixin','SignalMixin','SpeedMixin','DamageMixin','DeathMixin','LogoutMixin','CardMixin','FormCommandMixin'],client=['SkinMixin','SheetScreenMixin'],injectors={'defaultRequire':1}))
  for lang,labels in [('zh_cn',['魔女化','魔女杀手','回蓝抑制']),('en_us',['Witch Form','Witch Slayer','Mana Suppression'])]:
   add(f'assets/wi/lang/{lang}.json',dict(zip(['effect.wi.witch','effect.wi.slayer','effect.wi.suppress'],labels)))
  if Path('fabric/status.py').exists():
   sys.path.insert(0,'.')
   import status,icons
   for k,v in status.art.items():z.writestr('assets/wi/textures/mob_effect/'+k+'.png',icons.png(v))
 print(out)
