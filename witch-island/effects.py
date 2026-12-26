# Memory and healing helpers are in world.py
fn('spell/2',stop('unless score @s wi.witch matches 1','死亡时自动发动。'),'function wi:rewind/short')
# Commands and gaze. Effects expire after a fixed number of ticks.
fn('spell/3','execute if score @s wi.witch matches 0 run function wi:aim',
   'execute if score @s wi.witch matches 1 as @e[tag=wi.actor,tag=!wi.caster,tag=!wi.out,distance=..8] unless entity @s[gamemode=spectator] run tag @s add wi.target',
   stop('unless entity '+target,'范围内没有目标。'),
   [f'execute if score @s wi.mode matches {j} run tellraw @a '+js(['',{'selector':'@s'},tx('  【'+name+'！】','aqua')]) for j,name in enumerate(dark[3])],
   'execute as @e[tag=wi.target] at @s run function wi:order',hit)
fn('order',f'scoreboard players operation @s wi.by = {caster} wi.slot',
   f'scoreboard players operation @s wi.lead = {caster} wi.mode',
   f'execute if score {caster} wi.witch matches 0 run scoreboard players set @s wi.dur 40',
   f'execute if score {caster} wi.witch matches 1 run scoreboard players set @s wi.dur 60',
   'execute if score @s wi.lead matches 1 run effect give @s slowness 2 10 true',
   'execute if score @s wi.lead matches 3 run effect give @s slowness 2 2 true',
   'execute if score @s wi.lead matches 3 run tag @s add wi.op_duck',
   'execute if score @s wi.lead matches 5 run effect give @s wither 5 0 true',
   'execute if score @s wi.lead matches 5 run effect give @s nausea 5 0 true',
   'execute if score @s wi.lead matches 4 if entity @s[type=player] run function wi:disarm',
   'execute if entity @s[type=player] run function wi:order_count',fx('witch'))
fn('order_count',[f'execute if score @s wi.slot matches {i} as {caster} run function wi:order/{i}' for i in range(1,8)])
for i in range(1,8):
    fn(f'order/{i}',f'scoreboard players add @s wi.o{i} 1',f'execute if score @s wi.o{i} matches 15 if score @s wi.witch matches 0 run function wi:awaken')
fn('spell/4',stop('if score @s wi.witch matches 0 unless items entity @s inventory.* minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}] unless items entity @s hotbar.* minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}]','需要岛上的专用颜料。'),'execute if score @s wi.mode matches 2 run return run function wi:reveal',aim,
   'execute if score @s wi.witch matches 0 run clear @s minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}] 1',
   f'execute if score @s wi.mode matches 0 run effect give {target} glowing 12 0 true',
   f'execute if score @s wi.mode matches 1 run effect give {target} slowness 6 1 true',
   f'execute if score @s wi.mode matches 3 if score @s wi.witch matches 1 as {target} run '+dmg(5),
   f'execute if score @s wi.mode matches 3 if score @s wi.witch matches 1 run effect give {target} wither 3 0 true',
   f'execute at {target} run '+fx('splash'),hit)
fn('paint','give @s minecraft:cyan_dye[minecraft:custom_data={wi_paint:1b},item_model="wi:pigment",minecraft:custom_name={text:"岛屿颜料",color:"aqua"}] 6')
fn('spell/5',aim,f'scoreboard players operation {target} wi.by = @s wi.slot',
   f'scoreboard players set {target} wi.lead 7',f'scoreboard players set {target} wi.dur 40',
   f'execute if score @s wi.witch matches 1 run scoreboard players set {target} wi.lead 6',
   f'execute if score @s wi.witch matches 1 run scoreboard players set {target} wi.dur 160',
   f'execute if score @s wi.witch matches 0 run effect give {target} slowness 2 1 true',
   f'execute if score @s wi.witch matches 1 run effect give {target} slowness 8 1 true',
   f'execute at {target} run '+fx('electric_spark'),hit)
