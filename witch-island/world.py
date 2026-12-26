put('data/wi/predicate/sneak.json',dict(condition='minecraft:entity_properties',entity='this',predicate={'flags':{'is_sneaking':True}}))
fn('tick',['execute if score #restarting wi.sys matches 1 run return 0','execute if score #credits wi.sys matches 1.. run function wi:replay/count'] if 'checked' in obj else [],['execute if score #phase wi.sys matches 2 if score #day wi.sys matches 1..2 if score #sealed wi.sys matches 0 run function wi:warden/scan'] if 'checked' in obj else [],['execute if score #started wi.sys matches 1 in minecraft:overworld run function wi:duo/tick'] if 'outside' in obj else [],(['execute if score #hall wi.sys matches 1 run function wi:aj/tick'] if 'flowers' in obj else []),
   'execute as @e[type=marker,tag=wi.flame] at @s run function wi:flame/tick',
   'execute as @a[tag=wi.staff,scores={wi.use=1..}] at @s run function wi:quest/use',
   'execute as @e[type=marker,tag=wi.sound] at @s run function wi:sound/tick',
   'execute as @a[tag=wi.bot,tag=!wi.placed] at @s run function wi:bot/place',
   'execute as @a[tag=wi.bridge,tag=wi.player,tag=!wi.spawn] at @s if entity @e[tag=wi.test,type=villager,tag=wi.actor,distance=..24] unless entity @e[tag=wi.migrate,type=villager,distance=..48] run function wi:bot/upgrade',
   'execute as @a[tag=wi.bot,scores={wi.wait=1..}] at @s run function wi:swap/yes',
   'execute as @a[tag=wi.bot,tag=wi.exchange] run function wi:bot/timer',
   'execute as @a[tag=!wi.bot] unless score @s wi.epoch = #round wi.sys at @s run function wi:welcome',
   ['execute as @a[tag=wi.offline] run function wi:offline/back'] if 'fatigue' in obj else [],
   'execute as @a[tag=!wi.bot,tag=!wi.cardgiven,gamemode=!spectator] run function wi:sheet/book',
   'execute as @a[tag=wi.player,tag=!wi.out] if score @s wi.sun <= #closed wi.sys if score @s wi.witch matches 1 if score @s wi.kills matches 0 at @s run function wi:out',
   'execute as @a[tag=wi.player,tag=!wi.out] if score @s wi.sun < #day wi.sys at @s run function wi:day',
   'execute as @a[tag=wi.player,tag=!wi.exchange,tag=!wi.out,gamemode=!spectator,scores={wi.ready=1,wi.slot=1..7,wi.pick=1..13}] unless score @s wi.guide = @s wi.pick run function wi:guide/issue',
   'execute as @a[scores={wi=1..}] at @s run function wi:input',
   'execute as @a[scores={wi=..-1}] run function wi:input',
   (['execute as @a[tag=wi.staff,tag=!wi.out,scores={wi.death=1..}] at @s run function wi:staff/respawn',
     'execute as @a[tag=wi.player,tag=!wi.out,scores={wi.death=1..}] at @s run function wi:death',
     'execute if score #phase wi.sys matches 4 as @a[tag=!wi.bot,scores={wi.seat=1..12,wi.arrivedEnd=0}] unless entity @s[nbt={Health:0.0f}] run function wi:warden/endseat']
    if 'revive' in obj else ['execute as @a[tag=wi.player,scores={wi.death=1..}] at @s run function wi:death']),
   'execute as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,scores={wi.use=1..}] at @s run function wi:click',
   'execute as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator] at @s run function wi:fast',
   'execute as @e[tag=wi.actor,scores={wi.dur=1..}] at @s run function wi:control',
   'execute as @e[tag=wi.held] at @s run function wi:carry',
   ['execute if score #phase wi.sys matches 1..2 if score #tick wi.sys matches 0 as @a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange,tag=!wi.blocked,gamemode=!spectator] at @s run function wi:field/pulse'] if 'find0' in obj else [],
   'scoreboard players add #tick wi.sys 1',
   'execute if score #tick wi.sys matches 20.. run function wi:second')
