from buildmod import *
import tempfile
with tempfile.TemporaryDirectory(dir=dev) as d:
 root=Path(d).resolve()
 (root/'mods').mkdir()
 (root/'packs').mkdir()
 shutil.copy(dev/'testonly.jar',root/'mods')
 shutil.copy('dist/WitchIsland-Fabric-1.21.11.jar',root/'mods')
 solo='--solo' in sys.argv
 replay='--replay' in sys.argv
 opts=[]
 if replay:
  src=dev/'魔女岛 · 任务大厅 0.16.0-alpha5'
  opts=['-Dwi.replay='+str(src.resolve())]
  with zipfile.ZipFile(root/'packs'/'replay-test.zip','w',8) as z:
   z.writestr('pack.mcmeta',json.dumps({'pack':{'description':'QA','min_format':[94,1],'max_format':[94,1]}}))
   z.writestr('data/minecraft/test_instance/always_pass.json',json.dumps(dict(type='minecraft:function',environment='minecraft:default',function='minecraft:always_pass',max_ticks=1,required=False,setup_ticks=1200,structure='minecraft:empty')))
 if solo:
  subprocess.run([sys.executable,'-X','utf8','dev/makesolo.py',str(root/'saves')],check=True)
  shutil.copy(next((root/'saves').glob('*/datapacks/WitchIsland-1.21.11.zip')),root/'packs')
 else:
  shutil.copy('dist/WitchIsland-1.21.11.zip',root/'packs')
 server=(dev/'versions/1.21.11/server-1.21.11.jar').resolve()
 cp=os.pathsep.join(map(lambda p:str(p.resolve()),[server,*deps]))
 log=dev/('qa_replay.log' if replay else 'qa_solo.log' if solo else 'qa.log')
 with log.open('wb') as f:
  r=subprocess.run(['java',*opts,'-Dwi.solo='+str(solo),'-Dfabric.gameJarPath='+str(server),'-Dfabric.log.disableAnsi=true','-cp',cp,'net.fabricmc.loader.impl.launch.knot.KnotServer','--packs',str(root/'packs'),'--universe',str(root/'world')],stdout=f,stderr=subprocess.STDOUT,cwd=root,timeout=120)
 report=log.read_text(encoding='utf8',errors='replace')
 for line in report.splitlines():
  if any(k in line for k in ['WI-QA','ERROR','Exception','Caused by','AssertionError','required tests passed']):print(line[:240])
 if r.returncode or '/ERROR]' in report or 'WI-QA DONE' not in report or 'required tests passed' not in report:print(report[-480:]);sys.exit(1)