fn('control','scoreboard players remove @s wi.dur 1','execute if score @s wi.dur matches 0 run attribute @s minecraft:scale modifier remove wi:duck',
   [f'execute if score @s wi.by matches {i} if entity @a[tag=wi.player,scores={{wi.slot={i}}},distance=..32] run function wi:control/{i}' for i in range(1,8)])
for i in range(1,8):
    src=f'@a[tag=wi.player,scores={{wi.slot={i}}},limit=1]'
    fn(f'control/{i}',f'execute if score @s wi.lead matches 0 run rotate @s facing entity {src} eyes',
       f'execute if score @s wi.lead matches 6..7 run rotate @s facing entity {src} eyes',
       [f'execute if score @s wi.lead matches 6 if score @s wi.dur matches {t} run damage @s 2 minecraft:magic by {src}' for t in range(159,0,-20)],
       f'execute if score @s wi.lead matches 2 facing entity {src} feet positioned ^ ^ ^0.18 if block ~ ~ ~ #wi:transparent if block ~ ~1 ~ #wi:transparent if entity @a[scores={{wi.slot={i}}},distance=1.3..32] run tp @s ~ ~ ~')
# Swaps use a handshake and retain session ownership and personal cooldowns.
fn('spell/6',stop('if entity @s[tag=wi.exchange]','互换期间不能再次操作。'),aim,
   stop('unless entity @a[tag=wi.target,tag=wi.player] unless entity @a[tag=wi.target,tag=wi.bot]','请对准签过车卡的玩家，或用 /function wi:test/dummy 生成 WI_Test 假玩家。'),
   stop('if entity @a[tag=wi.target,tag=wi.exchange]','对方正在互换中。'),
   'execute if score @s wi.witch matches 1 run return run function wi:swap/take',
   f'scoreboard players operation {target} wi.req = @s wi.slot',f'scoreboard players set {target} wi.wait 300',
   'tellraw @a[tag=wi.target] '+js(['',{'selector':'@s'},tx(' 请求互换 3 分钟  '),btn('【接受】',51,'green'),btn('【拒绝】',52,'red')]),note('已邀请，15 秒内有效。接受时扣蓝。'))
fn('swap/take','tag @s add wi.possessing','execute as @a[tag=wi.target] run '+dmg(10000,'generic_kill'),'tag @s remove wi.possessing','function wi:wand',fx('soul'))
fn('swap/no','scoreboard players set @s wi.wait 0',note('已关闭邀请。'))
fn('swap/yes',stop('unless score @s wi.wait matches 1..','没有有效邀请。'),stop('if entity @s[tag=wi.exchange]','互换期间无法接受。'),
   'scoreboard players set @s wi.wait 0','tag @s add wi.target',
   [f'execute if score @s wi.req matches {i} as @a[tag=wi.player,tag=!wi.blocked,tag=!wi.exchange,gamemode=!spectator,distance=..8,scores={{wi.slot={i},wi.pick=6,wi.witch=0,wi.cd6=0,wi.mp=30..,wi.hush=0}}] at @s run function wi:swap/start' for i in range(1,8)],'tag @s remove wi.target')
fn('swap/start',['execute if score @s wi.mp matches ..29 run return run function wi:mana/empty'] if 'fatigue' in obj else [],'scoreboard players set @s wi.paid 30','function wi:pay/6','execute if score @s wi.witch matches 1 run return 0',
   'execute if entity @a[tag=wi.target,tag=wi.witch,tag=!wi.veiled] run return run function wi:awaken',
   'scoreboard players operation @s wi.borrow = @s wi.pick',f'scoreboard players operation {target} wi.borrow = {target} wi.pick',
   f'scoreboard players operation @s wi.pick = {target} wi.borrow',f'scoreboard players set {target} wi.pick 6',
   'tag @s add wi.op_pair','execute if entity @a[tag=wi.bot,tag=wi.target] run function wi:wand','function wi:swap/begin',f'execute as {target} run function wi:swap/begin')
