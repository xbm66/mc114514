# Event layer. No coordinate references. Tags on 4 designated story NPCs: wi.n8 ... wi.n11
def event(key,trigger,conditions,*effects):
    put('data/wi/advancement/'+key+'.json',{'criteria':{'event':{'trigger':'minecraft:'+trigger,'conditions':conditions}},'rewards':{'function':'wi:event/'+key}})
    fn('event/'+key,'advancement revoke @s only wi:'+key,'execute unless entity @s[tag=wi.player,tag=!wi.out] run return 0',*effects)
def identity(t):return {'entity':{'nbt':'{Tags:["wi.'+t+'"]}'}}
for i in range(1,12):
    event('victim_'+str(i),'player_killed_entity',identity('n'+str(i)),
        ['scoreboard players set @s wi.gkill 1'] if 'gkill' in obj else [],
        'execute if score @s wi.witch matches 1 run scoreboard players add @s wi.kills 1',
        'execute if score @s wi.pick matches 1 if score @s wi.witch matches 0 unless score @s wi.victim matches 0 unless score @s wi.victim matches '+str(i)+' run function wi:awaken',
        f'scoreboard players set @s wi.victim {i}',
        'execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 run function wi:awaken' if i==8 else '')
    event('killer_'+str(i),'entity_killed_player',identity('n'+str(i)),f'scoreboard players set @s wi.killer {i}')
event('devour','player_killed_entity',identity('witch'),
      'execute if score @s wi.witch matches 1 run effect give @s instant_health 1 5 true',
      'execute if score @s wi.witch matches 1 run scoreboard players operation @s wi.mp = @s wi.max')
if 'revive' not in obj:event('fatal','entity_killed_player',identity('witch'),'tag @s add wi.perma')
event('burn','entity_killed_player',{'killing_blow':{'tags':[{'id':'minecraft:is_fire','expected':True}]}},
      'scoreboard players set @s wi.why 1','execute if score @s wi.pick matches 9 run scoreboard players add @s wi.fire 1')
event('drop','entity_killed_player',{'killing_blow':{'tags':[{'id':'minecraft:is_fall','expected':True}]}},
      'scoreboard players set @s wi.why 2',[f'execute if score @s wi.fall matches 1.. if score @s wi.mark matches {i} as @a[tag=wi.player,tag=!wi.out,scores={{wi.slot={i},wi.pick=10,wi.witch=0}}] at @s run function wi:awaken' for i in range(1,8)])
fn('afterdeath',
   'execute if score @s wi.witch matches 1 run return 0',
   'execute if score @s wi.pick matches 2 if score @s wi.killer matches 1.. if score @s wi.killer = @s wi.prevkill run function wi:awaken',
   'scoreboard players operation @s wi.prevkill = @s wi.killer','scoreboard players set @s wi.killer 0',
   'execute if score @s wi.pick matches 9 if score @s wi.fire matches 2.. run function wi:awaken')
fn('hook/aj_dead','scoreboard players set #ajDead wi.sys 1')
fn('event/zero','tag @s add wi.zero','execute if entity @s[tag=wi.vision] run function wi:awaken')
fn('hook/watch','execute unless entity @s[tag=wi.player,tag=!wi.out,scores={wi.pick=8,wi.witch=0}] run return 0',
   'tag @s add wi.vision',note('水滴向上飞回了指尖。第三晚的钟声还没散，牢门就在清晨打开了。','aqua'),
   'execute if entity @s[tag=wi.zero] run function wi:awaken')
for name,i in [('echo_dead',7),('summit',11),('furnace',12),('corpse',13)]:
    fn('hook/'+name,f'execute if entity @s[tag=wi.player,tag=!wi.out,scores={{wi.pick={i},wi.witch=0}}] run function wi:awaken')
fn('hook/painting','execute unless entity @s[tag=wi.player,tag=!wi.out,scores={wi.pick=4,wi.witch=0}] run return 0',
   'execute store result score @s wi.tmp run clear @s minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}] 0',
   stop('if score @s wi.tmp matches ..11','还需要更多颜料。'),
   'clear @s minecraft:cyan_dye[minecraft:custom_data~{wi_paint:1b}] 12','function wi:awaken')
fn('dusk','scoreboard players operation #closed wi.sys = #day wi.sys','execute as @a[tag=wi.witch,tag=!wi.out,scores={wi.kills=0}] at @s run function wi:out')
fn('test/dummy','execute if entity @s[type=player] run return run tag @s add wi.spawn',
   'execute positioned ^ ^ ^3 run summon minecraft:mannequin ~ ~ ~ {Tags:["wi.actor","wi.test"],immovable:0b,CustomName:{text:"试招假人"}}')
fn('test/remove','tag @a[tag=wi.bot] add wi.remove','kill @e[tag=wi.test,type=minecraft:marker]','kill @e[tag=wi.test,type=minecraft:mannequin]','kill @e[tag=wi.test,type=minecraft:villager]')
fn('test/refresh',[f'scoreboard players set @s wi.cd{i} 0' for i in range(1,14)],'scoreboard players operation @s wi.mp = @s wi.max','function wi:wand')
# Operator-only session switcher for test worlds, subject to the same unique seat lock.
for i in range(1,14):
    fn('test/'+str(i),stop('unless entity @s[tag=wi.player,tag=!wi.out,tag=!wi.exchange]','请先登记车卡并退出互换。'),
       stop(f'unless score @s wi.pick matches {i} if score #p{i} wi.sys matches 1','目标能力已被占用。'),
       [f'execute if score @s wi.pick matches {j} run scoreboard players set #p{j} wi.sys 0' for j in range(1,14)],
       [f'execute if score @s wi.pick matches {j} run clear @s {wand_test(j)} 1' for j in range(1,14) if i!=j],
       'execute if entity @s[tag=wi.float] run function wi:land',f'scoreboard players set @s wi.pick {i}',f'scoreboard players set #p{i} wi.sys 1',
       'tag @s remove wi.witch','tag @s remove wi.pending','scoreboard players set @s wi.witch 0',
       'scoreboard players set @s wi.rot 0','scoreboard players set @s wi.mode 0','function wi:buff/sync','function wi:test/refresh','function wi:menu')