fn('bot/upgrade',
   'tag @e[type=villager,tag=wi.test,tag=wi.actor,distance=..24,sort=nearest,limit=1] add wi.migrate',
   'tag @s add wi.spawn')
fn('bot/place','tag @s add wi.placed',
   'execute if entity @e[type=villager,tag=wi.test,tag=wi.migrate,distance=..32] run function wi:bot/replace')
old='@e[type=villager,tag=wi.test,tag=wi.migrate,distance=..32,sort=nearest,limit=1]'
fn('bot/replace',f'execute at {old} run tp @s ~ ~ ~',f'kill {old}',
   'tellraw @a[distance=..32] '+js(['',tx('旧试招木偶已换成 ','aqua'),{'selector':'@s'},tx(' · 自动接受互换，借出点火 3 分钟','gold')]))
fn('bot/timer','scoreboard players remove @s wi.timer 1','execute if score @s wi.timer matches ..0 run function wi:swap/end')
fn('welcome',['execute if score #restartRound wi.sys = #round wi.sys if entity @s[nbt={Health:0.0f}] run return 0','execute if score #restartRound wi.sys = #round wi.sys run return run function wi:replay/fresh'] if 'checked' in obj else [],'execute if entity @s[tag=wi.player] run function wi:clear','function wi:init',say(tx('✦  魔女岛  ','light_purple'),btn('【登记车卡】',1),tx('   随时输入 /trigger wi','gray')))
fn('click','scoreboard players set @s wi.use 0',
   ['execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_gun:1b}] run return run function wi:gun/use'] if 'firearm' in obj else [],
   ['execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_elixir:1b}] run return run function wi:brew/drink'] if 'formula' in obj else [],
   ['execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_proof:42}] run return run function wi:duo/send','execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_proof:43}] run return run function wi:duo/throw','execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_proof:31}] run return run function wi:aj/key',
    'execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_proof:32}] run return run function wi:aj/seal'] if 'flowers' in obj else [],
   ['execute if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_lens:1b}] run return run function wi:field/use'] if 'find0' in obj else [],
   'execute if items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_camera:1b}] run return run function wi:camera/shoot',
   'execute if items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_photo:1b}] run return run tag @s add wi.op_view',
   'execute unless items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wi_wand:1b}] run return 0',
   'execute unless function wi:wand/matched run return 0',
   'execute if predicate wi:sneak run return run function wi:menu','function wi:cast')
fn('fast',[f'execute if score @s wi.{o} matches 1.. run scoreboard players remove @s wi.{o} 1' for o in ['wait','timer','hush','hold','fall']],
   'execute if score @s wi.fall matches 1.. if entity @s[nbt={OnGround:1b}] run scoreboard players set @s wi.fall 0',
   'execute if score @s wi.fly matches 1.. run function wi:flight',
   'execute if score @s wi.fly matches 0 if entity @s[tag=wi.float] run function wi:land',
   'execute if entity @s[tag=wi.exchange] run tag @s add wi.self',
   'execute if entity @s[tag=wi.exchange] unless entity @a[tag=wi.exchange,tag=!wi.self] run function wi:swap/restore',
   'tag @s remove wi.self',
   'execute if entity @s[tag=wi.exchange,scores={wi.timer=0}] run function wi:swap/end',
   'execute if entity @s[tag=wi.witch,tag=!wi.mask,tag=!wi.veiled] unless items entity @s armor.chest minecraft:leather_chestplate[minecraft:custom_data~{wi_shawl:1b}] run particle minecraft:dust{color:[0.95,0.03,0.05],scale:0.8} ~ ~1 ~ 0.3 0.5 0.3 0 1 normal',
   'execute if score @s wi.pick matches 1 if score @s wi.witch matches 1 as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator,distance=0.01..5] run scoreboard players set @s wi.hush 4',
   'execute if score @s wi.pick matches 11 if score @s wi.witch matches 1 run effect give @s slow_falling 1 0 true')
