"""Create a fresh solo copy only. Never overwrite an existing save."""
from pathlib import Path
import os, shutil, sys, tempfile, time, zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent/'nbtdeps'))
import nbtlib as n

base=Path(__file__).resolve().parent
src=base/'魔女岛 · 任务大厅 0.9.0'
saves=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(os.environ['WIMC'])/'versions/1.21.11-Fabric 0.20.1/saves'
saves.mkdir(parents=True,exist_ok=True)
dst=saves/'魔女岛 · 单人任务测试 0.9.0'
if dst.exists(): raise FileExistsError(dst)
start="""execute if score #started wi.sys matches 1 run return 0
execute unless entity @s[tag=wi.waiting,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.seat=1..12}] run return 0
scoreboard players set #started wi.sys 1
function wi:warden/start
execute at @s run function wi:hall/enter
"""
adopt="""tag @s remove wi.bot
tag @s add wi.player
tag @s add wi.solo
tag @s add wi.actor
scoreboard players set @s wi.slot 1
scoreboard players set @s wi.seat 1
scoreboard players set @s wi.grade 50
scoreboard players set @s wi.pick 0
scoreboard players set @s wi.ready 1
scoreboard players operation @s wi.sun = #day wi.sys
scoreboard players operation @s wi.epoch = #round wi.sys
"""
release="""tag @a[tag=wi.solo] add wi.remove
tellraw @s {"text":"已移除单人演练假人。","color":"green"}
"""
with tempfile.TemporaryDirectory(dir=saves.parent) as tmp:
    world=Path(tmp)/dst.name
    shutil.copytree(src,world)
    level=n.load(world/'level.dat')
    level['Data']['LevelName']=n.String(dst.name)
    level['Data']['LastPlayed']=n.Long(time.time()*1000)
    level.save(world/'level.dat')
    pack=Path('datapacks/WitchIsland-1.21.11.zip')
    with zipfile.ZipFile(src/pack) as original, zipfile.ZipFile(world/pack,'w',8) as solo:
        for key in original.namelist():
            text=original.read(key).decode()
            if key=='data/wi/function/hall/start.mcfunction': text=start
            if key=='data/wi/function/route.mcfunction':
                text=('execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 392 run return run function wi:test/dummy\n'
                      'execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 393 run return run function wi:solo/release\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 390 run return run function wi:jail\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 391 run return run function wi:hall/release\n'+text)
            if key.startswith('data/wi/function/field/submit'):
                j=int(key.split('submit')[1].split('.')[0])
                lines=text.splitlines()
                assert sum('unless entity @a[tag=' in line for line in lines)==1
                assert sum(line.startswith('tellraw ') for line in lines)==2
                text='\n'.join(line for line in lines if 'unless entity @a[tag=' not in line and not line.startswith('tellraw '))+'\n'
                text+=f'scoreboard players operation #quest{j} wi.sys = #round wi.sys\n'
                text+=''.join(f'execute if score @s wi.seat matches {i} run function wi:quest/prize{i}_{j}\n' for i in range(1,8))
                text+=f'scoreboard players set @s wi.task{j} 3\ntellraw @s {{"text":"单人演练 · 证物核验通过，奖励已发放。","color":"green"}}\n'
            text=text.replace('带上证物，到委托人身边 5 格内交付。','单人演练 · 拾取后在此交付，自动核验发奖。')
            if key=='data/wi/function/tick.mcfunction':
                text=text+'\nexecute unless entity @a[tag=wi.solo] as @a[tag=wi.bot,tag=wi.test,tag=!wi.player,limit=1] run function wi:solo/adopt\n'
            text=text.replace('十二人在线且准备完成后，按墙上的石按钮全员开局。','单人测试 · 准备后按墙上的石按钮入岛。')
            text=text.replace('十二人到齐后按墙上的石按钮。','单人测试，按墙上的石按钮即可入岛。')
            text=text.replace('十二人齐备后按大厅按钮统一入岛。','单人测试 · 按大厅石按钮入岛。')
            assert '十二人' not in text
            solo.writestr(key,text)
        solo.writestr('data/wi/function/solo/adopt.mcfunction',adopt)
        solo.writestr('data/wi/function/solo/release.mcfunction',release)
    with zipfile.ZipFile(world/pack) as z:
        assert z.testzip() is None and z.read('data/wi/function/hall/start.mcfunction').decode()==start
    assert str(n.load(world/'level.dat')['Data']['LevelName'])==dst.name
    world.rename(dst)
print(dst)
