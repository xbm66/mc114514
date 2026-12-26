"""Freeze the individual result. Publish the optional chair verdict after the last title."""
personal={0:'尚未评审',1:'获准毕业',2:'留岛观察',3:'高危留置',4:'未能赴约',5:'完全魔女化',6:'有死亡或禁闭记录',7:'侵蚀检测未通过',9:'优秀毕业生'}
away=[]
for i in range(1,8):
    for field,key in [('personal','abs'),('grade','mark')]:
        away.append(f'execute if score @s wi.seat matches {i} run scoreboard players operation #{key}{i} wi.sys = @s wi.{field}')
fn('offline/leave','execute unless score #phase wi.sys matches 1..4 run return 0',
   'execute unless entity @s[tag=wi.player,tag=!wi.bot,scores={wi.seat=1..7}] run return 0',
   'execute unless score #phase wi.sys matches 4 run function wi:final/assess',away,'tag @s add wi.offline')
fn('offline/back','tag @s remove wi.offline','execute if score #phase wi.sys matches 4 run return 0',
   'scoreboard players set @s wi.personal 0',note('已接回本局任务进度。','aqua'))
fn('final/reset',[f'scoreboard players set #{key}{i} wi.sys 0' for i in range(1,8) for key in ('abs','mark')],'scoreboard players set #fact0 wi.sys 0','scoreboard players set #recommended wi.sys 0',
   'data remove storage wi:review epilogue','data remove storage wi:review published')
fn('final/assess','scoreboard players set @s wi.personal 2',
   'execute if score @s wi.grade matches ..39 run scoreboard players set @s wi.personal 3',
   'execute if score @s wi.grade matches 60.. run scoreboard players set @s wi.personal 1',

   'execute if score @s wi.personal matches 1 if score @s wi.grade matches 90.. run scoreboard players set @s wi.personal 9',
   'execute if score @s wi.rot matches 800.. run scoreboard players set @s wi.personal 7',
   'execute if score @s wi.jailed matches 1 run scoreboard players set @s wi.personal 6',
   'execute if score @s wi.dead matches 1.. run scoreboard players set @s wi.personal 6',
   'execute if score @s wi.changed matches 1 run scoreboard players set @s wi.personal 5',
   'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.personal 5',
   'execute if entity @s[tag=wi.out] run scoreboard players set @s wi.personal 4',
   'execute if entity @s[gamemode=spectator] run scoreboard players set @s wi.personal 4')
fn('final/read',stop('unless score #phase wi.sys matches 4','第三晚评审结束后才能查看。'),stop('unless score #ending wi.sys matches 1..','正在核对离岛记录，请稍候。'),
   'function wi:final/private',
   'execute if data storage wi:review published run function wi:final/verdict_read')
verdict=['',tx('【特别终章 · 典狱长点评】 ','gold'),dict(nbt='published',storage='wi:review',interpret=False,color='white')]
fn('final/verdict_read','tellraw @s '+js(verdict))
fn('final/verdict_publish',
   'data modify storage wi:review published set from storage wi:review epilogue',
   'scoreboard players set #credits wi.sys 140',
   'title @a times 10 100 30','title @a subtitle '+js(tx('典狱长的最后一页 · 请看聊天栏','gray')),
   'title @a title '+js(tx('特别终章 · 典狱长点评','gold')),
   'tellraw @a '+js(verdict))
fn('final/private',
   'execute if score #ending wi.sys matches 9 run '+note('全岛 · 第九朵花。所有毕业许可已作废。','dark_red'),
   'execute if score #ending wi.sys matches 10 run '+note('全岛 · 多出来的乘客。离岛人数与登记人数不符。'),
   'execute if score #loop wi.sys matches 1 unless score #loopwait wi.sys matches 1.. run '+note('岛上的日历又翻到了评估第一天。'),
   'execute if score @s wi.route matches 1 run '+note('个人结局 · 风托起了吊篮。你乘热气球离开了岛。'),
   'execute if score @s wi.route matches 3 run '+note('个人结局 · 解缆。你乘船驶离了魔女岛。'),
   'execute if score @s wi.route matches 2 run '+note('个人结局 · 云层之上。你登上了直升机。'),
   'execute if score @s wi.escaped matches 1 run '+note('个人结局 · 离岛契约。你履行了约定，顺利离岛。','light_purple'),
   [f'execute unless score @s wi.escaped matches 1 unless score @s wi.route matches 1.. if score @s wi.personal matches {k} run '+note('个人结局 · '+('个人评审合格' if k==1 else '优秀评审' if k==9 else title),'gold') for k,title in personal.items()],
   ['execute if score @s wi.personal matches '+str(k)+' if score #ending wi.sys matches 6..7 run '+note('毕业许可已签发。','green') for k in (1,9)],
   [f'execute if score #ending wi.sys matches {k} run '+note('全岛 · '+title,'aqua') for k,(title,*_) in enumerate(endings[:8],1)])
fn('final/deliver','execute unless score @s wi.personal matches 1.. run function wi:final/assess',
   'scoreboard players set @s wi.informed 1','function wi:final/read',say(btn('回看结局',389)))
fn('final/freeze','execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/assess',note('个人评审已封存。系统将自动公布结局。'))
dialog('facts','毕业核验 · 仅典狱长',['实际入岛的学生均须通过，且正式毕业蛋糕已经领取。纪念蛋糕无效。','系统按全岛任务、厨房配料和岛上现状决定终幕。'],
       [('查看核验单',607),('回到主持台',400)],back=400)
