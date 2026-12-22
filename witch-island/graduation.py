"""Freeze the two private epilogues at final review; DM signs the island ending separately."""
flags=['雪莉与溯源已和解','蛋糕完成且七人同桌','收到有效毕业条例','阿基稳定且未发起挑战','无重大隐患，批准签章','六项同行条件全部核实']
personal=['尚未评审','获准毕业','留岛观察','高危留置','未能赴约','完全魔女化','禁闭记录未消','侵蚀检测未通过','申诉未决','优秀毕业生']
chapters=[('空白页','你没有留下约定。下一次听到铃声，你会先敲哪扇门？'),
 ('第八个名字','阿基把你邀请她同行的那句话，写进了自己的毕业愿望。'),
 ('借阅期之外','雪莉给你留了一张没有到期日的借书证。'),
 ('镜头里的人','溯源把自己也拍进了照片。背面写着你的名字。'),
 ('多一副碗筷','小白米留着你的座位。那一餐，她终于也坐了下来。'),
 ('证人的名字','你的证词被装进档案，和评审印并排留在最后一页。'),
 ('有人记得','有人记得你替他们做过的小事。那些名字没有被擦掉。'),
 ('约定的背面','封蜡上的七个指印，终于和名单一一对上。'),
 ('夹在书里','雪莉把你找回的那一页放回原处，缺口严丝合缝。'),
 ('显影','合照显影了。这一次，你没有错过快门。'),
 ('最后一块蛋糕','你记得那顿饭，也记得把最后一块分给了谁。'),
 ('答卷之外','那次面谈留下的最后一句话，后来被抄进了巡场簿。')]
fn('final/reset',[f'scoreboard players set #fact{i} wi.sys 0' for i in range(len(flags))])
# A completed bond outranks an ordinary commission. Ties use roster order.
choose_story=[]
for key,base,stage in [('task',7,2),('bond',1,3)]:
    choose_story.append('scoreboard players set @s wi.closest -2147483648')
    for k in range(5):
        cond=f'execute if score @s wi.{key}{k} matches {stage}.. if score @s wi.favor{k} > @s wi.closest run '
        choose_story.extend([cond+f'scoreboard players set @s wi.story {base+k}',cond+f'scoreboard players operation @s wi.closest = @s wi.favor{k}'])
fn('final/assess','scoreboard players set @s wi.personal 2',
   'execute if score @s wi.grade matches ..39 run scoreboard players set @s wi.personal 3',
   'execute if score @s wi.grade matches 60.. if score @s wi.ruling matches 0 run scoreboard players set @s wi.personal 1',
   'execute if score @s wi.ruling matches 1 run scoreboard players set @s wi.personal 1',
   'execute if score @s wi.ruling matches 2 run scoreboard players set @s wi.personal 8',
   'execute if score @s wi.personal matches 1 if score @s wi.grade matches 90.. run scoreboard players set @s wi.personal 9',
   'execute if score @s wi.rot matches 800.. run scoreboard players set @s wi.personal 7',
   'execute if score @s wi.jailed matches 1 run scoreboard players set @s wi.personal 6',
   'execute if score @s wi.dead matches 3.. run scoreboard players set @s wi.personal 6',
   'execute if score @s wi.changed matches 1 run scoreboard players set @s wi.personal 5',
   'execute if score @s wi.witch matches 1 run scoreboard players set @s wi.personal 5',
   'execute if entity @s[tag=wi.out] run scoreboard players set @s wi.personal 4',
   'execute if entity @s[gamemode=spectator] run scoreboard players set @s wi.personal 4',
   'scoreboard players set @s wi.story 0','execute if score @s wi.ordinary matches 1.. run scoreboard players set @s wi.story 6',
   choose_story)
fn('final/read',stop('unless score #phase wi.sys matches 4','第三晚评审结束后才能查看。'),stop('unless score #ending wi.sys matches 1..','请等典狱长签署并公布结局。'),
   'function wi:final/private')
fn('final/private',
   [f'execute if score @s wi.personal matches {k} run '+note('个人结局 · '+('个人评审合格' if k==1 else '优秀评审' if k==9 else title),'gold') for k,title in enumerate(personal)],
   ['execute if score @s wi.personal matches '+str(k)+' if score #ending wi.sys matches 6..7 run '+note('毕业许可已签发。','green') for k in (1,9)],
   [f'execute if score @s wi.story matches {k} run '+note('故事结局 · '+title+'  /  '+line,'light_purple') for k,(title,line) in enumerate(chapters)],
   [f'execute if score #ending wi.sys matches {k} run '+note('全岛 · '+title,'aqua') for k,(title,*_) in enumerate(endings,1)])
