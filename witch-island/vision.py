# Personal passive sight. All state and messages belong to the observing student.
held='if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{wi_wand:1b,wi_spell:8}]'
ready='if entity @s[tag=wi.player,tag=!wi.out,tag=!wi.blocked,tag=!wi.exchange,gamemode=!spectator,scores={wi.pick=8,wi.witch=0}] if dimension minecraft:overworld if score #phase wi.sys matches 1..2 unless score @s wi.hush matches 1.. '+held
scenes=[
 (-27,109,-131,8,'冰窟','冷得要命。明明没有风，角落里的冰屑却在打转。也许冰下藏着什么。'),
 (-4,108,-29,7,'焚化炉','热浪扑到脸上。焦味里夹着一点甜，像烧糊的糖。'),
 (-24,108,-62,7,'地下密室','墙里传来笃、笃两声。你屏住呼吸，那边也停了。'),
 (28,157,-42,5,'阁楼','雨点贴着屋瓦滚过去。地板上有一道被反复拖动的痕迹。'),
 (14,141,-9,6,'画室','画布上的颜色还湿着。你退开一步，画里的人似乎也退了一步。'),
 (-5,138,-63,9,'藏书区','纸张泛黄，书脊上却有一小块被手指磨得发亮。'),
 (-31,130,-6,8,'医务室','消毒水的味道钻进鼻子。枕头上有个浅窝，像刚有人起身。'),
 (-17,125,7,6,'药柜旁','脚下偶尔传来玻璃瓶碰撞的脆响。'),
 (-3,137,-59,8,'图书室','满屋的纸页声忽然停了。你回过头，身后并没有人。'),
 (-2,137,-2,6,'放映室','银幕还没亮，墙上先闪过一格没有人脸的合影。'),
 (-15,125,-36,3,'大厅','脚步声在大厅里兜了一圈，回来时多了一双。'),
 (26.5,125,85.5,9,'花田西林','花香到了树下就断了。风把一张揉皱的纸吹过你的鞋尖。'),
 (-7,125,-67,10,'食堂','勺子碰着碗沿，几个人笑作一团。你眨了眨眼，椅子全空了。'),
 (-3,125,-21,9,'中庭','水池边有一串湿脚印。奇怪的是，脚尖都朝着水里。'),
 (131,125,-42,14,'热气球','吊篮摇了一下。有人在耳边说，落地以后别忘了回头看。'),
 (87,126,102,12,'花田','蜜蜂贴着花心打转，远处像是有人在哼歌。'),
 (-43,126,-68,7,'火精之室','炉火熄灭很久了，书页摸起来却暖烘烘的。'),
 (-43,126,-88,7,'水精之室','水声从书架背后传来。地上干干净净，没有水。'),
 (-43,126,-108,7,'地精之室','泥土的气味里混着旧纸的霉味。墙角积了一小堆灰。')]

scene_tests=[]
for index,(x,y,z,radius,title,body) in enumerate(scenes,1):
    scene_tests.append(f'execute positioned {x} {y} {z} if entity @s[distance=..{radius}] run return run scoreboard players set @s wi.scene {index}')
# Match the same seven underground volumes used by evening attendance.
for room in range(1,8):
    scenes.append((0,0,0,0,f'0{room} 号牢房','枕边有人用指甲刻下几道短线。最后一道只划了一半。'))
    scene_tests.insert(0,f'execute if entity {inside(room)} run return run scoreboard players set @s wi.scene {len(scenes)}')
fn('vision/locate',scene_tests,'scoreboard players set @s wi.scene 0')
fn('vision/room',[f'execute if score @s wi.scene matches {i} run '+note('幻视 · '+title+'　'+body,'light_purple') for i,(_,_,_,_,title,body) in enumerate(scenes,1)])
# Reuse the exact eligibility checks of personal particles, including unissued task locks.
detect=[]
for path in ('field/pulse','kitchen/glow','duo/glow','aj/glow'):
    for cmd in files['data/wi/function/'+path+'.mcfunction'].splitlines():
        if ' run particle ' not in cmd or 'force @s' not in cmd:continue
        prefix=cmd.split(' run particle ')[0]
        if 'wi.pick matches 12 ' in prefix:continue
        detect.append(prefix+' run return run scoreboard players set @s wi.nearby 1')
ice='if score @s wi.firearm matches 0 positioned -27.5 109.3 -132.5'
fn('vision/detect','scoreboard players set @s wi.nearby 0',
   'execute '+ice+' if entity @s[distance=..7] run return run scoreboard players set @s wi.nearby 3',
   'execute if entity @e[tag=wi.memory,distance=..6] run return run scoreboard players set @s wi.nearby 2',
   'execute if entity @e[type=item,distance=..5] run return run scoreboard players set @s wi.nearby 1',detect)
black='particle minecraft:dust{color:[0.025f,0.015f,0.04f],scale:1.35f} ~ ~ ~ 0.07 0.08 0.07 0 12 force @s'
fn('vision/scan','scoreboard players set @s wi.vision 1','scoreboard players remove @s wi.mp 2',
   'scoreboard players add @s wi.vtime 1',
   'execute if score @s wi.vtime matches 10.. run function wi:vision/strain',
   'function wi:vision/locate','execute unless score @s wi.scene = @s wi.lastscene run function wi:vision/room',
   'scoreboard players operation @s wi.lastscene = @s wi.scene','function wi:vision/detect',
   'execute if score @s wi.nearby matches 3 positioned -27.5 109.3 -132.5 run '+black,
   'execute at @e[tag=wi.memory,distance=..6] positioned ~ ~0.6 ~ run '+black,
   ['execute if score @s wi.nearby matches '+str(i)+' unless score @s wi.nearby = @s wi.lastnear run '+note(msg,'aqua') for i,msg in enumerate([
      '附近有东西引起了你的注意。换放大镜找一找，或看看脚下。','周围有人留下了残影。靠近黑点，持杖右键。','冰层里有一小团黑影。靠近它，持杖右键。'],1)],
   'scoreboard players operation @s wi.lastnear = @s wi.nearby')
