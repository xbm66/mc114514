"""Create a fresh solo copy only. Never overwrite an existing save."""
from pathlib import Path
import json, os, shutil, sys, tempfile, time, zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent/'nbtdeps'))
import nbtlib as n

base=Path(__file__).resolve().parent
src=base/'魔女岛 · 任务大厅 0.10.1'
saves=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(os.environ['WIMC'])/'versions/1.21.11-Fabric 0.20.1/saves'
saves.mkdir(parents=True,exist_ok=True)
dst=saves/'魔女岛 · 单人任务测试 0.10.1'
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
            if key=='data/wi/dialog/journal.json':
                journal=json.loads(text)
                journal['actions'].append(dict(label='预演个人与故事结局',width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 388')))
                text=json.dumps(journal,ensure_ascii=False)
            if key=='data/wi/function/route.mcfunction':
                text=('execute if entity @s[tag=wi.player] if score @s wi matches 388 if score #phase wi.sys matches 1..2 run return run function wi:solo/preview\n'
                      'execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 392 run return run function wi:test/dummy\n'
                      'execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 393 run return run function wi:solo/release\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 390 run return run function wi:jail\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 391 run return run function wi:hall/release\n'+text)
            for j,(x,z) in enumerate([(-15,-40),(12,-45),(17,-22),(-30,5),(-9,-20)]):
                basepath='data/wi/function/field/'
                if key==basepath+f'near{j}.mcfunction':
                    text=f'execute positioned {x+.5} 125 {z+.5} if entity @s[distance=..5] run return 1\nreturn 0\n'
                if key==basepath+f'talk{j}.mcfunction':
                    text=text.split('execute unless entity @a[tag=')[0]
                    text+=f"""execute unless function wi:field/near{j} run return run tellraw @s {{"text":"单人演练 · 请先到岗位 {x} 125 {z} 附近。"}}
execute if score @s wi.daily{j} matches 0 run function wi:quest/offerday{j}
execute if score @s wi.task{j} matches 0 run function wi:quest/issue{j}
execute if score @s wi.task{j} matches 2 run function wi:quest/reward{j}
execute if score @s wi.task{j} matches 2.. if score @s wi.bond{j} matches 0 run function wi:quest/offerbond{j}
function wi:field/page{j}
"""
                for action,finish in [('submit','verify'),('daily','endday'),('bond','endbond')]:
                    if key==basepath+f'{action}{j}.mcfunction':
                        text='\n'.join(l for l in text.splitlines() if not l.startswith('tellraw '))+'\n'
                        text+=f'function wi:quest/{finish}{j}\n'
                        if action=='submit':text+=f'function wi:quest/reward{j}\n'
            text=text.replace('打招呼','模拟对话').replace('只有本人收到委托后才可搜证。选名字查岗位、进度和下一步。','单人演练 · 到岗位点模拟对话发布，报告后自动核验。')
            if key=='data/wi/function/tick.mcfunction':
                text=text+'\nexecute unless entity @a[tag=wi.solo] as @a[tag=wi.bot,tag=wi.test,tag=!wi.player,limit=1] run function wi:solo/adopt\n'
            text=text.replace('十二人在线且准备完成后，按墙上的石按钮全员开局。','单人测试 · 准备后按墙上的石按钮入岛。')
            text=text.replace('十二人到齐后按墙上的石按钮。','单人测试，按墙上的石按钮即可入岛。')
            text=text.replace('十二人齐备后按大厅按钮统一入岛。','单人测试 · 按大厅石按钮入岛。')
            assert '十二人' not in text
            solo.writestr(key,text)
        solo.writestr('data/wi/function/solo/preview.mcfunction','tellraw @s {"text":"仅供预演 · 不结束本局，不代表全岛毕业。","color":"gold"}\nfunction wi:final/assess\nfunction wi:final/private\nscoreboard players set @s wi.personal 0\nscoreboard players set @s wi.story 0\nscoreboard players set @s wi.closest 0\n')
        solo.writestr('data/wi/function/solo/adopt.mcfunction',adopt)
        solo.writestr('data/wi/function/solo/release.mcfunction',release)
    with zipfile.ZipFile(world/pack) as z:
        assert z.testzip() is None and z.read('data/wi/function/hall/start.mcfunction').decode()==start
    assert str(n.load(world/'level.dat')['Data']['LevelName'])==dst.name
    world.rename(dst)
print(dst)