fn('second',(['execute if score #phase wi.sys matches 1..2 as @a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange,gamemode=!spectator] at @s run function wi:grade/rooms'] if 'gfinal' in obj else []),(['execute if score #phase wi.sys matches 1..2 as @a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange] at @s run function wi:field/remind',
   'execute if score #ending wi.sys matches 1.. if score #phase wi.sys matches 4 as @a[tag=wi.player,tag=!wi.bot,scores={wi.informed=0}] run function wi:final/deliver'] if 'find0' in obj else []),'scoreboard players set #tick wi.sys 0','execute if score #started wi.sys matches 1 run function wi:warden/tick',
   ['execute if score #started wi.sys matches 1 if score #day wi.sys matches 3 if score #flex wi.sys matches 1 if score #joined12 wi.sys matches 0 if score #ending wi.sys matches 0 in minecraft:overworld positioned -9 125 -20 rotated 0 0 run function wi:warden/auto'] if 'vision' in obj else [],'scoreboard players enable @a wi',
   'execute as @a[tag=wi.player,tag=!wi.out,gamemode=!spectator] at @s run function wi:pulse')
fn('pulse','function wi:buff/sync','execute if score @s wi.ember matches 1.. run function wi:ember',
   'execute if entity @s[tag=wi.hot] unless entity @s[scores={wi.pick=9,wi.witch=1}] run tag @s remove wi.hot',
   'execute if score @s wi.pick matches 9 if score @s wi.witch matches 1 run tag @s add wi.hot',[f'execute if score @s wi.cd{i} matches 1.. run scoreboard players remove @s wi.cd{i} 1' for i in range(1,14)],
   'scoreboard players set @s wi.regen 2',
   'execute if score @s wi.mag matches 8.. run scoreboard players add @s wi.regen 1',
   'execute if score @s wi.mag matches 16.. run scoreboard players add @s wi.regen 1',
   'scoreboard players set @s wi.aura 0','tag @s add wi.self',
   'execute if entity @a[tag=wi.player,tag=!wi.out,tag=!wi.self,gamemode=!spectator,distance=..3,scores={wi.pick=1}] run scoreboard players set @s wi.aura 1',
   'tag @s remove wi.self','execute if score @s wi.aura matches 1 run scoreboard players remove @s wi.regen 1',
   'execute if score @s wi.optics matches 1.. run function wi:survey',
   ['function wi:vision/tick',
    'execute unless score @s wi.vision matches 1.. if score @s wi.fatigue matches 1.. run scoreboard players set @s wi.regen 1',
    'execute unless score @s wi.vision matches 1.. if score @s wi.fatigue matches 1.. unless score @s wi.recover matches 1.. run scoreboard players remove @s wi.fatigue 1',
    'execute if score @s wi.recover matches 1.. run scoreboard players set @s wi.regen 0',
    'execute if score @s wi.recover matches 1.. run scoreboard players remove @s wi.recover 1'] if 'fatigue' in obj else [],
   'scoreboard players operation @s wi.mp += @s wi.regen','scoreboard players operation @s wi.mp < @s wi.max',
   'execute if entity @s[tag=wi.weak] run effect give @s slowness 10 0 false',
   'execute if entity @s[tag=wi.weak] run effect give @s weakness 10 0 false',
   'execute if score @s wi.pick matches 1 if score @s wi.witch matches 1 run function wi:zone',
   'execute if score @s wi.pick matches 7 if score @s wi.witch matches 1 run function wi:record',
   'execute if score @s wi.pick matches 2 if score @s wi.death matches 0 run function wi:record',
   'execute if score @s wi.pick matches 5 if score @s wi.witch matches 0 run function wi:alone',
   'execute if score @s wi.pick matches 9 if score @s wi.witch matches 1 run effect give @s fire_resistance 3 0 true',
   'execute if score @s wi.pick matches 10 if score @s wi.witch matches 0 run effect give @s strength 3 0 true',
   'execute if score @s wi.pick matches 10 if score @s wi.witch matches 1 run effect give @s strength 3 1 true',
   'execute if score @s wi.pick matches 10 if score @s wi.witch matches 1 run effect give @s resistance 3 0 true',
   'attribute @s minecraft:knockback_resistance modifier remove wi:heavy',
   'execute if score @s wi.pick matches 10 if score @s wi.witch matches 1 run attribute @s minecraft:knockback_resistance modifier add wi:heavy 0.5 add_value',
   'execute if score @s wi.pick matches 12 if score @s wi.witch matches 1 run tag @s add wi.op_all',
   'execute if score @s wi.pick matches 13 if score @s wi.witch matches 1 run effect give @s regeneration 3 0 true','function wi:hud')