audit=['scoreboard players set #eligible wi.sys 1','scoreboard players set #complete wi.sys 1','execute as @a[tag=wi.player,tag=!wi.bot,scores={wi.personal=0}] run function wi:final/assess']
for i in range(1,8):
    t=f'@a[tag=wi.player,tag=!wi.bot,scores={{wi.seat={i}}},limit=1]'
    audit.extend([f'execute if entity {t} if score {t} wi.{stat} matches 1.. run scoreboard players set #eligible wi.sys 0' for stat in ('dead','changed','witch')])
    audit.extend([f'execute if entity {t} unless score {t} wi.grade matches 90.. run scoreboard players set #complete wi.sys 0',
                  f'execute unless entity {t} unless score #mark{i} wi.sys matches 90.. run scoreboard players set #complete wi.sys 0',
                  f'execute if score #joined{i} wi.sys matches 1 unless entity {t} unless score #abs{i} wi.sys matches 1 unless score #abs{i} wi.sys matches 9 run scoreboard players set #eligible wi.sys 0',
                  f'execute if score #joined{i} wi.sys matches 1 unless entity {t} run '+say(tx(f'0{i} · 离线封存　'),dict(score=dict(name=f'#mark{i}',objective='wi.sys')),tx(' 分')),
                  f'execute if entity {t} unless score {t} wi.personal matches 1 unless score {t} wi.personal matches 9 run scoreboard players set #eligible wi.sys 0'])
    audit.extend([f'execute if entity {t} if score {t} wi.personal matches {k} run '+note(f'0{i} · '+('个人合格' if k==1 else '优秀' if k==9 else label),'green' if k in (1,9) else 'red') for k,label in personal.items()])
audit.extend(['execute '+' '.join(f'unless score #joined{i} wi.sys matches 1' for i in range(1,8))+' run scoreboard players set #eligible wi.sys 0','function wi:aj/scan',
    'execute unless score #baked wi.sys matches 1 run scoreboard players set #eligible wi.sys 0',
    'execute unless score #baked wi.sys matches 1 run '+note('没有正式毕业蛋糕 · 延毕。','red'),
    'execute if score #baked wi.sys matches 1 run '+note('毕业蛋糕已出炉。','green'),
    'execute unless score #feast wi.sys matches 1 run scoreboard players set #complete wi.sys 0',
    'execute unless score #feast wi.sys matches 1 run '+note('蛋糕出炉时，大家没有带齐四种特殊配料。')])
for j,person in enumerate(staff[:4]):
    for key,label in [('dailyline','日常'),('line','好感'),('quest','委托')]:
        test=f'unless score #{key}{j} wi.sys '+('= #round wi.sys' if key=='quest' else 'matches 1')
        audit.extend([f'execute {test} run scoreboard players set #complete wi.sys 0',f'execute {test} run '+note(person+' · '+label+'尚未完成。','gray')])
fn('final/audit',audit,
   'scoreboard players set #finalAJ wi.sys 0',
   'execute unless score #ajDead wi.sys matches 1 unless score #lostNpc8 wi.sys matches 1 if entity @a[tag=wi.staff,tag=wi.n8,tag=!wi.out,tag=!wi.fallen,tag=!wi.bot,scores={wi.seat=8},nbt=!{Health:0.0f}] run scoreboard players operation #finalAJ wi.sys = #aj wi.sys',
   'scoreboard players set #recommended wi.sys 3',
   'execute if score #eligible wi.sys matches 1 run scoreboard players set #recommended wi.sys 6',
   'execute if score #eligible wi.sys matches 1 if score #finalAJ wi.sys matches 0 if score #complete wi.sys matches 1 run scoreboard players set #recommended wi.sys 7',
   'execute if score #eligible wi.sys matches 1 if score #finalAJ wi.sys matches 1 run scoreboard players set #recommended wi.sys 10',
   [f'execute if score #recommended wi.sys matches {k} run '+note('建议 · '+label) for k,label in [(3,'明日再见'),(6,'顺利毕业'),(7,'完美毕业'),(10,'意外放行')]],say(btn('返回核验',600)))
fn('final/menu','execute unless entity @s[tag=wi.dm,tag=wi.staff,tag=!wi.out,scores={wi.seat=12}] run return 0',
   stop('unless score #phase wi.sys matches 4','最终评审结束后开放核验。'),stop('if score #ending wi.sys matches 1..','结局已封存。'),
   route(607,'final/audit'),route(608,'final/suggest'),'dialog show @s wi:facts')
fn('final/suggest','function wi:final/audit',[f'execute if score #recommended wi.sys matches {k} run return run function wi:ending/ask{i}' for k,i in [(3,2),(6,5),(7,6),(10,8)]])
fn('final/loop','scoreboard players set #loop wi.sys 1','scoreboard players set #loopwait wi.sys 160')
fn('final/echo','scoreboard players remove #loopwait wi.sys 1','execute unless score #loopwait wi.sys matches 0 run return 0',
   'scoreboard players set #credits wi.sys 140','title @a times 10 100 30','title @a title '+js(tx('第一天 · 还剩三天','light_purple')),
   'title @a subtitle '+js(tx('「今天是综合评测的第一天。」','gray')),
   'tellraw @a '+js(tx('食堂门口贴着一张新通知。距离综合评测结束，还有三天。','light_purple')),
   'tellraw @a[tag=wi.dm] '+js(tx('轮回尾声播放中。记录保留，复盘后由你决定何时重开。','gold')))
