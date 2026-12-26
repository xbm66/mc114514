"""Secretary, dining table and the final reveal. Loaded after the story modules."""
aj='#aj wi.sys'
memo='#petals wi.sys'
staff8='@a[tag=wi.n8,tag=wi.staff,tag=!wi.out,gamemode=!spectator]'
flower='open_eyeblossom[custom_name="任务道具——ajwl的记忆之花"]'
def global_score(k):return {'score':{'name':k,'objective':'wi.sys'},'color':'aqua'}
def tell(selector,*content):return 'tellraw '+selector+' '+js(['',*content])
fn('aj/reset',[f'scoreboard players set #{k} wi.sys 0' for k in ['aj','petals','reveal','escape','ajDead','finalAJ']],
   'kill @e[tag=wi.meal]')
fn('aj/clear','tag @s remove wi.veiled',[f'clear @s *[custom_data~{{wi_proof:{i}}}]' for i in range(30,36)])
fn('aj/count',f'execute store result score @s wi.flowers run clear @s {flower} 0',
   f'scoreboard players operation {memo} += @s wi.flowers')
states=['沉睡 · 按日常计划行事','觉醒 · 三段特殊好感完成后另发委托','伪装 · 记忆已恢复。保持平常，等待毕业典礼。']
fn('aj/summary',say(tx('记忆之花 · '),global_score('#petals'),tx(' / 9 在身上')),
   [f'execute if score {aj} matches {i} run '+note(label,'light_purple') for i,label in enumerate(states)],
   'execute as @a[tag=!wi.bot,scores={wi.flowers=1..}] run '+tell(staff8,{'selector':'@s'},tx(' · '),score('wi.flowers'),tx(' 朵')))
fn('aj/status','function wi:aj/scan','execute if entity @s[tag=wi.n8,tag=wi.staff] run function wi:aj/summary')
fn('aj/scan','scoreboard players add #aj wi.sys 0','scoreboard players operation #oldaj wi.sys = #aj wi.sys',
   'scoreboard players operation #oldpetals wi.sys = #petals wi.sys','scoreboard players set #petals wi.sys 0',
   'execute as @a[tag=!wi.bot,scores={wi.seat=1..12}] run function wi:aj/count',
   'execute if score #petals wi.sys matches 9.. run scoreboard players set #aj wi.sys 2',
   'execute unless score #aj wi.sys matches 2 if score #petals wi.sys matches 0 run scoreboard players set #aj wi.sys 0',
   'execute unless score #aj wi.sys matches 2 if score #petals wi.sys matches 1.. run scoreboard players set #aj wi.sys 1',
   f'execute unless score #oldaj wi.sys = #aj wi.sys as {staff8} run function wi:aj/summary',
   f'execute if score #oldaj wi.sys = #aj wi.sys unless score #oldpetals wi.sys = #petals wi.sys as {staff8} run function wi:aj/summary')
fn('aj/tick','execute if score #loopwait wi.sys matches 1.. run function wi:final/echo','execute if score #reveal wi.sys matches 1.. run function wi:aj/countdown',
   'execute unless score #started wi.sys matches 1 run return 0',
   'execute if score #tick wi.sys matches 0 run function wi:aj/scan',
   'execute unless score #phase wi.sys matches 1..2 run return 0',
   'execute if score #escape wi.sys matches 1 as @a[tag=wi.n8,tag=wi.staff,tag=!wi.out] run function wi:aj/depart',
   'execute if score #tick wi.sys matches 0 in minecraft:overworld if loaded -4 127 -71 run function wi:aj/table',
   'execute as @a[tag=wi.player,tag=!wi.out,scores={wi.daily0=1,wi.clean=..1199}] at @s run function wi:aj/clean',
   'execute if score #tick wi.sys matches 0 if score #aj wi.sys matches 1 as @a[tag=wi.player,tag=!wi.exchange,scores={wi.raid=0,wi.bond0=1}] run function wi:aj/recallbond',
   'execute if score #tick wi.sys matches 0 if score #aj wi.sys matches 1 as @a[tag=wi.player,tag=!wi.exchange,scores={wi.risk=0,wi.task0=1,wi.find0=0..1}] run function wi:aj/recallquest',
   'execute if score #tick wi.sys matches 0 unless score #aj wi.sys matches 1 as @a[tag=wi.player,tag=!wi.exchange,scores={wi.raid=1,wi.bond0=1}] at @s run function wi:aj/cancelraid',
   'execute if score #tick wi.sys matches 0 unless score #aj wi.sys matches 1 as @a[tag=wi.player,tag=!wi.exchange,scores={wi.risk=1..2}] at @s run function wi:aj/cancel')
