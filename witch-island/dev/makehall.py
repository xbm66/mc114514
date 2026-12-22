from pathlib import Path
import zipfile,json,sys,shutil,time
sys.path.insert(0,'dev/nbtdeps')
import nbtlib as n
src=Path('dev/rar-final')
dst=Path('dev/魔女岛 · 任务大厅 0.10.1')
if dst.exists():
 assert not (dst/'session.lock').exists() and not (dst/'playerdata').exists()
if not dst.exists():
 dst.mkdir()
 for name in ['region','data','entities','poi','DIM-1','DIM1']:
  shutil.copytree(src/name,dst/name,ignore=shutil.ignore_patterns('command_storage_wi.dat'))
 shutil.copy2(src/'icon.png',dst/'icon.png')
 (dst/'datapacks').mkdir()
d=n.load(src/'level.dat')
root=d['Data']
root.pop('Player',None)
root['LevelName']=n.String(dst.name)
root['GameType']=n.Int(2)
root['LastPlayed']=n.Long(time.time()*1000)
root['spawn']['pos']=n.IntArray([40,108,-17])
root['game_rules']['minecraft:respawn_radius']=n.Int(0)
root['DataPacks']['Enabled']=n.List[n.String](['vanilla','file/WitchIsland-1.21.11.zip','file/WitchIsland-Hall.zip'])
d.save(dst/'level.dat')
d=n.load(src/'data/scoreboard.dat')
d['data']['PlayerScores']=n.List[n.Compound]([])
d['data']['Objectives']=n.List[n.Compound]([])
d.save(dst/'data/scoreboard.dat')
shutil.copy2('dist/WitchIsland-1.21.11.zip',dst/'datapacks')
shutil.copy2('dist/WitchIsland-Art-1.21.11.zip',dst/'resources.zip')
with zipfile.ZipFile(dst/'datapacks/WitchIsland-Hall.zip','w',8) as z:
 z.writestr('pack.mcmeta',json.dumps(dict(pack=dict(description='Witch Island / Lobby 0.10.1',min_format=[94,1],max_format=[94,1]))))
 z.writestr('data/minecraft/tags/function/tick.json',json.dumps(dict(values=['wi:hall/tick'])))
d=n.load(dst/'level.dat')['Data']
assert 'Player' not in d and int(d['GameType'])==2 and tuple(d['spawn']['pos'])==(40,108,-17)
from open_cells import open_cells
open_cells(src,dst)
from clean_final import patch
patch(dst)
assert len(list((dst/'data').glob('map_*.dat')))==12
print('verified',dst)
