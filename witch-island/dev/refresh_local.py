"""Update the existing solo test without replacing level.dat, player data or chunks."""
from pathlib import Path
import os,sys,shutil,subprocess,tempfile,time,zipfile
v=Path(os.environ['WIMC'])/'versions/魔女岛单人试玩-0.16.0-alpha5'
save=Path('saves/魔女岛 · 单人任务测试 0.16.0-alpha5')
world=v/save
def closed():
    if subprocess.run(['powershell.exe','-NoProfile','-Command','if(Get-Process java,javaw -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle}){exit 2};exit 0']).returncode:
        raise SystemExit('请退出游戏再更新')
    if (world/'session.lock').exists():
        with (world/'session.lock').open('rb') as lock:
            import msvcrt
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBRLCK,1)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
with tempfile.TemporaryDirectory(dir='dev') as tmp:
    subprocess.run([sys.executable,'-X','utf8','dev/makesolo.py',tmp],check=True)
    fresh=Path(tmp)/world.name
    pack=Path('datapacks/WitchIsland-1.21.11.zip')
    jar=Path('WitchIsland-Fabric-1.21.11.jar')
    updates={save/pack:fresh/pack,Path('mods')/jar:Path('dist')/jar}
    with zipfile.ZipFile(fresh/pack) as z:
        assert 'locator_bar false' in z.read('data/wi/function/load.mcfunction').decode()
        assert all('补领日常奖励'.encode() not in z.read(k) for k in z.namelist())
    closed()
    backup=Path('dev/backups')/time.strftime('alpha5-%Y%m%d-%H%M%S')
    shutil.copytree(world,backup/save)
    (backup/'mods').mkdir()
    shutil.copy2(v/'mods'/jar,backup/'mods'/jar)
    for rel,src in updates.items():
        assert (backup/rel).read_bytes()==(v/rel).read_bytes()
        with zipfile.ZipFile(src) as z:assert z.testzip()==None
    closed()
    done=[]
    try:
        for rel,src in updates.items():
            dst=v/rel
            tmpfile=dst.with_name(dst.name+'.wi-new')
            with tmpfile.open('xb') as out:out.write(src.read_bytes())
            os.replace(tmpfile,dst)
            done.append(rel)
            assert dst.read_bytes()==src.read_bytes()
    except Exception:
        for rel in done:shutil.copy2(backup/rel,v/rel)
        raise
    print('Updated',v,'Backup',backup)
