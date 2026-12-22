# Resolve client mixins without opening a game window.
from buildmod import *
import tempfile
with tempfile.TemporaryDirectory(dir=dev) as d:
 root=Path(d).resolve()
 (root/'mods').mkdir()
 v=lib.parent/'versions/1.21.11-Fabric 0.20.1'
 client=v/(v.name+'.jar')
 libs=[lib/e['downloads']['artifact']['path'] for e in json.loads((dev/'meta.json').read_text())['libraries']]
 cp=os.pathsep.join(str(f.resolve()) for f in [client,*deps,*libs] if f.exists() and 'natives-windows-' not in f.name)
 for f in (v/'mods').glob('*.jar'):
  if any(k in f.name for k in ['CustomSkinLoader','skinlayers3d','fabric-api']):shutil.copy(f,root/'mods')
 shutil.copy('dist/WitchIsland-Fabric-1.21.11.jar',root/'mods')
 src=root/'ClientEntry.java'
 src.write_text('''
package wi.check;
@org.spongepowered.asm.mixin.Mixin(targets="net.minecraft.client.main.Main",remap=false)
abstract class ClientEntry {
 @org.spongepowered.asm.mixin.injection.Inject(method="main",at=@org.spongepowered.asm.mixin.injection.At("HEAD"),cancellable=true,remap=false)
 private static void check(String[] a,org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci)throws Exception {
  ci.cancel();
  var c=Class.forName("net.minecraft.class_742",false,Thread.currentThread().getContextClassLoader());
  if(java.util.Arrays.stream(c.getDeclaredMethods()).noneMatch(m->m.getName().contains("skinOf")))throw new AssertionError("skin mixin absent");
  var listener=Class.forName("net.minecraft.class_634",false,c.getClassLoader());
  if(java.util.Arrays.stream(listener.getDeclaredMethods()).noneMatch(m->m.getName().contains("editor")))throw new AssertionError("editor missing");
  var screen=Class.forName("wi.CardScreen",false,c.getClassLoader());
  if(java.util.Arrays.stream(screen.getDeclaredMethods()).noneMatch(m->m.getName().equals("method_25426")))throw new AssertionError("init remapping");
  System.out.println("WI-CLIENT OK "+c);
 }
}
''')
 subprocess.run(['javac','--release','21','-proc:none','-cp',cp,'-d',root,src],check=True)
 with zipfile.ZipFile(root/'mods/check.jar','w') as z:
  z.write(root/'wi/check/ClientEntry.class','wi/check/ClientEntry.class')
  z.writestr('fabric.mod.json',json.dumps(dict(schemaVersion=1,id='wi_client_qa',version='1.0.0',environment='client',mixins=['check.mixins.json'])))
  z.writestr('check.mixins.json',json.dumps(dict(required=True,package='wi.check',compatibilityLevel='JAVA_21',client=['ClientEntry'],injectors={'defaultRequire':1})))
 log=dev/'clientcheck.log'
 with log.open('wb') as out:
  result=subprocess.run(['java','-Djava.awt.headless=true','-Dfabric.gameJarPath='+str(client),'-cp',cp,'net.fabricmc.loader.impl.launch.knot.KnotClient','--gameDir',str(root),'--version','1.21.11','--accessToken','test'],cwd=root,stdout=out,stderr=subprocess.STDOUT,timeout=90)
 report=log.read_text('utf8',errors='replace')
 if result.returncode or 'WI-CLIENT OK' not in report:
  print(report[-1200:]);sys.exit(1)
 print('WI-CLIENT OK')
