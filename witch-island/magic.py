# Select a skill mode with a vanilla dialog. A wand or trigger 50 casts it.
fn('menu',[f'execute if score @s wi.pick matches 7 if score @s wi.witch matches 1 if score @s wi.echo matches {i} run return run dialog show @s wi:echo{i}' for i in range(1,14) if i!=7],*[f'execute if score @s wi.pick matches {i} if score @s wi.witch matches {w} run dialog show @s wi:m{i}_{w}' for i in range(1,14) for w in (0,1)])
dd=['','近身禁魔、凋零与持续伤害','回溯 10 秒并向各来源返还伤害','群体短令','免颜料，可投掷腐蚀颜料','减速、注视并持续受伤 8 秒','击倒后取得对方外观，不转移背包' if 'revive' in obj else '命中其他玩家即夺舍','保留原招式，附加最近触碰者的魔法','远程范围黑暗、反胃、虚弱和凋零','范围爆破、免疫火焰、受击反灼','力量与抗性强化','飞行 15 秒（限高 4 格）或令他人升空 4 秒','常驻私密高亮，瞄准角色交换位置','常驻再生，命中造成伤害与侵蚀，也可修复物件']
for i in range(1,14):
    for w in [0,1]:
        a=(dark[i] if w else []) or modes[i]
        passive=i==1 or i==2 and not w
        buttons=[(f'{j+1} · {n}',61+j) for j,n in enumerate(a)] if not passive else []
        if i==3 and 'luck' in stats:buttons.append(('自定义喊话 · 无控制',963))
        if not passive:buttons.append(('立即使用当前招式',50))
        if i==12:buttons.append(('领取照相机',54))
        if i==12 and w:buttons.append(('查看匿名坐标',53))
        # Only recipients see the accept/decline buttons in the invitation.
        buttons.extend([('查看车卡',1),('补领手册',55)])
        if i==2 and not w: line='普通死亡自动尝试 · 20 MP / 120 秒'
        elif i==8 and not w and 'vision' in obj:line='手持每秒 2 MP，收起后回蓝。'
        elif passive:line='常驻被动'
        else:line=f'{(darkcost if w else cost)[i]} MP  /  冷却 {(darkcd if w else cd)[i]} 秒'
        dialog(f'm{i}_{w}',('绯红  /  ' if w else '固有魔法  /  ')+spells[i],[(dd if w else desc)[i],line]+(['选择招式后主手持杖右键使用'] if a and not passive else []),buttons)
# Keep the original four mimic actions and expose the borrowed spell's own modes.
echo_routes=[]
for i in range(1,14):
    if i==7:continue
    opts=dark[i] or modes[i] or [spells[i]]
    actions=[(n,61+j) for j,n in enumerate(modes[7])]
    for j,n in enumerate(opts):
        actions.append(('复刻 · '+n,71+j))
        echo_routes.append(f'execute if score @s wi.pick matches 7 if score @s wi.witch matches 1 if score @s wi.echo matches {i} if score @s wi matches {71+j} run function wi:echo/{i}_{j}')
        fn(f'echo/{i}_{j}',f'scoreboard players set @s wi.mode {4+j}',note('已选择复刻 · '+n+'，右键施放。','aqua'))
    actions.extend([('立即使用当前招式',50),('查看车卡',1),('补领手册',55)])
    dialog(f'echo{i}','绯红  /  模仿 · '+spells[i],[dd[i],'30 MP / 冷却 45 秒 · 再次接触其他人会替换复刻栏'],actions)