fn('compass','tag @s add wi.focus',
   'execute as @e[tag=wi.actor,tag=!wi.focus,tag=!wi.out] unless entity @s[gamemode=spectator] anchored eyes facing entity @s eyes positioned ^ ^ ^2 run particle minecraft:flame ~ ~ ~ 0.03 0.03 0.03 0 4 force @a[tag=wi.focus]',
   'tag @s remove wi.focus')
fn('zone','effect give @a[tag=wi.actor,tag=!wi.out,gamemode=!spectator,distance=0.01..5] wither 3 0 true','tag @s add wi.caster','execute as @e[tag=wi.actor,tag=!wi.caster,tag=!wi.out,distance=..5] unless entity @s[gamemode=spectator] run '+dmg(1),'tag @s remove wi.caster')
fn('alone','execute if score #pause wi.sys matches 1 run return 0','scoreboard players add @s wi.see 1','tag @s add wi.focus',
   'execute as @a[tag=wi.player,tag=!wi.focus,gamemode=!spectator,distance=..48] at @s anchored eyes facing entity @a[tag=wi.focus,limit=1] eyes anchored feet positioned ^ ^ ^1 rotated as @s positioned ^ ^ ^-1 if entity @s[distance=..0.4] at @s run function wi:sight',
   'tag @s remove wi.focus','execute if score @s wi.see matches 900 run '+note('必须赶快让他们看着我才行。','red'),
   'execute if score @s wi.see matches 960.. if score #day wi.sys matches 2.. run function wi:awaken',
   'execute if score @s wi.see matches 960.. unless score #day wi.sys matches 2.. run tag @s add wi.pending')
fn('morning','execute if score #day wi.sys matches 3.. run return 0','function wi:dusk','scoreboard players add #day wi.sys 1','execute as @a[tag=wi.player,tag=!wi.out] at @s run function wi:day')
fn('record',[f'execute if score @s wi.slot matches {i} unless entity @s[nbt={{Health:0.0f}}] run function wi:record/{i}' for i in range(1,8)])
for i in range(1,8):
    fn(f'record/{i}','data modify storage wi:mem sample set value {}',
       [f'data modify storage wi:mem sample.{k} set from entity @s {v}' for k,v in [('x','Pos[0]'),('y','Pos[1]'),('z','Pos[2]'),('hp','Health'),('dim','Dimension')]],
       [f'execute if data entity @s active_effects[{{id:"minecraft:{e}"}}] run data modify storage wi:mem sample.{e} set value 1b' for e in bad],
       f'data modify storage wi:mem r{i} prepend from storage wi:mem sample',f'data remove storage wi:mem r{i}[31]')
