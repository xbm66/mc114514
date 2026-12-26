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
    sample=root/'saves'/'WitchIsland'
    sample.mkdir(parents=True)
    for file in ['level.dat','icon.png']:shutil.copy(dev/'魔女岛 · 任务大厅 0.16.0-alpha5'/file,sample/file)
    (root/'mods').mkdir()
    import extras
    pack=os.getenv('WI_TEST_PACK')
    if pack:
        import hashlib
        with zipfile.ZipFile(pack) as src:
            for entry in json.loads(src.read('modrinth.index.json'))['files']:
                name=Path(entry['path'])
                data=(Path(os.environ['WI_TEST_INSTANCE'])/name).read_bytes()
                assert hashlib.sha512(data).hexdigest()==entry['hashes']['sha512']
                dest=root/name
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(data)
            for entry in src.namelist():
                if entry.startswith(('overrides/config/','overrides/resourcepacks/')) and not entry.endswith('/'):
                    dest=root/entry[10:]
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(src.read(entry))
    else:
        # The solo profile gets Fabric's resource loader from voicechat's nested modules.
        mods=lib.parent/'versions/魔女岛单人试玩-0.16.0-alpha5/mods'
        for f,name in extras.clients():shutil.copy(f,root/'mods'/name)
        voice,=mods.glob('*voicechat-fabric-1.21.11-*.jar')
        shutil.copy(voice,root/'mods')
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
    (root/'resourcepacks').mkdir(exist_ok=True)
    shutil.copy('dist/WitchIsland-Art-1.21.11.zip',root/'resourcepacks'/'wi.zip')
    (root/'options.txt').write_text('resourcePacks:["file/wi.zip"]\nlang:zh_cn\nguiScale:2\nsoundCategory_master:0.0\njoinedFirstServer:true\n')
    import os
    if os.environ.get('WI_LOCAL_BGM'):
        shutil.copy(os.environ['WI_LOCAL_BGM'],root/'resourcepacks'/'music.zip')
        options=root/'options.txt'
        options.write_text(options.read_text().replace('["file/wi.zip"]','["file/wi.zip","file/music.zip"]'))
    if pack:
        with zipfile.ZipFile(pack) as src:
            settings=src.read('overrides/options.txt').decode().splitlines()
            packs=next(line for line in settings if line.startswith('resourcePacks:'))
            options=root/'options.txt'
            options.write_text('\n'.join(packs if l.startswith('resourcePacks:') else l for l in options.read_text().splitlines())+'\n',encoding='utf8')
    with zipfile.ZipFile('dist/WitchIsland-1.21.11.zip') as src:
        dialogs={Path(n).stem:json.loads(src.read(n)) for n in src.namelist() if n.startswith('data/wi/dialog/') and n.endswith('.json')}
        (root/'dialogs.json').write_text(json.dumps(dialogs,ensure_ascii=False),'utf8')
    log=dev/'guicheck.log' 
    with log.open('wb') as output:
        r=subprocess.run(['java','-Xmx2G','-Dfabric.gameJarPath='+str(client),'-cp',classpath([client,*deps,*libs]),
            'net.fabricmc.loader.impl.launch.knot.KnotClient','--gameDir',str(root),'--version','1.21.11',
            '--assetsDir',str(lib.parent/'assets'),'--assetIndex',meta['assets'],'--username','WIGuiTest',
            '--accessToken','test','--width','854','--height','480'],cwd=root,
            stdout=output,stderr=subprocess.STDOUT,timeout=120)
    report=log.read_text('utf8',errors='replace')
    if 'Missing resource wi:' in report or 'Mixin apply for mod' in report or 'morechathistory 1.3.1' not in report or r.returncode or 'WI-GUI DONE' not in report or report.count('WI-GUI OK')!=4:
        print(report[-1500:])
        sys.exit(1)
    for name in ['online.png','options.png','book.png','worlds.png','moon.png','tasks.png','map.png','staff.png','card.png','inside1.png','inside2.png','inside3.png']:shutil.copy(root/name,dev/name)
    print('\n'.join(line for line in report.splitlines() if 'WI-GUI' in line))