fn('aj/recallbond','clear @s rabbit_hide[custom_data~{wi_proof:33}]','scoreboard players set @s wi.bond0 0','scoreboard players set @s wi.stolen 0',
   note('阿基改了主意，请回办公室重新谈心。'),tell(staff8,{'selector':'@s'},tx(' 的谈心已撤回，请重新发布行动。')))
fn('aj/recallquest','clear @s amethyst_shard[custom_data~{wi_proof:1}]','scoreboard players set @s wi.task0 0','scoreboard players set @s wi.find0 0',
   note('阿基收回了旧约，请回办公室。'),tell(staff8,{'selector':'@s'},tx(' 的七人旧约已撤回，改发离岛契约。')))
# Floors verified against the upstairs bookshelves and screening room.
rooms=[(-4,0,-68,-52),(-7,1,-5,0)]
def boundary(i,x0,x1,z0,z1):
    edge={(x,z) for x in range(x0,x1+1) for z in (z0,z1)}|{(x,z) for z in range(z0,z1+1) for x in (x0,x1)}
    fn(f'aj/outline{i}',[f'particle minecraft:dust{{color:[1.0,0.75,0.15],scale:0.85}} {x+.5} 137.28 {z+.5} 0.08 0.06 0.08 0 2 force @s' for x,z in sorted(edge)])
    return f'@s[x={x0},y=137,z={z0},dx={x1-x0},dy=2,dz={z1-z0}]'
zones=[boundary(i,*r) for i,r in enumerate(rooms)]
fn('aj/clean','execute unless score #phase wi.sys matches 1..2 run return 0','execute if score #pause wi.sys matches 1 run return 0','execute unless entity '+alive+' run return 0','execute unless dimension minecraft:overworld run return 0',
   [f'execute if score @s wi.today0 matches {i} if score #tick wi.sys matches 0 positioned {x+.5} {y} {z+.5} if entity @s[distance=..24] run function wi:aj/outline{i}' for i,(x,y,z) in enumerate(posts[1:3])],
   [f'execute if score @s wi.today0 matches {i} if entity {zone} run return run function wi:aj/work' for i,zone in enumerate(zones)],
   'execute if score @s wi.inroom matches 1 run '+note('打扫暂停，返回金色范围继续。'),'scoreboard players set @s wi.inroom 0')
fn('aj/work','scoreboard players set @s wi.inroom 1',timed_work('clean','打扫','fit',(4,10)),
   'execute if score @s wi.clean matches 1200 if score @s wi.daily0 matches 1 run function wi:missions/timed0')
# Bound to inventory by the same Fabric checks as evidence. No bowl byproduct.
fn('aj/table',
   'execute unless entity @e[type=interaction,tag=wi.meal] run summon interaction -3.5 127 -70.5 {Tags:["wi.meal"],width:1.1f,height:0.8f,response:1b}',
   'execute unless entity @e[type=text_display,tag=wi.meal] run summon text_display -3.5 128 -70.5 {Tags:["wi.meal"],billboard:"center",text:{text:"右键绿光 · 领取食物",color:"green"},view_range:0.25f}',
   'particle minecraft:dust{color:[0.2,1.0,0.35],scale:1.35} -3.5 127.32 -70.5 0.11 0.13 0.11 0 18 normal')
