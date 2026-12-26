from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,sys,io,re
dist=Path('dist')
out=dist/(sys.argv[2] if len(sys.argv)>2 else '今晚联测')
out.mkdir(exist_ok=True)
mod='mods/WitchIsland-Fabric-1.21.11.jar'
dp='world/datapacks/WitchIsland-1.21.11.zip'
art='world/resources.zip'
update={mod:dist/Path(mod).name,dp:dist/Path(dp).name,art:dist/'WitchIsland-Art-1.21.11.zip'}
def rewrite(src,name,patch,client=False):
    dest=out/name
    with ZipFile(src) as base, ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=3) as result:
        assert patch.keys()<=set(base.namelist())
        for f in base.namelist():
            if f.endswith(('username-cache.json','player-volumes.properties','sodium-fingerprint.json')):continue
            data=patch[f].read_bytes() if f in patch else base.read(f)
            if f=='overrides/options.txt':
                changes={'gamma':'0.35','soundCategory_music':'0.1','soundCategory_record':'0.85','soundCategory_master':'0.8'}
                lines=[s for s in data.decode().splitlines() if s.strip()]
                assert all(sum(s.startswith(k+':') for s in lines)==1 for k in changes)
                data=('\n'.join(s.split(':')[0]+':'+changes[s.split(':')[0]] if s.split(':')[0] in changes else s for s in lines)+'\n').encode()
            if f=='overrides/config/iris.properties':
                data=data.replace(b'enableShaders=true',b'enableShaders=false')
                assert b'enableShaders=false' in data
            result.writestr(f,data)
    with ZipFile(dest) as check:
        assert not check.testzip()
        for f,p in patch.items():assert check.read(f)==p.read_bytes()
        if client:
            bgm=ZipFile(io.BytesIO(check.read('overrides/resourcepacks/WitchIsland-Local-BGM.zip')))
            assert sum(f.endswith('.ogg') for f in bgm.namelist())==9 and not bgm.testzip()
        else:assert 'world/level.dat' in check.namelist()
    print(dest,dest.stat().st_size,flush=True)
rewrite(sys.argv[1],'魔女岛——无人毕业.zip',{'overrides/'+mod:update[mod],'overrides/resourcepacks/WitchIsland-v0.16.0-alpha5.zip':update[art]},True)
if '--shared' in sys.argv:
    import gzip
    sys.path.insert(0,'dev/nbtdeps')
    import nbtlib
    src=Path('dev/魔女岛 · 任务大厅 0.16.0-alpha5')
    title='魔女岛 · 任务大厅 '+out.name
    level=nbtlib.load(src/'level.dat')
    assert 'Player' not in level['Data'] and not (src/'playerdata').exists()
    level['Data']['LevelName']=nbtlib.String(title)
    buf=io.BytesIO()
    level.write(buf)
    host=out/'房主专用-解压到saves.zip'
    with ZipFile(host,'w',ZIP_DEFLATED) as target:
        for p in sorted(src.rglob('*')):
            if not p.is_file():continue
            k=p.relative_to(src).as_posix()
            if k in ('session.lock','level.dat_old'):continue
            data=gzip.compress(buf.getvalue()) if k=='level.dat' else p.read_bytes()
            target.writestr(title+'/'+k,data)
    with ZipFile(host) as save:
        assert not save.testzip()
        for k in (dp,art):assert save.read(title+'/'+k[6:])==update[k].read_bytes()
    print(host,host.stat().st_size)
    sys.exit(0)
rewrite(dist/'联机试玩-0.16.0-alpha5'/'WitchIsland-Server-v0.16.0-alpha5.zip','魔女岛-新服.zip',update)
with ZipFile(out/'原服更新.zip','w',ZIP_DEFLATED) as f:
    for name,p in update.items():f.write(p,name)

with ZipFile(out/'魔女岛-新服.zip') as server:
    base='魔女岛 · 任务大厅 '+out.name+'/'
    host=out/'房主专用-解压到saves.zip'
    with ZipFile(host,'w',ZIP_DEFLATED) as target:
        for k in server.namelist():
            if k.startswith('world/'):target.writestr(base+k[6:],server.read(k))
    with ZipFile(host) as save:
        assert not save.testzip() and save.read(base+'level.dat')
        assert save.read(base+dp[6:])==update[dp].read_bytes()