fn('swap/begin','tag @s add wi.exchange','scoreboard players set @s wi.timer 3600','scoreboard players set @s wi.mode 0',[f'execute if score @s wi.pick matches {i} run '+note('互换成功 · 3 分钟内可用「'+spells[i]+'」 · 身份与背包同步','green') for i in range(1,14)],'function wi:buff/sync','function wi:hud')
fn('swap/end','tag @s add wi.op_return','execute if entity @s[tag=wi.exchange] run function wi:swap/restore')
fn('swap/restore','scoreboard players operation @s wi.pick = @s wi.borrow','scoreboard players set @s wi.mode 0','tag @s remove wi.exchange','function wi:buff/sync',note('已归还魔法。'))
# Echoes are attributed to the skill, never forged chat packets.
fn('spell/7','execute if score @s wi.witch matches 1 if score @s wi.mode matches 4.. run return run function wi:copy',
   'execute if score @s wi.mode matches 3 run return run function wi:voice',
   [f'execute if score @s wi.mode matches {j} anchored eyes positioned ^ ^ ^4 summon marker run function wi:sound/init{j}' for j in range(3)],hit)
# Position and timeline belong to the marker so moving or switching modes won't move an echo.
for j in range(3):
    fn(f'sound/init{j}','tag @s add wi.sound',f'scoreboard players set @s wi.mode {j}',
       'scoreboard players set @s wi.timer 0','function wi:sound/tick')
cues=[[(t,'block.wood.step',0.9,[1,0.94,1.06,0.97][i%4]) for i,t in enumerate([0,8,16,24,32,48,56,64,72,80,88,100,108,116])],
      [(t,'block.wooden_door.'+('open' if i%2==0 else 'close'),0.85,1) for i,t in enumerate([0,26,49,72,90,116])],
      [(t,'entity.player.hurt',0.85,p) for t,p in [(0,1),(19,1.08),(52,0.95),(83,1.02),(115,0.93)]]]
fn('sound/tick',
   [f'execute if score @s wi.mode matches {j} if score @s wi.timer matches {t} run playsound minecraft:{snd} player @a[distance=..20] ~ ~ ~ {vol} {pitch}' for j,seq in enumerate(cues) for t,snd,vol,pitch in seq],
   'scoreboard players add @s wi.timer 1','execute if score @s wi.timer matches 120.. run kill @s')

if 'find0' in obj:fn('voice','execute if score @s wi.witch matches 1 run return run dialog show @s wi:voices_dark','dialog show @s wi:voices')
else:fn('voice',aim,'tellraw @a '+js(['',tx('♬  ','gray'),{'selector':target},tx('  我在这里，快过来！','white')]),hit)
fn('copy',stop('unless score @s wi.echo matches 1..13','先触碰一名拥有魔法的角色。'),
   'scoreboard players operation @s wi.step = @s wi.echo','scoreboard players remove @s wi.mode 4',
   [f'execute if score @s wi.step matches {i} run function wi:spell/{i}' for i in [2,3,4,5,6,8,9,10,11,12,13]],
   'execute if score @s wi.step matches 1 run function wi:zone',
   'execute if score @s wi.step matches 1 run scoreboard players set @s wi.hit 1',
   'scoreboard players add @s wi.mode 4','scoreboard players set @s wi.step 7')
fn('spell/8',['execute if score @s wi.witch matches 0 run return 0'] if 'vision' in obj else [],'execute if score @s wi.witch matches 1 run return run function wi:illusion',
   'execute if entity @e[tag=wi.memory,distance=..3] run return run function wi:recall',aim,
   f'execute store result score @s wi.tmp run scoreboard players get {target} wi.rot',
   ['execute if entity @a[tag=wi.target,tag=wi.veiled] run scoreboard players set @s wi.tmp 0'] if 'flowers' in obj else [],
   'scoreboard players operation @s wi.tmp /= #ten wi.sys',say(tx('魔女化程度 · '),score('wi.tmp'),tx('%')),
   ['execute if entity @a[tag=wi.target,scores={wi.pick='+str(i)+'}] run '+note('触碰到的魔法 · '+n) for i,n in enumerate(spells) if i],
   f'execute unless entity @a[tag=wi.target] run '+say({'nbt':'CustomName','entity':target,'interpret':True}),hit)