if 'find0' in obj:
    back_order=dict(label='取消',action=dict(type='minecraft:run_command',command='/trigger wi set 7'))
    put('data/wi/dialog/shout.json',dict(type='minecraft:multi_action',title=tx('洗脑 · 自定义喊话','light_purple'),pause=False,columns=2,
        inputs=[dict(type='minecraft:text',key='line',label='仅发公屏，不控制、不耗魔、不计觉醒',width=300,max_length=96)],
        actions=[dict(label='发送到公屏',action=dict(type='minecraft:dynamic/run_command',template='/wi_shout $(line)')),back_order],exit_action=back_order))
    echo_routes.append('execute if score @s wi.pick matches 3 if score @s wi matches 963 run return run dialog show @s wi:shout')
    dialog('voices','模仿 · 选择发言身份',['选其他入场角色，在公屏说一句话。发送成功才消耗魔力。'],[(label,940+i) for i,label in enumerate(roles,1) if i!=12],back=7)
    dialog('voices_dark','模仿 · 选择发言身份',['选择要模仿的身份。'],[(label,940+i) for i,label in enumerate(roles,1)],back=7)
    for i,label in enumerate(roles,1):
        back=dict(label='换人',action=dict(type='minecraft:run_command',command='/trigger wi set 64'))
        put(f'data/wi/dialog/voice{i}.json',dict(type='minecraft:multi_action',title=tx('模仿 · '+label,'light_purple'),pause=False,columns=2,
            inputs=[dict(type='minecraft:text',key='line',label='公屏台词',width=300,max_length=96)],
            actions=[dict(label='发送到公屏',action=dict(type='minecraft:dynamic/run_command',template=f'/wi_voice {i} $(line)')),back],exit_action=back))
        echo_routes.append(f'execute if score @s wi.pick matches 7 {"if score @s wi.witch matches 1 " if i==12 else ""}if score @s wi matches {940+i} run return run dialog show @s wi:voice{i}')
    echo_routes.append('execute if score @s wi.pick matches 7 if score @s wi.witch matches 1 if score @s wi matches 64 run return run dialog show @s wi:voices_dark')
    echo_routes.append('execute if score @s wi.pick matches 7 if score @s wi matches 64 run return run dialog show @s wi:voices')
fn('play',echo_routes,'execute if score @s wi matches 55 run function wi:guide/issue','execute if score @s wi matches 54 if score @s wi.pick matches 12 run function wi:camera','execute if score @s wi matches 53 if score @s wi.pick matches 12 if score @s wi.witch matches 1 run function wi:locations','execute if score @s wi matches 7 run function wi:menu','execute if score @s wi matches 8 run function wi:wand','execute if score @s wi matches 9 run function wi:field/lens' if 'find0' in obj else 'execute if score @s wi matches 9 run function wi:scan','execute if score @s wi matches 50 if function wi:wand/matched run function wi:cast','execute if score @s wi matches 51 run function wi:swap/yes','execute if score @s wi matches 52 run function wi:swap/no',
   [f'execute if score @s wi matches {61+j} if score @s wi.pick matches {i} if score @s wi.witch matches {w} run function wi:mode/{i}_{w}_{j}' for i in range(1,14) for w in (0,1) for j,_ in enumerate((dark[i] if w else []) or modes[i])])
for i in range(1,14):
    for w in (0,1):
        for j,m in enumerate((dark[i] if w else []) or modes[i]):
            fn(f'mode/{i}_{w}_{j}',f'scoreboard players set @s wi.mode {j}',note('已选择 · '+m+'    右键施放','aqua'))
if 'find0' not in obj:fn('scan','tag @s add wi.focus',[f'execute if score @s wi.sense matches {k} as @e[tag=wi.clue,distance=..{4+k}] at @s run particle minecraft:end_rod ~ ~1 ~ 0.2 0.2 0.2 0 12 force @a[tag=wi.focus]' for k in range(11)],'tag @s remove wi.focus',note('感知 · 附近的线索点会闪烁。','aqua'))
# Casts execute synchronously. wi.caster and wi.target are transient, cleared after all paths.
fn('cast',stop('if score @s wi.hush matches 1..','禁魔中'),stop('if entity @s[tag=wi.blocked]','当前无法施法'),
   stop('if score @s wi.pick matches 1','常驻被动，无需发动。'),stop('if score @s wi.pick matches 2 if score @s wi.witch matches 0','死亡时自动触发。'),
   'execute if score @s wi.hold matches 1.. run return run function wi:throw',
   'tag @s add wi.caster','scoreboard players operation @s wi.step = @s wi.pick',
   ['execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 run function wi:vision/use',
    'execute unless score @s wi.pick matches 8 run function wi:attempt',
    'execute if score @s wi.pick matches 8 if score @s wi.witch matches 1 run function wi:attempt'] if 'vision' in obj else 'function wi:attempt','function wi:cleanup')
