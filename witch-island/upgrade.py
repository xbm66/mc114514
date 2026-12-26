# A short effect lease prevents orphaned buffs. A long night vision lease avoids the blinking tail.
perks=dict(hp='resistance',fit='haste',agi='speed',sense='night_vision',mag='conduit_power',luck='luck')
fn('buff/sync',
   'execute if entity @s[tag=wi.eyes] unless score @s wi.pick matches 12 run function wi:buff/noeyes',
   'execute if score @s wi.pick matches 12 run function wi:buff/eyes',
   ['execute if score @s wi.mind matches 20 run tag @s add wi.justice',
    'execute unless score @s wi.mind matches 20 run tag @s remove wi.justice',
    'execute if score @s wi.agi matches 20 if score @s wi.pick matches 1 run effect give @s speed 3 1 true',
    'execute if score @s wi.luck matches 20 if score @s wi.pick matches 8 run effect give @s luck 3 1 true',
    'execute if score @s wi.hp matches 20 if score @s wi.pick matches 10 if score @s wi.witch matches 1 run effect give @s resistance 3 1 true',
    'execute if score @s wi.sense matches 20 if score @s wi.pick matches 12 run tag @s add wi.magicSight',
    'execute unless score @s wi.sense matches 20 run tag @s remove wi.magicSight',
    'execute unless score @s wi.pick matches 12 run tag @s remove wi.magicSight'] if 'luck' in stats else [],
   [f'execute if score @s wi.{k} matches 20 run effect give @s {effect} {18 if k=="sense" else 3} 0 true' for k,effect in perks.items()] if 'luck' in stats else [],
   'execute if score @s wi.pick matches 8 run effect give @s luck 3 0 true',
   'execute if score @s wi.pick matches 4 if score @s wi.witch matches 0 unless entity @s[tag=wi.painted] run function wi:paint',
   'execute if score @s wi.pick matches 4 run tag @s add wi.painted',
   'execute if score @s wi.pick matches 1 run effect give @s minecraft:speed 3 0 true',
   'execute unless score @s wi.pick matches 12 run scoreboard players set @s wi.optics 0',
   'execute if score @s wi.witch matches 1 run tag @s add wi.crimson',
   'execute unless score @s wi.witch matches 1 run tag @s remove wi.crimson')
fn('buff/eyes','execute unless entity @s[tag=wi.eyes] run function wi:camera',
   'tag @s add wi.eyes',
   'execute unless data entity @s active_effects[{id:"minecraft:night_vision",duration:-1}] run effect give @s night_vision 18 0 true')
fn('buff/noeyes','execute store result score @s wi.tmp run data get entity @s active_effects[{id:"minecraft:night_vision"}].duration',
   'execute if score @s wi.tmp matches 1..360 run effect clear @s night_vision','tag @s remove wi.eyes')
fn('buff/clear','tag @s remove wi.justice','tag @s remove wi.magicSight',
   [f'execute if score @s wi.{k} matches 20 run effect clear @s {effect}' for k,effect in perks.items()] if 'luck' in stats else [],'execute if entity @s[tag=wi.eyes] run function wi:buff/noeyes',
   'tag @s remove wi.crimson','execute if entity @s[tag=wi.float] run function wi:land')
camera='minecraft:carrot_on_a_stick[minecraft:item_model="wi:camera",minecraft:custom_data={wi_camera:1b},minecraft:custom_name={text:"千里眼 · 旅途相机",color:"gold",italic:false},minecraft:lore=[{text:"瞄准拍照，潜行自拍 · 15 MP",color:"gray",italic:false},{text:"照片可交给同伴。右键定位照片中的人 2 秒。",color:"aqua",italic:false}]]'
fn('camera',f'execute unless items entity @s inventory.* minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] unless items entity @s hotbar.* minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] unless items entity @s weapon.offhand minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] run give @s {camera}')
fn('camera/shoot',stop('unless score @s wi.pick matches 12','只有千里眼可以拍摄。'),
   stop('if score @s wi.witch matches 1','完全魔女请从菜单查看匿名坐标。'),
   stop('if score @s wi.hush matches 1..','禁魔中'),stop('if entity @s[tag=wi.blocked]','禁闭期间不能拍照。'),
   stop('if score @s wi.cd12 matches 1..','相机正在冷却。'),['execute if score @s wi.mp matches ..14 run return run function wi:mana/empty'] if 'fatigue' in obj else [],stop('if score @s wi.mp matches ..14','需要 15 MP。'),
   'scoreboard players set @s wi.hit 0','function wi:photo','execute unless score @s wi.hit matches 1 run return 0',
   'scoreboard players set @s wi.paid 15','function wi:pay/12','playsound minecraft:block.lever.click player @s ~ ~ ~ 0.7 1.5',note('照片已冲印，交给同伴主手右键翻看。','aqua'))