fn('illusion','scoreboard players set @s wi.tmp 48','execute anchored eyes positioned ^ ^ ^0.5 anchored feet run function wi:mist')
fn('mist','scoreboard players remove @s wi.tmp 1',
   'execute if score @s wi.tmp matches 1.. unless entity @a[tag=wi.actor,tag=!wi.caster,tag=!wi.out,gamemode=!spectator,distance=..1.6] positioned ^ ^ ^0.5 if block ~ ~ ~ #wi:transparent run return run function wi:mist',
   fx('witch'),[f'effect give @a[tag=wi.actor,tag=!wi.caster,tag=!wi.out,gamemode=!spectator,distance=..5] {e} {t} 0 true' for e,t in [('darkness',4),('nausea',6),('weakness',5),('wither',5)]],hit)
# Use the same ray for damage and travel distance. Misses consume only cooldown.
fn('spell/9','function wi:aim',
   'playsound minecraft:item.firecharge.use player @a[distance=..24] ~ ~ ~ 0.65 1.25',
   'execute anchored eyes positioned ^ ^ ^0.45 anchored feet summon minecraft:marker run function wi:flame/start',
   'execute unless entity '+target+' run return run function wi:flame/miss',
   f'execute if score @s wi.witch matches 0 as {target} at @s facing entity {caster} feet rotated ~ 0 run function wi:push',
   f'execute if score @s wi.witch matches 1 at {target} run function wi:blast',hit)
fn('flame/miss','scoreboard players set @s wi.last 9',
   f'execute if score @s wi.pick matches 7 run return run scoreboard players set @s wi.cd7 {darkcd[7]}',
   f'execute if score @s wi.witch matches 0 run scoreboard players set @s wi.cd9 {cd[9]}',
   f'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.cd9 {darkcd[9]}')
fn('flame/start','tag @s add wi.flame','tp @s ~ ~ ~ ~ ~',
   'scoreboard players set @s wi.timer 17',
   'scoreboard players operation @s wi.timer -= @e[tag=wi.caster,limit=1] wi.tmp',
   'execute if score @s wi.timer matches 17 run scoreboard players set @s wi.timer 16',
   'function wi:flame/tick')
fn('flame/tick','scoreboard players set @s wi.tmp 3','function wi:flame/step')
fn('flame/step','execute unless block ~ ~ ~ #wi:transparent run return run function wi:flame/end',
   'particle minecraft:small_flame ~ ~ ~ 0.05 0.05 0.05 0.01 4 force',
   'particle minecraft:flame ~ ~ ~ 0.02 0.02 0.02 0 1 force',
   'scoreboard players remove @s wi.timer 1','execute if score @s wi.timer matches ..0 run return run function wi:flame/end',
   'tp @s ^ ^ ^0.5','scoreboard players remove @s wi.tmp 1',
   'execute if score @s wi.tmp matches 1.. positioned ^ ^ ^0.5 run function wi:flame/step')
fn('flame/end','particle minecraft:flame ~ ~ ~ 0.1 0.1 0.1 0.025 9 force','kill @s')
fn('blast',fx('flame'),'particle minecraft:explosion ~ ~1 ~ 0 0 0 0 1 normal',
   'playsound minecraft:entity.generic.explode player @a[distance=..24] ~ ~ ~ 0.7 1.2',
   'tag @a[tag=wi.actor,tag=!wi.caster,tag=!wi.out,gamemode=!spectator,distance=..5] add wi.op_blast',
   'execute as @e[tag=wi.actor,tag=!wi.caster,tag=!wi.out,distance=..5] run '+dmg(12))
