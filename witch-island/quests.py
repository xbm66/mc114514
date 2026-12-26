"""Built by build.py. All task mutations are checked on the server."""
def unique_tool(i,name,kind):
    return (wand.replace('wi_wand:1b',f'{kind}:1b,wi_owner:{i}').replace('魔女岛 · 手杖',name)
            .replace('minecraft:custom_name=',f'minecraft:item_model="wi:role{i}",minecraft:custom_name=')
            .replace('右键施法  /  潜行右键选择技能','右键打开任务台' if i>7 else '右键施法  /  潜行右键选择技能'))
def issue(i,name,kind):
    item=f'carrot_on_a_stick[custom_data~{{{kind}:1b,wi_owner:{i}}}]'
    checks=' '.join(f'unless items entity @s {slot} {item}' for slot in ('inventory.*','hotbar.*','weapon.offhand'))
    return f'execute if score @s wi.seat matches {i} {checks} run give @s '+unique_tool(i,name,kind)
# A witch's model is determined by the signed spell, independent of prison seat.
def spell_wand(k):
    return (wand.replace('wi_wand:1b',f'wi_wand:1b,wi_spell:{k}')
            .replace('魔女岛 · 手杖',spells[k]+' · 手杖')
            .replace('minecraft:custom_name=',f'minecraft:item_model="wi:spell{k}",minecraft:custom_name='))
def wand_test(k):
    return f'carrot_on_a_stick[custom_data~{{wi_wand:1b,wi_spell:{k}}}]'
fn('wand','execute if entity @s[tag=wi.exchange] run return 0',
   [f'execute if score @s wi.pick matches {k} run return run function wi:wand/issue{k}' for k in range(1,14)])
for k in range(1,14):
    fn(f'wand/issue{k}',
       [f'execute if items entity @s {slot} {wand_test(k)} run return 0' for slot in ('inventory.*','hotbar.*','weapon.offhand')],
       'execute unless function wi:round/space run return 0','give @s '+spell_wand(k))
fn('wand/matched',[f'execute if score @s wi.pick matches {k} if items entity @s weapon.mainhand {wand_test(k)} run return 1' for k in range(1,14)],
   'tellraw @s {"text":"请主手拿起与当前魔法对应的手杖。","color":"gold"}','return 0')
rice_disc='music_disc_cat[!jukebox_playable,custom_data={wi_record:1b},custom_name={text:"小白米的唱片",italic:false,color:"aqua"},lore=[{text:"右键随身播放或暂停",italic:false},{text:"右键中庭唱片机切换声源，进度保留",italic:false}]]'
fn('quest/tool','execute if entity @s[tag=wi.n11,scores={wi.seat=11}] unless items entity @s inventory.* *[custom_data~{wi_record:1b}] unless items entity @s hotbar.* *[custom_data~{wi_record:1b}] unless items entity @s weapon.offhand *[custom_data~{wi_record:1b}] if function wi:round/space run give @s '+rice_disc,[issue(i,name,'wi_desk') for i,name in enumerate(['阿基维利的羽毛笔','橘雪莉的档案簿','溯源的相机','小白米的煎锅','典狱长的评审印'],8)])
fn('quest/use','scoreboard players set @s wi.use 0',
   [f'execute if score @s wi.seat matches {i} if items entity @s weapon.mainhand carrot_on_a_stick[custom_data~{{wi_desk:1b,wi_owner:{i}}}] run function wi:quest/home' for i in range(8,13)])
tasks=[('七人旧约','与秘书核对七人最初的约定','星形蜡烛'),
       ('她的选择','复仇或接受和好，查看当前委托','蓝色糖霜'),
       ('毕业合照','召集同伴，请溯源拍摄毕业合照','特制奶油'),
       ('毕业蛋糕','牛奶 3、小麦 3、糖 2、鸡蛋 1，等大家到齐再切','毕业蛋糕')]
dialog('quest_home','任务台 · 选择参与者',['按身份编号选择，操作前请核对玩家名。'],[(f'预备魔女 0{i}',300+i) for i in range(1,8)]+[('在线名单',329),('补领道具和角色册',330),('本局共同进度',331)],after='none',back=399)
fn('quest/shared',[f'execute {cond} score #quest{j} wi.sys = #round wi.sys run '+note(title+' · '+state,color)
   for j,(title,_,_) in enumerate(tasks) for cond,state,color in [('if','已有人完成','green'),('unless','尚未完成','gray')]],'execute if entity @s run dialog clear @s')