fn('rewind/read',[f'execute if score @s wi.slot matches {i} run data modify storage wi:mem snap set from storage wi:mem r{i}[10]' for i in range(1,8)])
fn('rewind/short','data remove storage wi:mem snap','function wi:rewind/read',stop('unless data storage wi:mem snap.hp','尚无十秒前记录。'),'tag @s add wi.op_reflect',
   'execute store result score @s wi.prev run data get storage wi:mem snap.hp 100','execute store result score @s wi.tmp run data get entity @s Health 100',
   'scoreboard players operation @s wi.prev -= @s wi.tmp','execute if score @s wi.prev matches 1.. run function wi:heal',
   ['execute unless data storage wi:mem snap.'+e+' run effect clear @s '+e for e in bad],hit)
# Temporarily lower the healing cap. Players' NBT never gets overwritten.
fn('heal','execute store result score @s wi.prev run data get storage wi:mem snap.hp 100',
   'execute if score @s wi.prev matches ..99 run scoreboard players set @s wi.prev 100',
   'execute store result score @s wi.tmp run attribute @s minecraft:max_health get 100',
   'scoreboard players operation @s wi.tmp -= @s wi.prev',
   'execute if score @s wi.tmp matches 1.. store result storage wi:mem cap.amount double -0.01 run scoreboard players get @s wi.tmp',
   'execute if score @s wi.tmp matches 1.. run function wi:rewind/cap with storage wi:mem cap',
   'effect clear @s instant_health','tag @s add wi.restorehp',
   'attribute @s minecraft:max_health modifier remove wi:cap')
fn('rewind/cap','$attribute @s minecraft:max_health modifier add wi:cap $(amount) add_value')
if 'revive' in obj:
    fn('hunted','scoreboard players set @s wi.revive 0','tag @s remove wi.perma',
       'execute if entity @s[tag=wi.blocked] run function wi:hall/release',
       'function wi:buff/clear','tag @s remove wi.actor','tag @s add wi.fallen',
       'execute unless entity @s[tag=wi.dm] run tag @s add wi.out',
       'execute if entity @s[tag=wi.dm] run tag @s add wi.watch',
       'gamemode spectator @s',
       'execute if entity @s[tag=wi.gunfall] run '+note('枪击致死 · 本局转为观战。最终评审后前往结束屋。','red'),
       'execute if entity @s[tag=wi.gunfall] run return run tag @s remove wi.gunfall',note('被魔女化玩家击杀 · 本局转为观战。最终评审结束后将与大家一起前往结束屋。','light_purple'))
    fn('staff/respawn','execute if entity @s[nbt={Health:0.0f}] run return 0',
       'scoreboard players set @s wi.death 0',
       'execute if score #phase wi.sys matches 4 run return run function wi:warden/endseat',
       'execute if score @s wi.revive matches 1 run return run function wi:hunted',
       [f'execute if score @s wi.seat matches {i} in minecraft:overworld run tp @s {x+.5} {y} {z+.5} 0 0' for i,(x,y,z) in enumerate(posts,8)],
       note('已回到工作岗位，角色和任务进度保留。','green'))
