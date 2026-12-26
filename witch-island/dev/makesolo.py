"""Create a fresh solo copy only. Never overwrite an existing save."""
from pathlib import Path
import re, json, os, shutil, sys, tempfile, time, zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent/'nbtdeps'))
import nbtlib as n

base=Path(__file__).resolve().parent
src=base/'魔女岛 · 任务大厅 0.16.0-alpha5'
saves=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(os.environ['WIMC'])/'versions/1.21.11-Fabric 0.20.1/saves'
saves.mkdir(parents=True,exist_ok=True)
dst=saves/'魔女岛 · 单人任务测试 0.16.0-alpha5'
if dst.exists(): raise FileExistsError(dst)
start="""execute if score #started wi.sys matches 1 run return 0
execute unless entity @s[tag=wi.waiting,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.seat=1..12}] run return 0
tag @s add wi.practice
scoreboard players set #started wi.sys 1
function wi:warden/start
function wi:hall/new_rooms
execute at @s run function wi:hall/enter
function wi:omen/roll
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
    level['Data']['allowCommands']=n.Byte(1)
    level['Data']['LastPlayed']=n.Long(time.time()*1000)
    level.save(world/'level.dat')
    pack=Path('datapacks/WitchIsland-1.21.11.zip')
    with zipfile.ZipFile(src/pack) as original, zipfile.ZipFile(world/pack,'w',8) as solo:
        for key in original.namelist():
            text=original.read(key).decode()
            if key=='data/wi/function/hall/start.mcfunction': text=start
            if key=='data/wi/dialog/review_log.json':
                journal=json.loads(text)
                journal['actions'].append(dict(label='预演个人结局',width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 388')))

                text=json.dumps(journal,ensure_ascii=False)
            if key=='data/wi/function/vision/read.mcfunction':
                # Solo substitutes for the four real actors. Keep the paid scan and cooldown.
                at_post=''.join(f'execute if score @s wi.whisper matches 0 positioned {x} {y} {z} if entity @s[distance=..3] run return run function wi:vision/npc{i}\n' for i,(x,y,z) in enumerate([(-16,125,-46),(-3,137,-59),(-2,137,-2),(-12,125,-67)],8))
                text=text.replace('function wi:aim',at_post+'function wi:aim')
            if key in ('data/wi/function/aj/accept.mcfunction','data/wi/function/aj/key.mcfunction','data/wi/function/duo/ask.mcfunction','data/wi/function/kitchen/deposit.mcfunction','data/wi/function/kitchen/claim.mcfunction'):
                text='\n'.join(l for l in text.splitlines() if 'unless function wi:field/near' not in l)
            if key=='data/wi/function/thorn/sign.mcfunction':
                text+='\nexecute in minecraft:overworld positioned -8.5 125 -19.5 unless entity @e[tag=wi.rehearsal] run summon mannequin ~ ~ ~ {Tags:["wi.dm","wi.rehearsal"],immovable:1b,CustomName:{text:"典狱长 · 演练"},CustomNameVisible:1b}\ntellraw @s {"text":"单人演练 · 到中庭 -9 125 -20 击败典狱长替身。","color":"gold"}\n'
            if key=='data/wi/function/event/fall_of_warden.mcfunction':
                text+='\nexecute if score #shatter wi.sys matches 1 run function wi:thorn/fallen\n'
            if key=='data/wi/function/aj/seal.mcfunction':
                text=text.replace('@a[tag=wi.dm,gamemode=!spectator,distance=..6]','@e[tag=wi.rehearsal,distance=..6]')
            if key in ('data/wi/function/aj/reset.mcfunction','data/wi/function/aj/cancel.mcfunction'):
                text+='\nkill @e[tag=wi.rehearsal]\n'
            if key=='data/wi/function/duo/throw.mcfunction':
                text='execute if score @s wi.bond1 matches 1 if score @s wi.hearts1 matches 0 if items entity @s weapon.mainhand *[custom_data~{wi_proof:43}] run return run function wi:duo/contact1\n'+text
            if key=='data/wi/function/duo/send.mcfunction':
                text='execute if score @s wi.bond2 matches 1 if score @s wi.hearts2 matches 0 if items entity @s weapon.mainhand *[custom_data~{wi_proof:42}] run return run function wi:duo/contact2\n'+text
            if key=='data/wi/function/duo/ask.mcfunction':
                text+='\nfunction wi:duo/reply1\n'
            for j in (1,2):
                if key==f'data/wi/function/duo/issue{j}.mcfunction':
                    x,z,tag,name=(-2,-2,10,'溯源') if j==1 else (-3,-59,9,'雪莉')
                    text+=f'\nexecute positioned {x+.5} 137 {z+.5} unless entity @e[tag=wi.dummy{j}] run summon mannequin ~ ~ ~ {{Tags:["wi.n{tag}","wi.dummy{j}"],immovable:1b,CustomName:{{text:"{name} · 演练"}},CustomNameVisible:1b}}\n'
                if key in ('data/wi/function/duo/peace.mcfunction','data/wi/function/duo/reset.mcfunction'):
                    text+=f'\nkill @e[tag=wi.dummy{j}]\n'
            if key=='data/wi/function/route.mcfunction':
                text=('execute if entity @s[tag=wi.player] if score @s wi matches 388 if score #phase wi.sys matches 1..2 run return run function wi:solo/preview\n'
                      'execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 392 run return run function wi:test/dummy\n'
                      'execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 393 run return run function wi:solo/release\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 390 run return run function wi:jail\n'
                      'execute if entity @s[tag=wi.player,tag=!wi.out] if score @s wi matches 391 run return run function wi:hall/release\n'+text)
            for j,(x,y,z) in enumerate([(-16,125,-46),(-3,137,-59),(-2,137,-2),(-12,125,-67)]):
                basepath='data/wi/function/field/'
                if j==0 and key=='data/wi/function/aj/report.mcfunction':
                    text+='\nfunction wi:quest/endbond0\n'
                if key==basepath+f'near{j}.mcfunction':
                    text='execute if entity @s[tag=wi.testing] run return 1\nreturn 0\n'
                if key==f'data/wi/function/missions/near{j}.mcfunction':
                    text='execute if entity @s[tag=wi.testing] run return 1\nreturn 0\n'
                if key==basepath+f'talk{j}.mcfunction' or key==f'data/wi/function/flex/post{j}.mcfunction':
                    text='return 0'
                if key==f'data/wi/function/missions/daily{j}.mcfunction':
                    text='execute unless entity @s[tag=wi.testing] run return 0\n'+text
                if key==basepath+f'daily{j}.mcfunction' or key==basepath+f'bond{j}.mcfunction' or key==basepath+f'submit{j}.mcfunction':
                    text='execute unless entity @s[tag=wi.testing] run return 0\n'+text
                for action,finish in [('submit','verify'),('daily','endday'),('bond','endbond')]:
                    if key==basepath+f'{action}{j}.mcfunction' and action!='daily' and not (j==3 and action=='bond'):
                        text='\n'.join(l for l in text.splitlines() if not l.startswith('tellraw '))+'\n'
                        text+=f'function wi:quest/{finish}{j}\n'
                        if action=='submit' and j==4:text+=f'function wi:quest/reward{j}\n'
            if key.startswith('data/wi/dialog/') and key.endswith('.json'):
                d=json.loads(text)
                if 'actions' in d and any(k in key for k in ['/page','/daily','/bond','/journal','/manage','/hunt','/raid','/contract']):
                    d['actions']=[a for a in d['actions'] if not re.fullmatch(r'/trigger wi set (?:35[0-3]|80[0-3]|36[0-3]|37[0-3]|38[0-3])',a.get('action',{}).get('command',''))]
                    if not d['actions']:d['actions']=[dict(label='返回调查簿',action=dict(type='minecraft:run_command',command='/trigger wi set 300'))]
                    for row in d.get('body',[]):
                        c=row.get('contents',{})
                        if isinstance(c,dict) and ('岗位' in c.get('text','') or '接取日常' in c.get('text','')):c['text']='单人演练 · 用 /witest 指令接取与提交。'
                    text=json.dumps(d,ensure_ascii=False)

            if key=='data/wi/function/tick.mcfunction':
                text=text+'\nexecute unless entity @a[tag=wi.solo] as @a[tag=wi.bot,tag=wi.test,tag=!wi.player,limit=1] run function wi:solo/adopt\n'
            text=text.replace('十二人在线且准备完成后，向西走到 110 124 -42，按「进入监狱」木按钮全员开局。','单人测试 · 准备后向西走到 110 124 -42，按「进入监狱」木按钮入岛。')
            text=text.replace('十二人到齐后向西走到 110 124 -42，按「进入监狱」木按钮。','单人测试，向西走到 110 124 -42，按「进入监狱」木按钮即可入岛。')
            text=text.replace('十二人齐备后按「进入监狱」木按钮统一入岛。','单人测试 · 按「进入监狱」木按钮入岛。')
            assert '十二人' not in text.replace('END 18 · 十二人的晚餐',''),key
            solo.writestr(key,text)
        for j in range(4):
            # These functions are called only by the permission-checked test command.
            visit=[f'execute if score @s wi.daily{j} matches 0 run function wi:quest/offerday{j}',
                   f'execute if score @s wi.total{j} matches 2.. if score @s wi.bond{j} matches 0 run function wi:quest/offerbond{j}',
                   f'execute if score @s wi.favor{j} matches 100 if score @s wi.task{j} matches 0 run function wi:quest/issue{j}']
            if j==0:
                visit=['function wi:aj/scan','execute if score @s wi.thorn matches 4 run return run function wi:quest/issue0','execute if score @s wi.thorn matches 1.. run return run function wi:thorn/start','execute if score #bloom wi.sys matches 1 run return run function wi:thorn/start',*visit]
            for action,lines in [('visit',visit),('take',[f'function wi:quest/offerday{j}']),('trade',[f'function wi:duo/exchange{j}'] if j in (1,2) else ['tellraw @s {"text":"这个编号不能兑换。"}']),
                ('hand',[f'execute if score @s wi.{k}{j} matches {v} run function wi:{func}{j}' for k,v,func in [('daily',1,'field/daily'),('bond',1,'field/bond'),('task',1,'field/submit'),('task',2,'quest/reward')]])]:
                if j==0 and action=='visit':
                    solo.writestr('data/wi/function/solo/contact.mcfunction','\n'.join(lines))
                    lines=['function wi:solo/contact']
                if j==0 and action=='hand':
                    lines=['execute if entity @s[tag=wi.oathActive] run function wi:thorn/turn',*lines]
                solo.writestr(f'data/wi/function/solo/{action}{j}.mcfunction','\n'.join(['tag @s add wi.testing',*lines,'tag @s remove wi.testing']))
        solo.writestr('data/wi/function/solo/preview.mcfunction','tellraw @s {"text":"仅供预演 · 不结束本局，不代表全岛毕业。","color":"gold"}\nfunction wi:final/assess\nfunction wi:final/private\nscoreboard players set @s wi.personal 0\n')
        solo.writestr('data/wi/function/solo/adopt.mcfunction',adopt)
        solo.writestr('data/wi/function/solo/release.mcfunction',release)
    with zipfile.ZipFile(world/pack) as z:
        assert z.testzip() is None and z.read('data/wi/function/hall/start.mcfunction').decode()==start
    assert str(n.load(world/'level.dat')['Data']['LevelName'])==dst.name
    world.rename(dst)
print(dst)