fn('quest/home','execute if entity @s[tag=wi.n8,tag=wi.staff] run function wi:aj/status','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0','execute if entity @s[tag=wi.dm] run return run function wi:warden/home',[f'execute if entity @s[tag=wi.n{8+j}] run return run dialog show @s wi:desk{j}' for j in range(4)])
fn('quest/reissue','function wi:quest/tool','function wi:staff/info','execute if entity @s run dialog clear @s')
def participant(i):
    return f'@a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange,gamemode=!spectator,scores={{wi.seat={i}}},limit=1]'
fn('quest/list',[say(tx(f'0{i}  ','gold'),{'selector':participant(i)}) for i in range(1,8)],'execute if entity @s run dialog clear @s')
fn('quest/menu','execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 600..619 run return run function wi:final/menu','execute if entity @s[tag=wi.dm,tag=!wi.out] if score @s wi matches 400..499 run return run function wi:warden/input','execute if entity @s[tag=wi.dm,tag=wi.watch] run return run function wi:warden/home','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0',
   [f'execute if entity @s[tag=wi.dm] if score @s wi matches 332 if score @s wi.targetq matches {i} run return run function wi:quest/release{i}' for i in range(1,8)],
   [f'execute if score @s wi matches 333 if entity @s[tag=wi.n{8+j}] run return run function wi:field/board{j}' for j in range(4)],
   'execute if score @s wi matches 336 if entity @s[tag=wi.n8] run return run function wi:aj/status',
   'execute if score @s wi matches 329 run return run function wi:quest/list',
   'execute if score @s wi matches 330 run return run function wi:quest/reissue',
   'execute if score @s wi matches 331 run return run function wi:quest/shared',
   [f'execute if score @s wi matches {300+i} run return run function wi:quest/select{i}' for i in range(1,8)],
   [f'execute if entity @s[tag=wi.dm,scores={{wi.seat=12,wi.targetq={i}}}] if score @s wi matches {code} run return run {action}' for i in range(1,8) for code,action in [(310,f'function wi:quest/progress{i}'),(311,f'dialog show @s wi:assign{i}'),(312,'function wi:field/myjobs'),(313,f'dialog show @s wi:adjust{i}')]],
   [f'execute if score @s wi matches 320..327 if score @s wi.desk matches {j+1} run return run function wi:quest/check{j}' for j in range(4)],
   [f'execute if score @s wi matches 334..335 if score @s wi.desk matches {j+1} run return run function wi:quest/check{j}' for j in range(4)],
   'function wi:quest/home')
for i in range(1,8):
    dialog(f'quest_dm{i}',f'典狱长 · 0{i} 号档案',['全岛每日三项，开会前每项评一次，−5 至 +5。'],[('四人任务进度',310),('派发自定义任务',311),('任务评分',312),('终评自由分',313),('评分总览',408),('解除禁闭',332),('个人管理',410),('返回',328)],after='none',back=401)
    prisoner=participant(i).replace('tag=wi.player','tag=wi.player,tag=wi.blocked')
    fn(f'quest/release{i}','execute unless entity '+prisoner+' run dialog clear @s',stop('unless entity '+prisoner,'该编号未被禁闭或当前不在线。'),
       f'execute as {prisoner} at @s run function wi:hall/release',note(f'已解除 0{i} 号禁闭。','green'),'execute if entity @s run dialog clear @s')
    fn(f'quest/select{i}','scoreboard players set @s wi.desk 0',f'scoreboard players set @s wi.targetq {i}',
       say(tx(f'0{i} 号 · '),{'selector':participant(i)}),
       f'execute if entity @s[tag=wi.dm] run return run dialog show @s wi:quest_dm{i}',
       [f'execute if entity @s[tag=wi.n{8+j}] run return run function wi:quest/open{j}' for j in range(4)])