fn('push','tag @s add wi.op_fire','execute positioned ^ ^ ^-0.45 if block ~ ~ ~ #wi:transparent if block ~ ~1 ~ #wi:transparent run tp @s ~ ~ ~')
fn('spell/10','execute if score @s wi.hold matches 1.. run return run function wi:throw',
   aim,stop('if entity @e[tag=wi.target,tag=wi.held]','目标已被举起。'),
   f'tag {target} add wi.held',f'scoreboard players operation {target} wi.mark = @s wi.slot',
   f'execute if score @s wi.witch matches 1 run tag {target} add wi.op_stun',
   'scoreboard players set @s wi.hold 80',note('再次右键短抛，等 4 秒自动放下。'),hit)
# Project the landing point in small steps to avoid teleporting through walls.
fn('throw',[f'execute if score @s wi.slot matches {i} as @e[tag=wi.held,scores={{wi.mark={i}}},distance=..5] rotated ~ 0 positioned ~ ~1 ~ run function wi:toss' for i in range(1,8)],'scoreboard players set @s wi.hold 0')
fn('toss','tag @s remove wi.held','scoreboard players set @s wi.fall 0',
   [f'execute if score @s wi.mark matches {i} if entity @a[tag=wi.player,scores={{wi.slot={i}}}] run return run tag @s add wi.op_throw' for i in range(1,8)],
   [f'execute positioned ^ ^ ^{j/2} unless block ~ ~ ~ #wi:transparent run return 0\nexecute positioned ^ ^ ^{j/2} unless block ~ ~1 ~ #wi:transparent run return 0\nexecute positioned ^ ^ ^{j/2} run tp @s ~ ~ ~' for j in range(1,6)])
fn('carry',[f'execute if score @s wi.mark matches {i} unless entity @a[tag=wi.player,gamemode=!spectator,scores={{wi.slot={i},wi.hold=1..}},distance=..6] run tag @s remove wi.held\nexecute if entity @s[tag=wi.held,scores={{wi.mark={i}}}] at @a[tag=wi.player,scores={{wi.slot={i}}},limit=1] positioned ~ ~1.85 ~ if block ~ ~ ~ #wi:transparent if block ~ ~1 ~ #wi:transparent run tp @s ~ ~ ~' for i in range(1,8)])
fn('spell/11','execute if score @s wi.mode matches 1 run return run function wi:lift','function wi:float',hit)
fn('lift',aim,f'execute if score @s wi.witch matches 0 run effect give {target} levitation 2 0 true',
   f'execute if score @s wi.witch matches 0 run effect give {target} slow_falling 10 0 true',
   f'execute if score @s wi.witch matches 1 run effect give {target} levitation 4 6 true',hit)
fn('float','execute store result score @s wi.abyss run data get entity @s Pos[1] 10',
   'tag @s add wi.float','scoreboard players set @s wi.fly 100','scoreboard players set @s wi.spin 0',
   'effect give @s slow_falling 10 0 true',
   'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.fly 300',
   note('漂浮 · 空格上升，潜行下降。到达限高后缓降。','aqua'))
fn('flight','scoreboard players remove @s wi.fly 1','scoreboard players add @s wi.spin 1',
   'execute if score @s wi.spin matches 24.. run scoreboard players set @s wi.spin 0',
   [f'execute if score @s wi.spin matches {j} rotated {j*15-180} 0 positioned ^ ^0.12 ^0.45 run particle minecraft:cloud ~ ~ ~ 0.015 0.015 0.015 0.002 1 normal' for j in range(0,24,2)],
   'execute if score @s wi.spin matches 0 run particle minecraft:small_gust ~ ~0.08 ~ 0 0 0 0 1 normal')
fn('land','tag @s remove wi.float','scoreboard players set @s wi.fly 0','effect give @s slow_falling 3 0 true')
fn('spell/12','execute if score @s wi.witch matches 1 run return run function wi:transpose',
   'function wi:aim','tag @s add wi.op_scan','function wi:detect',note('千里眼 · 私密高亮 2 秒','aqua'),hit)