fn('vision/strain','scoreboard players set @s wi.vtime 0','scoreboard players set @s wi.inc 10','function wi:spell_corrupt')
fn('vision/tick','execute if score @s wi.whisper matches 1.. run scoreboard players remove @s wi.whisper 1',
   'execute '+ready+' run return run function wi:vision/hold',
   'scoreboard players set @s wi.vision 0','scoreboard players set @s wi.lastscene 0','scoreboard players set @s wi.lastnear 0')
fn('vision/hold','scoreboard players set @s wi.regen 0',
   'execute if score @s wi.mp matches 2.. run return run function wi:vision/scan',
   'execute if score @s wi.vision matches 2 run return 0','scoreboard players set @s wi.vision 2',
   'function wi:mana/empty',note('幻视中断。请收起手杖恢复魔力。','red'))
fragments=[
 ('一支钢笔滚到桌沿。她伸手去接，袖口蹭了一道蓝墨。','她把折歪的纸鹤拆开，沿着旧折痕又折了一遍。'),
 ('她夹好书签。走出两步，又回来把书脊推齐。','借阅卡的背面，铅笔画了一只睡在书上的猫。'),
 ('快门响了两次。第一张拍糊了，第二张只剩下一阵笑声。','她朝镜头外摆摆手，低声说「再靠近一点，光正好。」'),
 ('她把烤焦的一面翻到底下，吹着手指，装作什么都没发生。','锅盖掀开一条缝。她偷尝了一口，悄悄又加了半勺糖。')]
past=[
 ('阿基每晚都要替七个人核对名字。今晚，她的笔尖停在了第八行。','有人来借怀表。她笑着说坏了，等门关上，才把表从袖口里取出来。','那只兔子的耳朵缝过两回。她把针脚藏在绒毛里，说这样就看不出它丢过。','她练习了三遍「明天见」。第四遍，她对着一把空椅子说了声「对不起」。'),
 ('雪莉把借期延到了毕业那天。借书的人早就走了，她还在慢慢削铅笔。','一滴墨落在照片的白边上。她急忙用袖口去擦，偏把两个人的手染在了一起。','放映室的门缝里塞着一张纸条。上面是她的字：书还在老地方，我也是。','她把五张碎纸拼到天亮。最后一处空白，刚好够写下一个人的名字。'),
 ('溯源给每个人都拍了单人照。轮到自己，她把相机递向图书室门口，那里已经没人了。','唱针跳过一小段杂音。她把它拨回去，杂音里有人轻轻喊了一声「雪莉」。','她在合照背面写下日期，想了想，又把年份涂黑了。','一封信从相册里滑出来。封口没粘，第一行「上次的事」后面，什么也没写。'),
 ('小白米在橱柜门里画了七个圈。每回来一个人吃饭，她就擦掉一个。','她把最甜的一勺蜂蜜留在瓶底，说做毕业蛋糕那天，谁也不许偷吃。','夜里有人轻轻敲了三下厨房的门。她没问名字，只把热牛奶从门缝递了出去。','她端着蛋糕练习说「恭喜毕业」。蜡烛烧短了一截，那句话还是没说完。')]
for i,pair in enumerate(fragments,8):
    pool=pair+past[i-8]
    # Private random starting point, then a complete cycle before repeats.
    key=f'wi.mem{i}'
    fn(f'vision/npc{i}',
       f'execute unless score @s {key} matches 1..{len(pool)} store result score @s {key} run random value 1..{len(pool)}',
       [f'execute if score @s {key} matches {k} run '+note('记忆碎片 · '+line,'light_purple') for k,line in enumerate(pool,1)],
       f'scoreboard players add @s {key} 1',
       f'execute if score @s {key} matches {len(pool)+1}.. run scoreboard players set @s {key} 1',
       'scoreboard players set @s wi.whisper 3')
fn('vision/use','execute unless '+held.removeprefix('if ')+' run return run '+note('请主手拿起幻视手杖。'),
   'execute '+ready+' run function wi:vision/read')
fn('vision/read','execute if score @s wi.vision matches 0 run function wi:vision/hold',
   'execute unless score @s wi.vision matches 1 run return 0',
   'execute '+ice+' if entity @s[distance=..2.5] at @s run return run function wi:vision/ice',
   'function wi:aim',
   'execute if entity @a[tag=wi.target,tag=wi.staff] if score @s wi.whisper matches 1.. run return 0',
   [f'execute if entity @a[tag=wi.target,tag=wi.staff,tag=wi.n{i}] run return run function wi:vision/npc{i}' for i in range(8,12)],
   'execute if entity @e[tag=wi.memory,distance=..3] run return run function wi:recall',
   note('只听见自己的呼吸。靠近黑点，或瞄准工作人员再试。','gray'))
fn('vision/ice',[f'execute positioned -27.5 109.3 -132.5 if entity @s[distance={k/10}..] at @s anchored eyes facing -27.5 109.3 -132.5 positioned ^ ^ ^{k/10} unless block ~ ~ ~ #wi:transparent run return run '+note('冰层挡住了视线，绕到黑影这一侧。') for k in range(2,26,2)],
   'function wi:gun/find')