# Public leads, daily interviews and private relationship arcs.
arcs=[
 ('阿基','大厅侧席',-16,-46,'旧纽扣','纽扣背面刻着七道细痕。或许阿基记得。','打扫图书室','在二楼图书室金色边界内累计打扫，最多60秒，完成自动发奖。','空白的第八行','请她也写下毕业愿望，亲口邀请她同行。','她把自己的名字写在第八行，笔尖抖了一下。'),
 ('雪莉','二楼图书室',12,-45,'借书签','这张借书签一直没有归还日期。问问雪莉。','遗失的书','看私信，到指定区域用放大镜查金光，带书回来。','墨水恶作剧','在溯源身边瞄准她右键投掷特制墨水瓶，命中后回来报告。','她合上日记。这次，她愿意听另一个人的说法。'),
 ('溯源','放映室',17,-22,'镜头盖','盖子内侧粘着一张过曝的照片。去找溯源。','户外采风','在监狱外地面累计采风，最多60秒，完成自动发奖。','送给雪莉的晚餐','点食堂绿光领专用餐，手持右击雪莉。她接受或拒绝都算完成。','快门响时，她第一次站在了镜头前。'),
 ('小白米','厨房外',-7,-67,'餐巾环','餐巾环内刻着十二个小点。去厨房问问。','黑暗料理试吃','吃下小白米随机送来的料理，自动完成。','花田寻蜜','到监狱外的花田 用放大镜查金光，回厨房交蜜。','她端出最后一份甜点，自己也坐了下来。'),
 ('典狱长','中庭',-9,-20,'','','','','','','')]
arcs=[(a[0],a[1],x,z,*a[4:]) for a,(x,y,z) in zip(arcs,posts)]
# First and second assignments have different objectives. Counters are per student and NPC.
extras=[
 ('打扫放映室','在二楼放映室金色边界内累计打扫，最多60秒，完成自动发奖。','遗落的兔子','到地下密室入口 用放大镜调查金光，带回兔子玩具。','speed','轻步药水'),
 ('食堂跑腿','食堂餐桌旁 点绿光领糊粥，带回给雪莉。','档案归位','全岛交齐档案1至5，接到本任务后自动核验。','night_vision','夜视药水'),
 ('图书馆借书','到二楼图书室北侧 用放大镜查金光，带回借书。','最后一次出勤','全岛交齐唱片1至5，接到本任务后自动核验。','water_breathing','水肺药水'),
 ('再尝一口','吃下小白米的第二份随机料理，自动完成。','冰库取冰','到地下冰库 用放大镜查蓝冰旁金光，带冰回来。','instant_health','小瓶瞬间治疗药水')]
def route(code,path):
    return f'execute if score @s wi matches {code} run return run function wi:{path}'
def private_status(t,j):
    fields=[('daily',' 日常 '),('task',' 委托 '),('bond',' 好感线 '),('favor',' 好感 ')]
    if j<4:fields.extend([('today',' 今日完成 '),('total',' 累计 '),('hearts',' 谈心完成 '),('owed',' 待领 ')])
    return [c for key,label in fields for c in (tx(label),{'score':{'name':t,'objective':f'wi.{key}{j}'},'color':'aqua'})]
def clerk(message):
    return 'tellraw @a[tag=wi.clerk] '+js(['',{'selector':'@s'},tx(' · '+message,'yellow')])
def refuse(test,message):
    return [f'execute {test} run '+clerk(message),stop(test,message)]
# Per-student counters are cleared by wi:init. Reaching the grade cap consumes the award.
def grade_award(key,label,amount,counter=None,limit=1):
    fn('grade/'+key,
       'execute unless entity @s[tag=wi.player,tag=!wi.bot] run return 0',
       'execute if score #phase wi.sys matches 4 run return 0',
       ([f'execute if score @s wi.{counter} matches {limit}.. run return 0',
         f'scoreboard players add @s wi.{counter} 1'] if counter else []),
       'scoreboard players operation @s wi.gprev = @s wi.grade',
       f'scoreboard players add @s wi.grade {amount}',
       'execute if score @s wi.grade matches 101.. run scoreboard players set @s wi.grade 100',
       'scoreboard players operation @s wi.gbonus = @s wi.grade',
       'scoreboard players operation @s wi.gbonus -= @s wi.gprev',
       )