fn('transpose','tag @s add wi.op_move',stop('unless score @s wi.hit matches 1','请瞄准同维度的高亮角色。'))
fn('survey','scoreboard players remove @s wi.optics 1','execute if score @s wi.pick matches 12 run function wi:detect')
fn('detect','tag @s add wi.focus','execute as @a[tag=wi.actor,tag=!wi.focus,tag=!wi.dm,gamemode=!spectator,distance=..32] at @s anchored eyes facing entity @a[tag=wi.focus,limit=1] eyes anchored feet positioned ^ ^ ^1 rotated as @s positioned ^ ^ ^-1 if entity @s[distance=..0.20] at @s run function wi:sight','tag @s remove wi.focus')
fn('watch','scoreboard players set @a[tag=wi.focus] wi.see 0','execute if entity @a[tag=wi.focus,scores={wi.pick=12}] run tag @s add wi.op_seen')
if 'luck' in stats:fn('photo','tag @s add wi.op_photo')
else:fn('photo','tag @s add wi.caster','function wi:aim','tag @s add wi.op_photo','function wi:cleanup')
# One action in both forms. Direct aim takes precedence over props, then self.
fn('spell/13','function wi:aim',
   'execute if entity @e[tag=wi.target,tag=wi.corpse] run return run function wi:treat/dead',
   f'execute if entity {target} run return run function wi:treat/target',
   'execute if entity @e[tag=wi.broken,distance=..3] run return run function wi:repair',
   stop('if score @s wi.witch matches 1','对准角色或靠近损坏物。'),
   'function wi:treat/heal',hit)
fn('treat/dead',hit,note('没有心跳。回应你的声音来自自己体内。','dark_red'),'function wi:hook/corpse')
def health_snapshot(field):
    return f'execute if score @s wi.witch matches 0 if entity @e[tag=wi.target,tag=wi.player,tag=!wi.bot,tag=!wi.out,limit=1] store result score @s wi.{field} run data get entity {target} Health 100'
fn('treat/target',([health_snapshot('ghp0')] if 'gheal' in obj else []),
   f'execute if score @s wi.witch matches 0 as {target} at @s run function wi:treat/heal',
   ([health_snapshot('ghp1'),'execute if score @s wi.witch matches 0 unless entity @s[tag=wi.target] if entity @e[tag=wi.target,tag=wi.player,tag=!wi.bot,tag=!wi.out,limit=1] if score @s wi.ghp1 > @s wi.ghp0 run function wi:grade/heal'] if 'gheal' in obj else []),
   f'execute if score @s wi.witch matches 1 as {target} at @s run function wi:treat/harm',hit)
fn('treat/heal','function wi:cure','tag @s add wi.op_heal',fx('heart'))
fn('treat/harm','effect give @s slowness 5 1 true','effect give @s weakness 5 0 true','effect give @s blindness 5 0 true','effect give @s wither 2 0 true',dmg(10),fx('witch'))
bad=['poison','wither','slowness','weakness','blindness','darkness','nausea','hunger','mining_fatigue']
fn('cure',['effect clear @s '+e for e in bad],'tag @s remove wi.weak')

# Only trace after the angle test, so idle players never walk a 48-block ray.
fn('sight','scoreboard players set @s wi.sight 100',
   'execute anchored eyes facing entity @a[tag=wi.focus,limit=1] eyes positioned ^ ^ ^0.15 anchored feet run function wi:sight/step')
fn('sight/step','execute unless block ~ ~ ~ #wi:transparent run return 0',
   'execute positioned ~-0.5 ~-0.5 ~-0.5 if entity @a[tag=wi.focus,dx=0,dy=0,dz=0] run return run function wi:watch',
   'scoreboard players remove @s wi.sight 1','execute if score @s wi.sight matches 1.. positioned ^ ^ ^0.5 run function wi:sight/step')
