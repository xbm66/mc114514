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
 subprocess.run(['javac','--release','21','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[dev/'cnamed.jar',dev/'named.jar',*deps])),'-d',tmp,'fabric/Rice.java','fabric/RecordSound.java','fabric/Catalog.java','fabric/Moon.java','fabric/Island.java','fabric/TrialAuto.java','fabric/CardScreen.java','fabric/Rules.java','fabric/Court.java','fabric/Trace.java','fabric/Journal.java','fabric/Desk.java','fabric/Finale.java','fabric/Masquerade.java','fabric/Powers.java','fabric/SkinMixin.java','fabric/Hooks.java','fabric/Replay.java','fabric/QA.java'],check=True)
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
  # Keep the creative catalogue usable in worlds without the island resource pack.
  with zipfile.ZipFile('dist/WitchIsland-Art-1.21.11.zip') as art:
   for name in art.namelist():
    if name.startswith(('assets/wi/items/','assets/wi/models/item/','assets/wi/textures/item/')):
     z.writestr(name,art.read(name))
  z.write('dev/rice.ogg','assets/wi/sounds/rice.ogg')
  add('assets/wi/sounds.json',{'rice':{'sounds':[{'name':'wi:rice','stream':True,'attenuation_distance':40}]}})
  from catalog import generate
  z.writestr('wi/creative.txt',generate())
  z.write('fabric/moon.png','assets/wi/textures/moon.png');z.write('fabric/atlas.png','assets/wi/textures/atlas.png')
  add('fabric.mod.json',dict(schemaVersion=1,id='witch_island',name='Witch Island',version='0.13.0-alpha5',environment='*',mixins=['wi.mixins.json'],depends=dict(minecraft='1.21.11',java='>=21',fabricloader='>=0.18.4')))
  add('wi.mixins.json',dict(required=True,package='wi.mixins',compatibilityLevel='JAVA_21',mixins=['Catalog','EffectsMixin','TickMixin','InventoryMixin','BoundSelectionMixin','BoundMenuMixin','RespawnMixin','SignalMixin','SpeedMixin','MealsMixin','DamageMixin','DeathMixin','LogoutMixin','CardMixin','FormCommandMixin','FurnaceMixin','GustMixin','HearingMixin','PauseEffectsMixin','WallMixin','ShelfMixin'],client=['RecordSeek','IslandBars','ArchiveBackdrop','ArchiveButtons','ArchiveSlider','Moon','SkinMixin','SheetScreenMixin','ScoreMusicMixin','DeskKeys','DeskHud'],injectors={'defaultRequire':1}))
  for lang,labels in [('zh_cn',['魔女化','魔女杀手','回蓝抑制','正义感','魔视']),('en_us',['Witch Form','Witch Slayer','Mana Suppression','Justice','Mystic Sight'])]:
   add(f'assets/wi/lang/{lang}.json',dict(zip(['effect.wi.witch','effect.wi.slayer','effect.wi.suppress','effect.wi.justice','effect.wi.sight'],labels)))
  if Path('fabric/status.py').exists():
   sys.path.insert(0,'.')
   import status,icons
   for k,v in status.art.items():z.writestr('assets/wi/textures/mob_effect/'+k+'.png',icons.png(v))
 print(out)