grade_award('daily','日常任务',3,'ordinary',6)
fn('quest/credit','function wi:grade/daily')
for j in range(4):grade_award(f'quest{j}','委托完成',8,f'gquest{j}')
grade_award('clue','调查光点',1)
for j,label in [(1,'档案残片'),(2,'唱片残片')]:grade_award(f'frag{j}',label,2,f'gfrag{j}',3)
grade_award('room','发现隐藏房间',2,'groom',2)
grade_award('base','交付蛋糕备料',3,'gbase')
grade_award('mix','携带特殊配料',3,'gmix',2)
grade_award('peace','促成和好',5,'gpeace')
grade_award('heal','治疗同伴',1,'gheal',5)
for j in (1,2):grade_award(f'night{j}','按时回房',3,f'gnight{j}')
for key,label in [('alive','未死亡'),('clear','侵蚀低于 30%'),('kind','未击杀角色')]:grade_award(key,label,5)
fn('grade/final','execute unless score #phase wi.sys matches 3 run return 0',
   'execute unless entity @s[tag=wi.player,tag=!wi.bot] run return 0',
   'execute if score @s wi.gfinal matches 1 run return 0','scoreboard players set @s wi.gfinal 1',
   'execute if score @s wi.dead matches 0 unless score @s wi.death matches 1.. run function wi:grade/alive',
   'execute if score @s wi.rot matches ..299 run function wi:grade/clear',
   'execute unless score @s wi.gkill matches 1.. run function wi:grade/kind',
   )
# Private checks only run after the chair has submitted all marks.
fn('grade/settle','execute unless score #phase wi.sys matches 3 run return 0',
   'execute if score @s wi.gfinal matches 1 run return 0',
   'function wi:grade/final',
   'function wi:final/assess',
   'execute unless score @s wi.personal matches 1 run return 0',
   'execute unless score @s wi.gfree matches 2..11 run return 0',
   'scoreboard players operation @s wi.grade += @s wi.gfree','scoreboard players remove @s wi.grade 1')
for reason,penalty in [('jail',5),('want',10),('late',5)]:
    fn('grade/'+reason,'execute unless score #phase wi.sys matches 1..2 run return 0',
       f'execute if score @s wi.g{reason} = #day wi.sys run return 0',
       f'scoreboard players operation @s wi.g{reason} = #day wi.sys',
       f'scoreboard players remove @s wi.grade {penalty}',
       'execute if score @s wi.grade matches ..-1 run scoreboard players set @s wi.grade 0')
fn('grade/rooms','execute unless dimension minecraft:overworld run return 0',
   'execute if score @s wi.groom matches 2.. run return 0',
   [f'execute unless score @s wi.gplace{i} matches 1 positioned {pos} if entity @s[distance=..2.5] run function wi:grade/room{i}' for i,pos in enumerate(['-23.5 108.8 -61.5','-23.5 109.15 -127.5','28.5 157 -41.5'])])