event('porridge','player_interacted_with_entity',identity('meal'),'function wi:aj/meal')
fn('aj/meal',day,'execute positioned -3.5 127 -70.5 unless entity @s[distance=..5] run return 0',
   'execute if score @s wi.bond2 matches 1 if score @s wi.hearts2 matches 0 unless items entity @s container.* *[custom_data~{wi_proof:42}] unless items entity @s weapon.offhand *[custom_data~{wi_proof:42}] run return run function wi:duo/meal',
   stop('if items entity @s container.* *[custom_data~{wi_proof:30}]','只能携带一碗，吃完再来。'),
   stop('if items entity @s weapon.offhand *[custom_data~{wi_proof:30}]','只能携带一碗，吃完再来。'),
   'function wi:field/space',room,
   'give @s mushroom_stew[item_model="wi:gruel",custom_data={wi_proof:30},custom_name={text:"食堂糊粥",italic:false,color:"green"},food={nutrition:4,saturation:0.4f},!use_remainder] 1',
   note('领取糊粥一碗 · 恢复 4 点饥饿值。','green'))
fn('aj/glow','execute unless dimension minecraft:overworld run return 0',
   'execute if score @s wi.bond0 matches 1 if score @s wi.raid matches 0 if score @s wi.hearts0 matches 1 if score @s wi.stolen matches 0 positioned -23.5 108.8 -61.5 if entity @s[distance=..12] run particle minecraft:glow ~ ~ ~ 0.12 0.15 0.12 0 12 force @s',
   'execute if score @s wi.raid matches 1 if score @s wi.stolen matches 0 positioned 25.5 157 -41.5 if entity @s[distance=..10] run particle minecraft:glow ~ ~ ~ 0.12 0.15 0.12 0 18 force @s')
fn('aj/rabbit',stop('if score @s wi.stolen matches 1','兔子已经在你手里。'),'function wi:field/space',room,
   'give @s rabbit_hide[item_model="wi:bunny",custom_data={wi_proof:33},custom_name={text:"缝补过的兔子",italic:false,color:"gold"}]',
   'scoreboard players set @s wi.stolen 1',note('玩具的耳朵里缝着一张发黄的点名条。带回去给阿基。'))
fn('aj/log','execute if score @s wi.raid matches 1 run '+note('潜入屋檐 · 用折返钥匙往返，放大镜调查金光。'),
   'execute if score @s wi.risk matches 1..2 run '+say(btn('阿基的秘密委托 · 查看',340)))
dialog('raid','阿基 · 秘密房间',['右键折返钥匙进入屋檐，再次使用返回办公室。','放大镜调查金光。取物会惊动典狱长，立刻撤回并报告。'],[('报告行动',380),('返回办公室',349)],back=340)
fn('aj/raid','function wi:field/space',room,'scoreboard players set @s wi.raid 1','scoreboard players set @s wi.stolen 0',
   'scoreboard players set @s wi.bond0 1',
   'give @s carrot_on_a_stick[unbreakable={},item_model="wi:passkey",custom_data={wi_proof:31},custom_name={text:"折返钥匙 · 右键往返",italic:false,color:"gold"}]',
   clerk('行动已发布，等对方取回物品后确认。'),
   'execute if score @s wi.hearts0 matches 0 run '+note('阿基低声说：「偷出他的印模。用钥匙进屋，拿放大镜查金光，然后马上回来。」'),
   'execute if score @s wi.hearts0 matches 1 run '+note('阿基低声说：「再去一趟，这次拿走他的封印。听见警报就用钥匙回来。」'))
fn('aj/back','execute in minecraft:overworld run tp @s -15.5 125 -45.5 90 0','scoreboard players set @s wi.away 0')
fn('aj/key',day,'execute unless score @s wi.raid matches 1 run return 0',
   'execute unless score @s wi.bond0 matches 1 run return 0',
   'execute positioned 28.5 157 -41.5 if entity @s[distance=..7] run return run function wi:aj/back',
   'execute if score @s wi matches 349 run return 0',
   'execute unless items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_proof:31}] run return 0',
   stop('unless function wi:field/near0','回阿基身边再用钥匙。'),
   'tp @s 28.5 157 -41.5 90 5','scoreboard players set @s wi.away 1')