fn('locations','tag @s add wi.focus',note('匿名坐标 · 已加载的角色','aqua'),
   'execute as @e[tag=wi.actor,tag=!wi.focus,tag=!wi.out] unless entity @s[gamemode=spectator] run function wi:locations/one',
   'tag @s remove wi.focus')
fn('locations/one',[f'execute store result storage wi:mem loc.{k} int 1 run data get entity @s Pos[{i}]' for i,k in enumerate('xyz')],
   'function wi:locations/show with storage wi:mem loc')
fn('locations/show','$tellraw @a[tag=wi.focus] {"text":"◇   $(x)   $(y)   $(z)","color":"aqua"}')
# Marked set pieces retain a tag for map logic. One activation per prop.
for name,tag,done,msg in [('reveal','hidden','revealed','颜料勾出了被擦去的痕迹。'),('repair','broken','fixed','裂纹消失了。')]:
    prop=f'@e[tag=wi.{tag},distance=..3,sort=nearest,limit=1]'
    fn(name,stop('unless entity '+prop,'请靠近对应物件。'),
       'execute if score @s wi.witch matches 0 run clear @s minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}] 1' if name=='reveal' else '',
       note(msg,'aqua'),f'execute if data entity {prop} CustomName run '+say({'nbt':'CustomName','entity':prop,'interpret':True}),
       f'execute at {prop} run '+fx('splash' if name=='reveal' else 'happy_villager'),
       f'tag {prop} add wi.{done}',f'tag {prop} remove wi.{tag}',hit)
# LastDeathLocation persists after the respawn screen. Do not store names or the attacker's identity.
fn('memory/write','data remove storage wi:mem death',
   [f'data modify storage wi:mem death.{k} set from entity @s LastDeathLocation.pos[{i}]' for i,k in enumerate('xyz')],
   'data modify storage wi:mem death.dim set from entity @s LastDeathLocation.dimension',
   'execute if score @s wi.why matches 0 if score @s wi.killer matches 1.. run scoreboard players set @s wi.why 3',
   'execute store result storage wi:mem death.why int 1 run scoreboard players get @s wi.why',
   'execute if data storage wi:mem death.dim run function wi:memory/spawn with storage wi:mem death',
   'scoreboard players set @s wi.why 0')
fn('memory/spawn','$execute in $(dim) positioned $(x) $(y) $(z) if loaded ~ ~ ~ run summon minecraft:marker ~ ~ ~ {Tags:["wi.memory","wi.why$(why)"]}')
echo_causes=[
 '残影在这里断掉了。死因不明。','最后是火焰吞没了视野。','风声突然停了。是坠落。','近处传来一声闷响，视野猛地一歪。是近身打击。',
 '一声枪响压过了所有声音。最后留下的是枪伤。','空气像玻璃一样碎开。最后一击带着魔力。','水面越来越远，最后一口气化成了气泡。是溺水。',
 '尖锐的破空声过后，有什么刺进了身体。是投射物。','白光一闪，冲击把四周的声音都震散了。是爆炸。','胸口被紧紧压住，连吸气的空隙也没有。是窒息或挤压。',
 '黑色的斑痕沿着手臂蔓延，心跳一点点消失。是凋零。','胃里空得发疼，最后连站起来的力气也没了。是饥饿。','睫毛上结了一层霜。最后的感觉是刺骨的冷。是冻伤。',
 '舌尖发麻，苦味漫上喉咙。最后一击来自毒素。']
fn('recall','tag @e[tag=wi.memory,distance=..3,sort=nearest,limit=1] add wi.echo',
   [f'execute if entity @e[tag=wi.echo,tag=wi.why{i}] run '+note(msg,'aqua') for i,msg in enumerate(echo_causes)],
   'execute if entity @e[tag=wi.echo,tag=wi.poisoned] run '+note('残影里还留着一丝苦味。临终时有中毒迹象。','gray'),
   'execute at @e[tag=wi.echo] run '+fx('soul'),'tag @e[tag=wi.echo] remove wi.echo',hit)