for i in range(3):fn(f'grade/room{i}',f'scoreboard players set @s wi.gplace{i} 1','function wi:grade/room')
for j,(title,goal,reward) in enumerate(tasks):
    name,place,hx,hz,token,tease,daily,errand,bond,trust,after=arcs[j]
    host='wi.dm' if j==4 else f'wi.n{8+j}'
    guard=f'execute unless entity @s[tag={host}] run return 0'
    q,fav,d,b,found,h=[f'wi.{k}{j}' for k in ('task','favor','daily','bond','find','hint')]
    if j<4:
        dialog(f'desk{j}',name+' · 今日来访',[place+'  /  点编号查看三条任务及发布条件。','每日两次日常，累计完成两次可发好感任务。','好感②需完成①且两天各做满日常。好感与委托各限一人。两段完成且满百可发委托，每局一次。'],
           [(f'预备魔女 0{i}',300+i) for i in range(1,8)]+[('七人进度',333),('在线名单',329),('补领角色道具',330),('共同进度',331)]+([('记忆之花',336)] if j==0 else [('安装船舱按钮',783)] if j==3 else []))
        fn(f'field/board{j}',note('0 未发 · 1 进行 · 2 已报告 / 委托待发奖 · 3 完成'),
           [f'execute if entity {participant(i)} run '+say(btn(f'0{i} ',300+i),{'selector':participant(i)},*private_status(participant(i),j)) for i in range(1,8)])
    fn(f'quest/open{j}',guard,f'scoreboard players set @s wi.desk {j+1}',
       [f'execute if score @s wi.targetq matches {i} run return run dialog show @s wi:quest_{i}_{j}' for i in range(1,8)])
    fn(f'quest/check{j}',guard,[f'execute if score @s wi.targetq matches {i} run return run function wi:quest/do{i}_{j}' for i in range(1,8)])
    for i in range(1,8):
        t=participant(i)
        lines=[f'日常 · {daily}  {errand}',f'委托 · {title}  {goal}。',f'好感 · {bond}  {trust}']
        actions=[('查状态与条件',320),('换人',328),('发布日常',326),(('名额与撤回',830+j) if j<4 else ('确认日常完成',327)),('发布好感任务',334),('确认好感完成',335),('发布委托',321),('核验交付',322)]
        if j<4:
            a1,a2,a3,a4,_,gift=extras[j]
            lines=[f'日常 +10 · {daily} / {a1} · 奖励{gift}',f'好感 +40 · {bond} / {a3}',f'好感 100 · {title} · {goal}', '核验后自动结算，玩家在你身边领取。查状态可看当前目标。']
        else:
            lines.append(f'持有{token}或次日可发委托。核验委托且关系 ≥ 2 可发好感任务。')
            actions.extend([('发放'+reward,323),('好感 +1',324),('好感 −1',325)])
        if j<4:actions=[a for a in actions if a[1]!=327]
        if j in (1,2):
            actions.append(('兑换剧情书',700))
            lines.append('选中来访者，在身边逐本兑换。'+('有人领围巾后全场和好，否则委托击杀溯源。' if j==1 else '雪莉发起复仇时改为击杀雪莉。'))
            if j==1:actions.extend([('接受送餐',701),('拒绝送餐',702)])
        if j==3:
            actions=[('随机发餐',code) if code==326 else (text,code) for text,code in actions if code not in (327,335)]
            actions.append(('厨房清单',782))
            lines=['选人后点随机发餐，每天两份。试吃后自动结算。','点发布好感任务，先蜂蜜后冰块，交付自动确认。','满百发布毕业蛋糕。六处备齐后核验交付。']
        dialog(f'quest_{i}_{j}',f'{name}  /  0{i} 号 · 任务台',lines,actions,back=328)
        ops=[guard,stop('unless entity '+t,'该编号离线、出局或互换中。'),
             'tag @s add wi.clerk']
        for code,action in [(321,'issue'),(322,'verify'),(323,'reward'),(326,'offerday'),(327,'endday'),(334,'offerbond'),(335,'endbond'),(324,'plus'),(325,'minus')]:
            if j<4 and code in (323,324,325,327):continue
            if j==3 and code==326 and action=='offerday':
                ops.append('execute if score @s wi matches 326 unless entity @s[tag=wi.n11] run '+note('随机发餐请交给小白米。'))
                ops.append(f'execute if score @s wi matches 326 if entity @s[tag=wi.n11] as {t} at @s run function wi:quest/offerday3')
                continue
            if j==3 and code==321:
                ops.append('execute if score @s wi matches 321 unless entity @s[tag=wi.n11] run '+note('蛋糕委托请由小白米本人发布。'))
                ops.append(f'execute if score @s wi matches 321 if entity @s[tag=wi.n11] as {t} at @s run function wi:quest/issue3')
                continue
            ops.append(f'execute if score @s wi matches {code} as {t} at @s run function wi:quest/{action}{j}')
        ops.extend(['tag @s remove wi.clerk',say(tx(f'0{i} 号 '),{'selector':t},*private_status(t,j)),
           note('0 未发 · 1 进行 · 2 已报告 / 委托待发奖 · 3 完成','gray'),
           f'execute if score {t} {q} matches 0 unless score {t} {h} matches 1 unless score #day wi.sys matches 2.. run '+note('暂不可发委托 · 等对方找到'+token+'或等到第二天。'),
           f'execute if score {t} {q} matches 0 if score {t} {h} matches 1 run '+note('已发现'+token+' · 可以发布委托。','green'),
           f'execute if score {t} {q} matches 0 unless score {t} {h} matches 1 if score #day wi.sys matches 2.. run '+note('时间已到 · 可以发布委托。','green'),
           f'execute if score {t} {q} matches 1 unless score {t} {found} matches 2 run '+note('等待搜证和交付。'),
           f'execute if score {t} {q} matches 1 if score {t} {found} matches 2 run '+note('证物已收，请核实现场互动。','green'),
           say(btn('继续处理 0'+str(i),300+i if j<4 else 310+j))])
        if j<4:
            ops=[line for line in ops if h not in line]
            if j in (1,2):
                ops=[line for line in ops if '等待搜证和交付' not in line]
                ops.extend([f'function wi:duo/status{j}',f'execute if score {t} wi.hunt{j} matches 1 run '+note('当前委托 · 亲手击杀'+('溯源' if j==1 else '雪莉'))])
            if j==0:
                ops=[line for line in ops if '等待搜证和交付' not in line]
                ops.extend([f'execute if score {t} wi.risk matches 0 if score {t} wi.task0 matches 1 unless score {t} wi.find0 matches 2 run '+note('等待搜证和交付。'),'function wi:aj/status',f'execute if score {t} wi.raid matches 1 run '+note('当前行动 · 潜入密室，核实取回的物品。'), f'execute if score {t} wi.risk matches 1.. run '+note('秘密委托 · 击杀典狱长。')])
            for state,counter,variants in [(d,'today',[(daily,errand),(a1,a2)]),(b,'hearts',[(bond,trust),(a3,a4)])]:
                for index,(label,detail) in enumerate(variants):
                    extra=f'unless score {t} wi.raid matches 1 ' if j==0 and state==b else ''
                    ops.append(f'execute {extra}if score {t} {state} matches 1..2 if score {t} wi.{counter}{j} matches {index} run '+note(label+' · '+detail))
            ops.extend([f'execute if score {t} wi.total{j} matches 2.. if score {t} {b} matches 0 unless score {t} wi.hearts{j} matches 1 run '+note('可申请第一段好感任务。','green'),f'execute if score {t} wi.hearts{j} matches 1 unless score {t} wi.twice{j} matches 1 run '+note('第二段需在两个不同的日子各做完两次日常。'),
                        f'execute if score {t} {q} matches 0 if score {t} wi.hearts{j} matches 2 unless score #quest{j} wi.sys = #round wi.sys if score {t} {fav} matches 100 run '+note('好感已满，请发布委托。','green')])
            if j==3:ops.append(f'execute if score {t} wi.task3 matches 1 run '+say(tx('已备料 '),{'score':{'name':t,'objective':"wi.portions"}},tx(' / 6 处')))
        fn(f'quest/do{i}_{j}',ops)
        model=f'wi:role{13+j}' if j<4 else 'wi:receipt'
        special=[f'execute if score #feast wi.sys matches 1 run return run give @s paper[item_model="{model}",custom_name={{text:"0{i} · 12人毕业蛋糕",italic:false,color:"gold"}},custom_data={{wi_reward:4,wi_owner:{i},wi_feast:1b}}]'] if j==3 else []
        fn(f'quest/prize{i}_{j}',special,f'give @s paper[item_model="{model}",custom_name={{text:"0{i} · {reward}",italic:false,color:"gold"}},custom_data={{wi_reward:{j+1},wi_owner:{i}}}]')
    safe=[*refuse('unless score #phase wi.sys matches 1..2','评估期间暂停办理。'),*refuse('if entity @s[tag=wi.blocked]','禁闭结束后再办理。')]
    for verb,op in ([('plus','add'),('minus','remove')] if j==4 else []):
        fn(f'quest/{verb}{j}',safe,f'scoreboard players {op} @s {fav} 1')
    for key,state,label,content,op in [('offerday',d,daily,errand,370),('offerbond',b,bond,trust,380)]:
        if j<4:
            isday=state==d
            counter=f'wi.today{j}' if isday else f'wi.hearts{j}'
            variants=[(label,content), (a1,a2) if isday else (a3,a4)]
            offer=[*safe,*refuse(f'unless score @s {state} matches 0','已发布或次数已用完。')]
            if not isday:offer+=refuse(f'unless score @s wi.total{j} matches 2..','先累计完成两次日常。')
            if isday:offer+=refuse(f'unless function wi:missions/near{j}','请在本人八格或岗位同层十二格内接取日常。')
            if not isday:offer+=refuse(f'if score @s wi.hearts{j} matches 1 unless score @s wi.twice{j} matches 1','两个不同的日子各完成两次该角色的日常，再接第二段。')
            if j==0:
                if isday:offer.append('scoreboard players set @s wi.clean 0')
                else:offer.extend(['function wi:aj/scan','execute if score #aj wi.sys matches 1 run return run function wi:aj/raid','scoreboard players set @s wi.raid 0','scoreboard players set @s wi.stolen 0'])
            if j==3 and isday:offer.extend([*refuse('unless entity @s[gamemode=!spectator,tag=!wi.out,tag=!wi.exchange]','暂时不能试吃。'),'function wi:field/space',*refuse('unless score @s wi.space matches 1','请对方腾出一个背包格再发餐。')])
            if j==3 and not isday:offer+=refuse('if score @s wi.pantry matches 3','先让对方留两格领蜂蜜与纪念蛋糕。')
            offer.append(f'scoreboard players set @s {state} 1')
            for idx,(title2,objective) in enumerate(variants):
                prefix=f'execute if score @s {counter} matches {idx} run '
                offer.extend([prefix+clerk('已发布 · '+title2+' · '+objective),prefix+say(tx(name+'私信 · '+title2+'｜'+objective,'aqua'),btn('  查看任务', (315 if isday else 325)+j))])
            if j in (1,2):offer.append(f'function wi:duo/start{j}'+('d' if isday else 'b'))
            if j==3 and isday:offer.append('function wi:kitchen/roll')
            fn(f'quest/{key}{j}',offer)
            finish=[*safe,*refuse(f'unless score @s {state} matches 2','请等本人报告后再核验。'),
                    f'scoreboard players add @s {counter} 1',f'scoreboard players set @s {state} 0',
                    f'execute if score @s {counter} matches 2.. run scoreboard players set @s {state} 3',
                    f'scoreboard players add @s {fav} {10 if isday else 40}',
                    f'execute if score @s {fav} matches 101.. run scoreboard players set @s {fav} 100',
                    clerk('已确认完成，好感自动结算。')]
            if isday:
                finish.extend([f'scoreboard players add @s wi.total{j} 1',f'scoreboard players add @s wi.owed{j} 1','function wi:quest/credit',
                  say(tx(name+' · 日常完成，好感 +10（最高 100），当前 '),score(fav)),
                  f'execute if score @s wi.today{j} matches 2 if score @s wi.full{j} matches 1.. unless score @s wi.full{j} = #day wi.sys run scoreboard players set @s wi.twice{j} 1',
                  f'execute if score @s wi.today{j} matches 2 run scoreboard players operation @s wi.full{j} = #day wi.sys',
                  'function wi:field/space',f'execute if score @s wi.space matches 1 run function wi:field/gift{j}',
                  f'execute if score @s wi.owed{j} matches 1.. run '+note('日常奖励已暂存，腾出空位后自动补发。'),
                  f'execute if score @s wi.today{j} matches 1 run '+note('今天还可以向'+name+'接一次日常。'),

                  f'execute if score @s wi.total{j} matches 2 run '+clerk('已解锁好感任务，可以发布第一段。')])
            else:
                finish.extend([say(tx(name+' · 好感任务完成，自动增加 40（最高 100），当前 '),score(fav)),
                    f'execute if score @s {counter} matches 1 '+(f'unless score #count{j} wi.sys matches 5 ' if j in (1,2) else '')+'run '+clerk('第一段已完成。两个不同的日子各完成两次日常后可发第二段。'),

                    f'execute if score @s {counter} matches 1 run scoreboard players add @s wi.grade 3',f'execute if score @s {counter} matches 2 run scoreboard players add @s wi.grade 5',
                    'execute if score @s wi.grade matches 101.. run scoreboard players set @s wi.grade 100',
                    f'execute if score @s {counter} matches 2 '+('unless score @s wi.raid matches 1 ' if j==0 else '')+'run '+note(after,'light_purple')])
            if j==0 and not isday:
                finish.extend(['clear @s rabbit_hide[custom_data~{wi_proof:33}]','clear @s carrot_on_a_stick[custom_data~{wi_proof:31}]','scoreboard players set @s wi.raid 0','scoreboard players set @s wi.stolen 0'])
            if j in (1,2) and not isday:finish.append(f'function wi:duo/finish{j}')
            if j==3 and not isday:finish.append('execute if score @s wi.hearts3 matches 1 run function wi:kitchen/souvenir')
            finish.append(f'execute if score @s {counter} matches 2.. run scoreboard players set #{"dailyline" if isday else "line"}{j} wi.sys 1')
            finish.append(f'function wi:field/unlock{j}')
            fn(f'quest/{"endday" if isday else "endbond"}{j}',finish)
            continue
        conditions=[] if state==d else [*refuse(f'unless score @s {q} matches 2..','先核验这条委托。'),*refuse(f'unless score @s {fav} matches 2..','还需要多相处，关系至少 2。')]
        fn(f'quest/{key}{j}',safe,refuse(f'unless score @s {state} matches 0','已经发布过了。'),conditions,
           f'scoreboard players set @s {state} 1',clerk('已发布 · '+label),say(tx(name+'交给你「'+label+'」 · '+content,'aqua'),btn('  追踪',340+j)))
        end='endday' if state==d else 'endbond'
        points=[]  # The warden grades custom requests manually.
        fn(f'quest/{end}{j}',safe,refuse(f'unless score @s {state} matches 2','还没有收到本人的报告。'),
           f'scoreboard players set @s {state} 3',f'scoreboard players set #{"dailyline" if state==d else "line"}{j} wi.sys 1',f'scoreboard players add @s {fav} 1',points,clerk('核验完成 · '+label),note('完成「'+label+'」 · '+name+'更信任你了。','green'))
    fn(f'quest/issue{j}',safe,refuse(f'unless score @s {q} matches 0','委托已经发布。'),
       refuse(f'unless score @s {fav} matches 100','此人的好感尚未满 100。') if j<4 else refuse(f'unless score @s {h} matches 1 unless score #day wi.sys matches 2..','等找到'+token+'或第二天再谈。'),
       ['function wi:aj/scan','execute if score #aj wi.sys matches 1 run return run function wi:aj/invite'] if j==0 else [],
       ['function wi:duo/issue1','return 1'] if j==1 else ['execute if score #war wi.sys matches 1 run return run function wi:duo/issue2'] if j==2 else [],
       f'scoreboard players set @s {q} 1',clerk('委托已送达'),say(tx(name+'向你发布「'+title+'」 · '+goal,'aqua'),btn('  查看搜查指引',340+j)),f'function wi:field/directions{j}')
    fn(f'quest/verify{j}',safe,([*refuse(f'if score @s wi.hunt{j} matches 1','需要签约人亲手完成，系统自动核验。')] if j in (1,2) else []),refuse(f'unless score @s {q} matches 1','请先发布委托，已核验的不能重复操作。'),
       refuse(f'unless score @s {found} matches 2','等待本人交付证物。'),
       f'scoreboard players set @s {q} 2',f'scoreboard players operation #quest{j} wi.sys = #round wi.sys',[f'scoreboard players add @s {fav} 1'] if j==4 else [],[f'function wi:grade/quest{j}'] if j<4 else [],
       [clerk('已核验，请发放'+reward),note('「'+title+'」通过核验。等待领取'+reward+'。','green')] if j==4 else [clerk('核验完成，已通知玩家领取。'),say(tx(title+'已核验，到'+name+'身边领取'+reward+'。'),btn('  领取',365+j))])
    fn(f'quest/reward{j}',safe,refuse(f'unless score @s {q} matches 2','需要核验完成且尚未发奖。'),
       'function wi:field/space',refuse('unless score @s wi.space matches 1','背包已满，请先腾出一格。'),
       ['function wi:kitchen/bake'] if j==3 else [],
       [f'execute if score @s wi.seat matches {i} run function wi:quest/prize{i}_{j}' for i in range(1,8)],
       f'scoreboard players set @s {q} 3',clerk('已发奖'),note('收到'+reward+'，委托完成。','green'))