fn('aj/steal','execute unless score @s wi.away matches 1 run return 0','execute unless score @s wi.bond0 matches 1 run return 0',
   stop('if score @s wi.stolen matches 1','已取走物品，快使用钥匙返回！'),'function wi:field/space',room,
   'execute unless score #sealGiven wi.sys matches 1 run give @s carrot_on_a_stick[unbreakable={},item_model="wi:sealbreak",custom_data={wi_proof:32},custom_name={text:"碎印 · 近身右键削弱典狱长",italic:false,color:"light_purple"}]',
   'scoreboard players set @s wi.stolen 1',
   'tellraw @a[tag=wi.dm] {"text":"秘密房间进老鼠了！屋檐 28 157 -42","color":"red"}',
   'title @a[tag=wi.dm] title {"text":"秘密房间进老鼠了！","color":"red"}',
   note('警报响了！右键钥匙撤离，向阿基报告。碎印可在典狱长 6 格内使用一次。','red'))
fn('aj/report',stop('unless score @s wi.stolen matches 1','先去秘密房间取得碎印。'),
   'scoreboard players set @s wi.bond0 2','scoreboard players set @s wi.away 0',
   tell(staff8,{'selector':'@s'},tx(' 已取走碎印，请确认好感任务。')),note('已报告，请阿基确认。'))
fn('aj/cancelraid','execute if score @s wi.away matches 1 positioned 28.5 157 -41.5 if entity @s[distance=..7] run function wi:aj/back',
   'clear @s carrot_on_a_stick[custom_data~{wi_proof:31}]','scoreboard players set @s wi.away 0',
   'execute if score @s wi.stolen matches 1 unless score #sealGiven wi.sys matches 1 run clear @s carrot_on_a_stick[custom_data~{wi_proof:32}] 1',
   'scoreboard players set @s wi.raid 0','scoreboard players set @s wi.bond0 0','scoreboard players set @s wi.stolen 0',note('阿基收回了钥匙。回去重新谈谈吧。'))
fn('aj/seal',day,stop('if entity @a[tag=wi.dm,scores={wi.broken=1}]','碎印已经生效。'),stop('unless entity @a[tag=wi.dm,gamemode=!spectator,distance=..6]','需要靠近典狱长至 6 格内。'),
   'clear @s carrot_on_a_stick[custom_data~{wi_proof:32}] 1',
   'execute as @a[tag=wi.dm,gamemode=!spectator,distance=..6] run function wi:aj/break_seal',note('碎印破裂 · 本局内典狱长将无法飞行或主动旁观。'))
fn('aj/break_seal','scoreboard players set #sealGiven wi.sys 1','scoreboard players set @s wi.broken 1','scoreboard players set @s wi.guard 0',
   'function wi:warden/restore','gamemode adventure @s','effect clear @s resistance','effect clear @s regeneration',
   'effect give @s resistance infinite 1 true','effect give @s weakness infinite 1 true','effect give @s slowness infinite 0 true',
   note('拘束术式已被破坏。本局无法飞行或主动旁观，失去生命恢复，抗性降至 II。','red'))
dialog('contract','阿基 · 离岛契约',['「替我杀死典狱长，我带你离开。」','接受时请留两个空格。药剂会直接魔女化，隐藏红雾与探查结果，仍有猎杀代价。','仪礼剑命中完全魔女可致命。击杀必须由你本人完成。'],[('接受并领取',347),('拒绝邀请',348),('接取日常',800),('任务管理',810)],back=300)
fn('aj/invite','scoreboard players set @s wi.task0 1','scoreboard players set @s wi.risk 1',
   clerk('已发出离岛契约，等待本人接受。'),say(tx('阿基私信 · 杀死典狱长，我带你离开。','light_purple'),btn('  查看契约',340)))
fn('aj/decline',day,'execute unless score @s wi.risk matches 1 run return 0','function wi:aj/cancel')
fn('aj/cancel','scoreboard players set @s wi.task0 0','scoreboard players set @s wi.risk 0',
   'clear @s *[custom_data~{wi_proof:34}]','clear @s *[custom_data~{wi_proof:35}]',
   note('契约解除，未使用的契约道具已收回。'))
cost1=dict(base=1,per_level_above_first=0)
put('data/wi/enchantment/rite.json',dict(description={'text':'祭礼'},supported_items='minecraft:iron_sword',weight=1,max_level=1,
    min_cost=cost1,max_cost=cost1,anvil_cost=1,slots=['mainhand'],effects={'minecraft:damage':[
        dict(effect=dict(type='minecraft:add',value=10000),requirements=dict(condition='minecraft:entity_properties',entity='this',predicate=dict(nbt='{Tags:["wi.witch"]}')))]}))
