"""Run the actual card widgets in a temporary, hidden Fabric client, without a login or world."""
from buildmod import *
import tempfile

meta=json.loads((dev/'meta.json').read_text())
v=lib.parent/'versions/1.21.11-Fabric 0.20.1'
client=v/(v.name+'.jar')
libs=[lib/e['downloads']['artifact']['path'] for e in meta['libraries']
      if 'natives-' not in e['name'] or e['name'].endswith('natives-windows')]
def classpath(jars):
    return os.pathsep.join(str(f.resolve()) for f in jars if f.exists())

with tempfile.TemporaryDirectory(dir=dev) as d:
    root=Path(d).resolve()
    (root/'mods').mkdir()
    shutil.copy('dist/WitchIsland-Fabric-1.21.11.jar',root/'mods')
    cp=classpath([dev/'cnamed.jar',dev/'raw.jar',*deps,*libs])
    subprocess.run(['javac','--release','21','-proc:none','-encoding','UTF-8','-cp',cp,
                    '-d',root,'fabric/GuiCheck.java','fabric/WiDialogAccess.java'],check=True)
    with zipfile.ZipFile(root/'test.jar','w') as z:
        for p in (root/'wi').rglob('*.class'):
            z.write(p,p.relative_to(root).as_posix())
    for src,dst,m,a,b,game in [('test','obf','cnames','named','official',dev/'cnamed.jar'),
                                ('obf','check','mappings','official','intermediary',client)]:
        subprocess.run(['java','-jar',dev/'tr.jar',root/(src+'.jar'),root/(dst+'.jar'),
                        dev/(m+'.tiny'),a,b,game,'--ignoreConflicts'],check=True)
    with zipfile.ZipFile(root/'check.jar','a') as z:
        z.writestr('fabric.mod.json',json.dumps(dict(schemaVersion=1,id='wi_gui_check',version='1.0.0',
            environment='client',mixins=['check.mixins.json'])))
        z.writestr('check.mixins.json',json.dumps(dict(required=True,package='wi.guicheck',
            compatibilityLevel='JAVA_21',client=['GuiCheck','HiddenWindow'],injectors={'defaultRequire':1})))
    shutil.copy(root/'check.jar',root/'mods')
    (root/'options.txt').write_text('lang:zh_cn\nguiScale:2\nsoundCategory_master:0.0\njoinedFirstServer:true\n')
    log=dev/'guicheck.log'
    with log.open('wb') as output:
        r=subprocess.run(['java','-Xmx2G','-Dfabric.gameJarPath='+str(client),'-cp',classpath([client,*deps,*libs]),
            'net.fabricmc.loader.impl.launch.knot.KnotClient','--gameDir',str(root),'--version','1.21.11',
            '--assetsDir',str(lib.parent/'assets'),'--assetIndex',meta['assets'],'--username','WIGuiTest',
            '--accessToken','test','--width','854','--height','480'],cwd=root,
            stdout=output,stderr=subprocess.STDOUT,timeout=120)
    report=log.read_text('utf8',errors='replace')
    if r.returncode or 'WI-GUI DONE' not in report or report.count('WI-GUI OK')!=4:
        print(report[-1500:])
        sys.exit(1)
    shutil.copy(root/'card.png',dev/'card.png')
    print('\n'.join(line for line in report.splitlines() if 'WI-GUI' in line))
