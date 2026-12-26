"""Publish a one-time creative fork. Never update this world from future gameplay builds."""
import os,sys,shutil,tempfile,time
from pathlib import Path
sys.path.insert(0,'dev/nbtdeps')
import nbtlib as n
base=Path('dev/魔女岛 · 任务大厅 0.13.5')
saves=Path(os.environ['WIMC'])/'versions/1.21.11-Fabric 0.20.1/saves'
dst=saves/'魔女岛 · 专用改图世界 0.13.5'
assert saves.is_dir() and not (base/'playerdata').exists()
if dst.exists():raise FileExistsError(dst)
with tempfile.TemporaryDirectory(dir=saves.parent) as tmp:
    w=Path(tmp)/dst.name
    shutil.copytree(base,w,ignore=shutil.ignore_patterns('datapacks','wi-start.nbt','session.lock','level.dat_old'))
    (w/'datapacks').mkdir()
    d=n.load(w/'level.dat')
    r=d['Data']
    r['GameType']=n.Int(1)
    r['allowCommands']=n.Byte(1)
    r['LevelName']=n.String(dst.name)
    r['LastPlayed']=n.Long(int(time.time()*1000))
    r['DataPacks']['Enabled']=n.List[n.String](['vanilla'])
    r['spawn']['pos']=n.IntArray([129,124,-146])
    r['spawn']['yaw']=n.Float(-90)
    r['spawn']['pitch']=n.Float(0)
    for k in ['command_blocks_work','advance_time','advance_weather','spawn_mobs','mob_griefing']:
        r['game_rules']['minecraft:'+k]=n.Byte(0)
    r['game_rules']['minecraft:random_tick_speed']=n.Int(0)
    r['game_rules']['minecraft:send_command_feedback']=n.Byte(1)
    r['DayTime']=n.Long(6000)
    r['raining']=n.Byte(0)
    r['thundering']=n.Byte(0)
    d.save(w/'level.dat')
    c=n.load(w/'level.dat')['Data']
    assert c['GameType']==1 and c['allowCommands'] and 'Player' not in c
    assert not (w/'wi-start.nbt').exists() and not list((w/'datapacks').iterdir())
    for folder in ('region','entities'):
        for f in (base/folder).glob('*.mca'):assert f.read_bytes()==(w/folder/f.name).read_bytes()
    w.rename(dst)
print(dst)