fn('cleanup','tag @e[tag=wi.target] remove wi.target','tag @s remove wi.caster','tag @e[tag=wi.focus] remove wi.focus')
fn('attempt','scoreboard players set @s wi.hit 0',
   [f'execute if score @s wi.step matches {i} run function wi:try/{i}' for i in range(2,14)])
for i in range(2,14):
    fn(f'try/{i}',stop(f'if score @s wi.cd{i} matches 1..','魔法正在冷却。'),
       f'execute if score @s wi.witch matches 0 run scoreboard players set @s wi.paid {cost[i]}',
       f'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.paid {darkcost[i]}',
       ['execute if score @s wi.mp < @s wi.paid run return run function wi:mana/empty'] if 'fatigue' in obj else [],
       stop('if score @s wi.mp < @s wi.paid','魔力不足。'),
       f'function wi:spell/{i}',f'execute if score @s wi.hit matches 1 run function wi:pay/{i}')
    fn(f'pay/{i}',['scoreboard players add @s wi.spellmeal 1'] if 'spellmeal' in obj else [],'scoreboard players operation @s wi.mp -= @s wi.paid',f'scoreboard players set @s wi.last {i}',
       f'execute if score @s wi.witch matches 0 run scoreboard players set @s wi.cd{i} {cd[i]}',
       f'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.cd{i} {darkcd[i]}',
       [f'scoreboard players operation @s wi.recover > @s wi.cd{i}',
        'execute if score @s wi.mp < @s wi.paid run function wi:mana/empty'] if 'fatigue' in obj else [],
       f'scoreboard players set @s wi.inc {gain[i]*10}','function wi:spell_corrupt',
       'playsound minecraft:block.amethyst_block.hit player @s ~ ~ ~ 0.7 1.5','particle minecraft:enchant ~ ~1 ~ 0.3 0.4 0.3 0.1 15 normal')
for source in ('corrupt','spell_corrupt'):
 fn(source,'execute if score @s wi.pick matches 1 run return 0','execute if score @s wi.witch matches 1 run return 0',
   'scoreboard players operation @s wi.tmp = @s wi.mind',('scoreboard players operation @s wi.tmp /= #three wi.sys' if 'luck' in stats else 'scoreboard players operation @s wi.tmp /= #two wi.sys'),'scoreboard players operation @s wi.inc -= @s wi.tmp','execute if score @s wi.mind matches 20 run scoreboard players operation @s wi.inc /= #two wi.sys' if source=='spell_corrupt' and 'luck' in stats else [],
   ['execute if score @s wi.rot matches 700.. run return 0'] if source=='spell_corrupt' and 'fatigue' in obj else [],
   'execute if score @s wi.inc matches 1.. run scoreboard players operation @s wi.rot += @s wi.inc',
   ['execute if score @s wi.rot matches 701.. run scoreboard players set @s wi.rot 700'] if source=='spell_corrupt' and 'fatigue' in obj else [],
   'execute if score @s wi.rot matches 1000.. run function wi:awaken')
fn('awaken','execute if entity @s[tag=wi.exchange] run function wi:swap/end',
   (['scoreboard players set @s wi.changed 1'] if 'find0' in obj else []),'scoreboard players set @s wi.witch 1','tag @s add wi.witch','scoreboard players set @s wi.rot 1000','scoreboard players set @s wi.mode 0','scoreboard players set @s wi.kills 0',
   'function wi:buff/sync','title @s title {"text":"完全魔女化","color":"dark_red"}',note('魔法已改变。今日须亲手击杀一名玩家或剧情角色。潜行右键查看能力。','red'))