fn('final/deliver','execute unless score @s wi.personal matches 1.. run function wi:final/assess',
   'scoreboard players set @s wi.informed 1','function wi:final/read',say(btn('回看结局',389)))
fn('final/freeze','execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/assess',note('个人评审与故事已封存。点「毕业核验」逐项检查，再公布全岛结局。'))
dialog('facts','毕业核验 · 仅典狱长',['只勾选实际发生的事件，重复点可撤销。第六项仅影响同行。','先查看核验单，再签署建议结局。'],
       [(label,601+i) for i,label in enumerate(flags)]+[('查看核验单',607),('签署建议结局',608)],back=400)
audit=['scoreboard players set #eligible wi.sys 1','execute as @a[tag=wi.player,tag=!wi.bot,scores={wi.personal=0}] run function wi:final/assess']
for i in range(1,8):
    t=f'@a[tag=wi.player,tag=!wi.bot,scores={{wi.seat={i}}},limit=1]'
    audit.extend([f'execute unless entity {t} run scoreboard players set #eligible wi.sys 0',
                  f'execute unless entity {t} run '+note(f'0{i} · 缺席','red'),
                  f'execute if entity {t} unless score {t} wi.personal matches 1 unless score {t} wi.personal matches 9 run scoreboard players set #eligible wi.sys 0'])
    audit.extend([f'execute if entity {t} if score {t} wi.personal matches {k} run '+note(f'0{i} · '+('个人合格' if k==1 else '优秀' if k==9 else label),'green' if k in (1,9) else 'red') for k,label in enumerate(personal)])
for i in range(8,13):
    missing=f'unless entity @a[tag=wi.staff,tag=!wi.out,tag=!wi.bot,gamemode=!spectator,scores={{wi.seat={i}}}]'
    audit.extend([f'execute {missing} run scoreboard players set #eligible wi.sys 0',f'execute {missing} run '+note(staff[i-8]+'缺席','red')])
for i,label in enumerate(flags):
    if i<5:audit.append(f'execute unless score #fact{i} wi.sys matches 1 run scoreboard players set #eligible wi.sys 0')
    audit.extend([f'execute if score #fact{i} wi.sys matches 1 run '+note('✓ '+label,'green'),f'execute unless score #fact{i} wi.sys matches 1 run '+note('□ '+label,'gray')])
    fn(f'final/toggle{i}',f'execute if score #fact{i} wi.sys matches 1 run return run function wi:final/off{i}',f'scoreboard players set #fact{i} wi.sys 1',note('已核实 · '+label,'green'),'dialog show @s wi:facts')
    fn(f'final/off{i}',f'scoreboard players set #fact{i} wi.sys 0',note('已撤销 · '+label),'dialog show @s wi:facts')
fn('final/audit',audit,'execute if score #eligible wi.sys matches 0 run '+note('建议 · 明日再见。未满足全员毕业条件。'),
   'execute if score #eligible wi.sys matches 1 unless score #fact5 wi.sys matches 1 run '+note('建议 · 无人缺席的毕业典礼。'),
   'execute if score #eligible wi.sys matches 1 if score #fact5 wi.sys matches 1 run '+note('建议 · 第八位毕业生。'),say(btn('返回核验',600)))
fn('final/menu','execute unless entity @s[tag=wi.dm,tag=wi.staff,tag=!wi.out,scores={wi.seat=12}] run return 0',
   stop('unless score #phase wi.sys matches 4','最终评审结束后开放核验。'),stop('if score #ending wi.sys matches 1..','结局已封存。'),
   [route(601+i,f'final/toggle{i}') for i in range(len(flags))],route(607,'final/audit'),route(608,'final/suggest'),'dialog show @s wi:facts')
fn('final/suggest','function wi:final/audit','execute if score #eligible wi.sys matches 0 run return run function wi:ending/ask2',
   'execute if score #fact5 wi.sys matches 1 run return run function wi:ending/ask6','function wi:ending/ask5')