# Actual event swap preserves resources and cooldowns, unlike the test shortcut.
for i in range(1,14):
    fn(f'hook/change/{i}',
       'execute unless entity @s[tag=wi.player,tag=!wi.out,tag=!wi.exchange,scores={wi.witch=0}] run return 0',
       stop(f'if score #p{i} wi.sys matches 1','该魔法已被占用。'),
       [f'execute if score @s wi.pick matches {j} run scoreboard players set #p{j} wi.sys 0' for j in range(1,14)],
       f'scoreboard players set #p{i} wi.sys 1',f'scoreboard players set @s wi.pick {i}',
       'scoreboard players set @s wi.mode 0','scoreboard players set @s wi.hold 0','scoreboard players set @s wi.fly 0',
       'tag @s remove wi.pending','scoreboard players set @s wi.see 0',
       [f'execute if score @s wi.slot matches {j} run data remove storage wi:mem r{j}' for j in range(1,8)],
       'function wi:buff/sync',note('固有魔法已改写 · '+spells[i],'light_purple'),'function wi:menu')
# Optional arrival points survive a new round. Save only positions set by an operator.
for key,name in [('ward','医务室'),('jail','禁闭室')]:
    fn('set/'+key,'execute unless entity @s[type=player] run return 0',
       f'data modify storage wi:map {key} set value {{}}',
       [f'data modify storage wi:map {key}.{field} set from entity @s {path}' for field,path in [('x','Pos[0]'),('y','Pos[1]'),('z','Pos[2]'),('dim','Dimension')]],
       note('已标记 · '+name,'green'))
    fn('go/'+key,f'execute if data storage wi:map {key}.dim run return run function wi:go/point with storage wi:map {key}',
       ['execute if score #hall wi.sys matches 1 run function wi:hall/detain'] if key=='jail' else (['execute if score #hall wi.sys matches 1 in minecraft:overworld run tp @s -22.5 125 3.5 -90 5'] if 'room' in obj else []))
fn('go/point','$execute in $(dim) run tp @s $(x) $(y) $(z)')
fn('set/clear','data remove storage wi:map ward','data remove storage wi:map jail',note('已清除两个传送点。'))
fn('shawl','give @s minecraft:leather_chestplate[minecraft:custom_data={wi_shawl:1b},minecraft:dyed_color=5990754,minecraft:custom_name={text:"褪色披肩",color:"gray",italic:false},minecraft:lore=[{text:"穿在胸甲栏，掩去身边的红雾。",color:"gray"}]]')
fn('dm',say(tx('典狱长  /  第 ','gold'),{'score':{'name':'#day','objective':'wi.sys'}},tx(' 天 · 在线档案','gold')),
   [say({'selector':f'@a[tag=wi.player,scores={{wi.slot={i}}}]'},*[part for key,label in [('pick',' 法术'),('rot',' 侵蚀‰'),('dead',' 死亡'),('witch',' 魔女'),('kills',' 今日猎杀')] for part in [tx(label+' ','gray'),{'score':{'name':f'@a[tag=wi.player,scores={{wi.slot={i}}},limit=1]','objective':'wi.'+key},'color':'aqua'}]]).replace('tellraw @s ',f'execute if entity @a[tag=wi.player,scores={{wi.slot={i}}}] run tellraw @s ',1) for i in range(1,8)],
   'execute if entity @s run dialog clear @s')
# Only unmodified, explicitly whitelisted supplies may be dropped.
fn('disarm','tag @s add wi.op_drop')
# Retaliation uses fire damage with attribution and does not place fire blocks.
event('retaliate','entity_hurt_player',{'damage':{'source_entity':identity('player')['entity'],'blocked':False}},
      'execute if entity @s[tag=wi.hot,scores={wi.pick=9,wi.witch=1}] run function wi:retaliate')
fn('retaliate','tag @s add wi.flare',
   'execute on attacker if entity @s[tag=wi.player,tag=!wi.hot,tag=!wi.flare,tag=!wi.out] run function wi:ignite',
   'tag @s remove wi.flare')
fn('ignite','scoreboard players set @s wi.ember 3',
   'scoreboard players operation @s wi.igniter = @a[tag=wi.flare,limit=1] wi.slot')
fn('ember','scoreboard players remove @s wi.ember 1',fx('small_flame'),
   [f'execute if score @s wi.igniter matches {i} if entity @a[tag=wi.hot,scores={{wi.slot={i}}}] run damage @s 1 minecraft:on_fire by @a[tag=wi.hot,scores={{wi.slot={i}}},limit=1]' for i in range(1,8)])
fn('test/props',[f'summon minecraft:marker ~ ~ ~ {{Tags:["wi.test","wi.{tag}"],CustomName:{{text:"{name}",color:"gold"}}}}' for tag,name in [('memory','一阵风掀起了桌上的纸。'),('hidden','藏在纸背的数字是 07。'),('broken','断开的电路重新接通。')]],note('此处可试幻视、显影和修复。'))