fn('day',['function wi:gun/day'] if 'firearm' in obj else [],['function wi:duo/day','function wi:kitchen/newday'] if 'outside' in obj else [],([f'scoreboard players set @s wi.daily{j} 0' for j in range(5)]+[f'scoreboard players set @s wi.today{j} 0' for j in range(4)]+['scoreboard players set @s wi.inroom 0','scoreboard players set @s wi.inthefield 0',note('新的一天 · 日常已刷新。好感、累计次数和待领物品保留。','aqua')]) if 'find0' in obj else [],'scoreboard players operation @s wi.sun = #day wi.sys','execute if entity @s[tag=wi.blocked] run function wi:hall/release',[f'scoreboard players set @s wi.cd{i} 0' for i in range(1,14)],'execute if entity @s[tag=wi.weak] run effect clear @s slowness','execute if entity @s[tag=wi.weak] run effect clear @s weakness',['scoreboard players set @s wi.recover 0','scoreboard players set @s wi.fatigue 0'] if 'fatigue' in obj else [],'tag @s remove wi.weak','scoreboard players set @s wi.kills 0','execute if entity @s[tag=wi.pending] run function wi:awaken','tag @s remove wi.pending')
# Ray uses actual block checks, then a narrow volume along the player's look vector.
put('data/wi/tags/block/transparent.json',dict(values=['minecraft:air','minecraft:cave_air','minecraft:void_air','minecraft:water','minecraft:short_grass','minecraft:tall_grass','minecraft:light','minecraft:structure_void']))
fn('aim','scoreboard players set @s wi.tmp 16','execute if score @s wi.step matches 3 run scoreboard players set @s wi.tmp 32','execute if score @s wi.step matches 3 if score @s wi.witch matches 0 run scoreboard players set @s wi.tmp 32','execute anchored eyes positioned ^ ^ ^0.45 anchored feet run function wi:ray')
fn('ray','execute unless block ~ ~ ~ #wi:transparent run return 0',
   'execute if score @s wi.pick matches 13 if score @s wi.witch matches 0 positioned ~-0.48 ~-0.48 ~-0.48 as @e[type=mannequin,tag=wi.corpse,dx=0,dy=0,dz=0,sort=nearest,limit=1] run tag @s add wi.target',
   [f'execute {condition} positioned ~-0.5 ~-0.5 ~-0.5 as @e[tag=wi.actor,tag=!wi.caster,tag=!wi.out,{exclude}dx=0,dy=0,dz=0,sort=nearest,limit=1] unless entity @s[gamemode=spectator] run tag @s add wi.target'
    for condition,exclude in [('unless score @s wi.witch matches 1','tag=!wi.dm,'),('if score @s wi.witch matches 1','')]],
   'execute if entity @e[tag=wi.target,limit=1] run return 1','scoreboard players remove @s wi.tmp 1',
   'execute if score @s wi.tmp matches 1.. positioned ^ ^ ^0.5 run function wi:ray')
target='@e[tag=wi.target,limit=1]'
caster='@a[tag=wi.caster,limit=1]'
aim=['function wi:aim',stop('unless entity '+target,'请对准 8 格内的角色。')]
hit='scoreboard players set @s wi.hit 1'
def dmg(n,kind='magic'):return f'damage @s {n} minecraft:{kind} by {caster}'
def fx(p):return f'particle minecraft:{p} ~ ~1 ~ 0.35 0.45 0.35 0.025 14 normal'
# Always render status privately, never on a shared team or on the player list.
fn('hud','scoreboard players operation @s wi.tmp = @s wi.rot','scoreboard players operation @s wi.tmp /= #ten wi.sys',
   'data modify storage wi:screen flags set value []',
   [f'execute {condition} run data modify storage wi:screen flags append value '+js(tx(label,c)) for condition,label,c in [
     ('if score @s wi.witch matches 1','◆ 魔女化 ','red'),('if score @s wi.pick matches 1','◆ 魔女杀手 ','gold'),
     ('if score @s wi.aura matches 1','回蓝减缓 ','dark_purple'),('if score @s wi.optics matches 1..','观测中 ','aqua')]],
   [f'execute if score @s wi.pick matches {i} run title @s actionbar '+js(['',{'nbt':'flags[]','storage':'wi:screen','interpret':True,'separator':''},tx((spells[i] if i!=1 else '')+'  ','light_purple'),tx('MP ','blue'),score('wi.mp'),tx('/','gray'),score('wi.max'),tx('    CD ','gold'),score('wi.cd'+str(i)),tx('s    侵蚀 ','dark_red'),score('wi.tmp'),tx('%','red')]) for i in range(1,14)])
