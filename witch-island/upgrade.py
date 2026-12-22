# A short effect lease prevents orphaned buffs. A long night vision lease avoids the blinking tail.
fn('buff/sync',
   'execute if score @s wi.pick matches 8 run effect give @s luck 3 0 true',
   'execute if score @s wi.pick matches 4 unless entity @s[tag=wi.painted] run function wi:paint',
   'execute if score @s wi.pick matches 4 run tag @s add wi.painted',
   'execute if score @s wi.pick matches 1 run effect give @s minecraft:speed 3 0 true',
   'execute if score @s wi.pick matches 12 run function wi:buff/eyes',
   'execute if entity @s[tag=wi.eyes] unless score @s wi.pick matches 12 run function wi:buff/noeyes',
   'execute unless score @s wi.pick matches 12 run scoreboard players set @s wi.optics 0',
   'execute if score @s wi.witch matches 1 run tag @s add wi.crimson',
   'execute unless score @s wi.witch matches 1 run tag @s remove wi.crimson')
fn('buff/eyes','execute unless entity @s[tag=wi.eyes] run function wi:camera',
   'tag @s add wi.eyes',
   'execute unless data entity @s active_effects[{id:"minecraft:night_vision",duration:-1}] run effect give @s night_vision 18 0 true')
fn('buff/noeyes','execute store result score @s wi.tmp run data get entity @s active_effects[{id:"minecraft:night_vision"}].duration',
   'execute if score @s wi.tmp matches 1..360 run effect clear @s night_vision','tag @s remove wi.eyes')
fn('buff/clear','execute if entity @s[tag=wi.eyes] run function wi:buff/noeyes',
   'tag @s remove wi.crimson','execute if entity @s[tag=wi.float] run function wi:land')
camera='minecraft:carrot_on_a_stick[minecraft:item_model="wi:camera",minecraft:custom_data={wi_camera:1b},minecraft:custom_name={text:"千里眼 · 旅途相机",color:"gold",italic:false},minecraft:lore=[{text:"瞄准拍照，空拍为自拍 · 15 MP",color:"gray",italic:false},{text:"照片可交给同伴。右键定位照片中的人 2 秒。",color:"aqua",italic:false}]]'
fn('camera',f'execute unless items entity @s inventory.* minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] unless items entity @s hotbar.* minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] unless items entity @s weapon.offhand minecraft:carrot_on_a_stick[minecraft:custom_data~{{wi_camera:1b}}] run give @s {camera}')
fn('camera/shoot',stop('unless score @s wi.pick matches 12','只有千里眼可以拍摄。'),
   stop('if score @s wi.witch matches 1','完全魔女请从菜单查看匿名坐标。'),
   stop('if score @s wi.hush matches 1..','禁魔中'),stop('if entity @s[tag=wi.blocked]','禁闭期间不能拍照。'),
   stop('if score @s wi.cd12 matches 1..','相机正在冷却。'),stop('if score @s wi.mp matches ..14','需要 15 MP。'),
   'scoreboard players set @s wi.hit 0','function wi:photo','execute unless score @s wi.hit matches 1 run return 0',
   'scoreboard players set @s wi.paid 15','function wi:pay/12','playsound minecraft:block.lever.click player @s ~ ~ ~ 0.7 1.5',note('照片已冲印，交给同伴主手右键翻看。','aqua'))

