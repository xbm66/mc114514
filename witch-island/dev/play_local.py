from pathlib import Path
import os,json,shutil,sys,subprocess,zipfile,tempfile
sys.path.insert(0,'fabric')
import extras
versions=Path(os.environ['WIMC'])/'versions'
old=versions/'1.21.11-Fabric 0.20.1'
name='魔女岛单人试玩-0.16.0-alpha5'
dst=versions/name
if dst.exists():raise FileExistsError(dst)
with tempfile.TemporaryDirectory(dir=versions.parent) as tmp:
 p=Path(tmp)/name
 for d in ['mods','resourcepacks','PCL','saves']:(p/d).mkdir(parents=True)
 meta=json.loads((old/(old.name+'.json')).read_text('utf-8-sig'))
 meta['id']=name
 (p/(name+'.json')).write_text(json.dumps(meta,ensure_ascii=False),'utf8')
 shutil.copy2(old/(old.name+'.jar'),p/(name+'.jar'))
 (p/'PCL/Setup.ini').write_text('VersionArgumentIndieV2:True\nVersionArgumentIndie:1\n','utf8')
 (p/'options.txt').write_text('version:4671\nlang:zh_cn\nresourcePacks:["file/wi.zip"]\n','utf8')
 shutil.copy2('dist/WitchIsland-Art-1.21.11.zip',p/'resourcepacks/wi.zip')
 mod=Path('dist/WitchIsland-Fabric-1.21.11.jar')
 shutil.copy2(mod,p/'mods')
 for f,filename in extras.clients():shutil.copy2(f,p/'mods'/filename)
 subprocess.run([sys.executable,'-X','utf8','dev/makesolo.py',str(p/'saves')],check=True)
 world,=(p/'saves').iterdir()
 assert (world/'level.dat').is_file()
 for path in [world/'resources.zip',p/'resourcepacks/wi.zip']:
  with zipfile.ZipFile(path) as z:
   assert z.testzip()==None and z.read('assets/wi/textures/moon.png')==Path('fabric/moon.png').read_bytes()
   assert all(z.read('assets/wi/textures/floor%d.png'%i)==Path(f'fabric/floor{i}.png').read_bytes() for i in [1,2,3])
 with zipfile.ZipFile(p/'mods'/mod.name) as z:assert json.loads(z.read('fabric.mod.json'))['version']=='0.13.0-alpha5'
 p.rename(dst)
print(dst)