fn('death','execute if entity @s[nbt={Health:0.0f}] run return 0',
   'scoreboard players set @s wi.death 0','scoreboard players set @s wi.fly 0','scoreboard players add @s wi.dead 1','function wi:memory/write',
   'execute if entity @s[tag=wi.exchange] run function wi:swap/end',
   (['execute if score #phase wi.sys matches 4 run return run function wi:warden/endseat',
     'execute if score @s wi.revive matches 1 run return run function wi:hunted']
    if 'revive' in obj else ['execute if score @s wi.witch matches 1 run return run function wi:out',
     'execute if entity @s[tag=wi.perma] run return run function wi:out']),
   'scoreboard players set @s wi.ember 0','scoreboard players operation @s wi.age = @s wi.mp','function wi:apply','effect give @s instant_health 1 4 true','scoreboard players operation @s wi.mp = @s wi.age',
   'scoreboard players set @s wi.ack 0',
   'tag @s add wi.weak','scoreboard players set @s wi.inc 100','function wi:corrupt',
   'execute if score @s wi.dead matches 3.. run function wi:jail',
   'execute unless entity @s[tag=wi.blocked] if score @s wi.pick matches 2 if score @s wi.witch matches 0 run function wi:rewind/long',
   'execute if score @s wi.dead matches ..2 unless score @s wi.ack matches 1 run function wi:go/ward',
   ['effect give @s slowness 10 0 false',
   'execute if entity @s[tag=wi.weak] run effect give @s weakness 10 0 false',
    'execute if score @s wi.dead matches ..2 unless score @s wi.ack matches 1 if score #hall wi.sys matches 1 run '+note('医务室 · 你在病床旁醒来。','aqua'),
    say(tx('本局死亡 '),score('wi.dead'),tx(' 次 · 复活后虚弱 I、缓慢 I，治疗或次日清晨解除。','yellow'))] if 'room' in obj else [],
   'function wi:afterdeath','function wi:wand')
fn('out','execute if entity @s[tag=wi.exchange] run function wi:swap/end','tag @s add wi.op_corpse','function wi:buff/clear','attribute @s minecraft:scale modifier remove wi:duck','tag @s remove wi.hot','tag @s add wi.out','tag @s remove wi.actor','gamemode spectator @s',note('日终未完成猎杀 · 进入观战' if 'revive' in obj else '永久死亡 · 进入观战','gray'))
fn('jail',(['scoreboard players set @s wi.jailed 1'] if 'find0' in obj else []),'tag @s add wi.blocked','function wi:go/jail',note('禁闭中 · 暂停施法，次日清晨或典狱长批准后释放。','red'))
# Examine snapshots from oldest to newest. A short recording can still save the player.
fn('rewind/long','scoreboard players set @s wi.ack 0',
   ['execute if score @s wi.mp matches ..19 run return run function wi:mana/empty'] if 'fatigue' in obj else [],stop('if score @s wi.mp matches ..19','回溯失败 · 需要 20 MP。'),
   stop('if score @s wi.cd2 matches 1..','回溯失败 · 技能尚在冷却。'),
   [f'execute if score @s wi.slot matches {i} run function wi:rewind/find/{i}' for i in range(1,8)],
   'execute unless score @s wi.ack matches 1 run '+note('回溯失败 · 还没有可用的安全记录。未消耗魔力。','red'))
for i in range(1,8):
    fn(f'rewind/find/{i}',
       [f'execute unless score @s wi.ack matches 1 if data storage wi:mem r{i}[{idx}].dim run function wi:rewind/load/{i}/{idx}' for idx in range(29,-1,-1)])
    for idx in range(30):
        fn(f'rewind/load/{i}/{idx}',f'data modify storage wi:mem snap set from storage wi:mem r{i}[{idx}]',
           f'scoreboard players set @s wi.age {idx+1}','function wi:rewind/check with storage wi:mem snap')
fn('rewind/check','$execute in $(dim) positioned $(x) $(y) $(z) if loaded ~ ~ ~ run function wi:rewind/space')
# Reject solid collision along all four corners, also when suffocating beside a wall.
fn('rewind/space',[f'execute unless block ~{x} ~{y} ~{z} #wi:transparent run return 0' for x in (-0.29,0.29) for z in (-0.29,0.29) for y in (0,0.9,1.79)],
   'execute store success score @s wi.ack run tp @s ~ ~ ~',
   'execute if score @s wi.ack matches 1 run function wi:rewind/back')
fn('rewind/back','function wi:heal','scoreboard players set @s wi.paid 20','function wi:pay/2',fx('soul'),
   'effect give @s slow_falling 3 0 true',say(tx('回溯成功 · 已返回约 ','aqua'),score('wi.age'),tx(' 秒前，装备保留。','aqua')),
   'title @s times 2 25 8','title @s title {"text":"时间回溯","color":"aqua"}')