fn('aj/accept',day,'execute unless score @s wi.risk matches 1 run return 0','function wi:aj/scan',
   'execute unless score #aj wi.sys matches 1 run return run function wi:aj/cancel',
   stop('unless function wi:field/near0','请在阿基身边接受。'),
   'scoreboard players set @s wi.space 0',[f'execute unless items entity @s {s} * run scoreboard players add @s wi.space 1' for s in slots],
   stop('unless score @s wi.space matches 2..','请空出两格再接受。'),
   'give @s honey_bottle[item_model="wi:eclipse",custom_name={text:"无声月蚀",italic:false,color:"light_purple"},custom_data={wi_proof:34},max_stack_size=1,consumable={consume_seconds:1.5f,animation:"drink",sound:"minecraft:entity.generic.drink",has_consume_particles:false},!food,!use_remainder]',
   'give @s iron_sword[item_model="wi:rite",custom_data={wi_proof:35},unbreakable={},enchantments={"wi:rite":1},custom_name={text:"仪礼剑",italic:false,color:"gold"}]',
   'scoreboard players set @s wi.risk 2',
   tell(staff8,{'selector':'@s'},tx(' 已接受离岛契约。')),note('契约已签。饮下无声月蚀会立即魔女化。请亲手击杀典狱长。'))
event('eclipse','consume_item',dict(item=dict(items='minecraft:honey_bottle',predicates={'minecraft:custom_data':'{wi_proof:34}'})),
    'execute unless score @s wi.risk matches 2 run return 0',
    'execute unless score @s wi.witch matches 1 run function wi:awaken',
    'tag @s add wi.veiled',note('无声月蚀 · 红雾已隐去，触碰探查将显示 0%。','light_purple'))
event('fall_of_warden','player_killed_entity',identity('dm'),'scoreboard players set @s wi.gkill 1',
   'execute if score @s wi.witch matches 1 run scoreboard players add @s wi.kills 1',
   'execute if score @s wi.risk matches 2 run function wi:aj/scan',
   'execute if score @s wi.risk matches 2 if score #aj wi.sys matches 1 if score #phase wi.sys matches 1..2 run function wi:aj/escape')
fn('aj/escape','scoreboard players operation #quest0 wi.sys = #round wi.sys','function wi:grade/quest0','scoreboard players set @s wi.risk 3','scoreboard players set @s wi.task0 3','scoreboard players set @s wi.find0 2',
   'scoreboard players set @s wi.escaped 1','scoreboard players set #escape wi.sys 1',
   'tag @s add wi.out','tag @s remove wi.actor','function wi:warden/endseat',
   'gamemode spectator @s','tag @s add wi.fallen','title @s title {"text":"离岛 · 契约已履行","color":"light_purple"}',
   'execute as @a[tag=wi.n8,tag=wi.staff,tag=!wi.out] run function wi:aj/depart')
fn('aj/depart','function wi:warden/endseat','tag @s remove wi.actor','tag @s add wi.out','tag @s add wi.fallen','gamemode spectator @s',
   note('契约已履行。你已离岛。'))
# Show a plausible graduation first. No success receipt is committed during the reveal.
fn('aj/curtain','scoreboard players set #reveal wi.sys 65','title @a times 5 70 10',
   'title @a subtitle {"text":"批准本届全体预备魔女正式毕业。","color":"gold"}',
   'title @a title {"text":"无人缺席的毕业典礼","color":"gold"}',
   'execute as @a at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1')
fn('aj/countdown','scoreboard players remove #reveal wi.sys 1','execute unless score #reveal wi.sys matches 0 run return 0',
   'function wi:final/loop','scoreboard players set #ending wi.sys 9','title @a times 0 130 30',
   'title @a title {"text":"终幕 · 第九朵花","color":"dark_red","bold":true}',
   'title @a subtitle {"text":"毕业证上的名字，一个接一个地消失了。","color":"light_purple"}',
   'execute as @a at @s run playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.7 0.65',
   'tellraw @a {"text":"海面开满了黑色的花。码头尽头，离岛名单变成了一张白纸。广播里只剩下一句话。「本届毕业人数，零。」","color":"dark_red"}',
   'execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/deliver')
