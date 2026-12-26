# One signed field guide per bunk and innate spell. Only the margin note varies by bunk.
clues=[
('钥匙没响','昨晚熄灯后，隔壁的床板\n响了三次。有人从下面\n推给你一张纸。','「先别出门。低头看看\n床沿，再问问隔壁，\n她那儿藏了什么。」'),
('第几声','你负责过早晨点名。\n每间牢房一口钟，\n总共七口。','上周有人在点名册的\n末尾添了一行小字。','「下次敲齐了，别急着\n说话。听听楼下。」'),
('湿掉的袖口','昨晚你从中庭经过时，\n有人跪在水池边，\n袖子一直湿到手肘。','「帮我看一眼池底。\n站远一点，水面只会\n照出你自己的脸。」'),
('空唱片套','你在枕头底下摸到一只\n空唱片套。封面印着\n中庭那台唱片机。','背面有两行铅笔字。','「先记下听见的声音。\n再去问拍照的人。」'),
('饭盒里的纸','小白米昨天托你还饭盒。\n你把盒盖翻过来，发现\n里面夹着两张清单。','菜名相同，勾掉的东西\n却不一样。去厨房时，\n记得问她用了哪一张。'),
('借书逾期','你借的书已经还了，\n橘雪莉却又寄来一张\n催还单。','「书收到了。你夹在\n里面的那一页呢？」','去图书室见见她，\n先问清楚她在找什么。'),
('没干的画','轮到你打扫画室那天，\n有人把一幅没画完的画\n转过去，正面对着墙。','画框背面沾着颜料。\n下面隐约是几个字。','去画室时，先看看背面。')]
tips=['常驻速度 I。靠近你的人\n每秒少回 1 点魔力，\n范围为 3 格。\n\n同伴突然回蓝变慢时，\n试着退开几步。\n手杖不用主动施放。',
'普通死亡时自动尝试\n回到约 30 秒前的位置，\n恢复生命并保留装备。\n\n记录不足会尝试更近的\n安全位置。请留够魔力。\n魔女击杀和禁闭优先。',
'先选短令，再瞄准一人。\n看着我、不许动、跟我来、\n蹲下、交出来，五选一。\n\n控制约 2 秒。命令会被\n所有人听见。交出来会\n让普通物品飞向你。',
'你有 6 份岛屿颜料。\n每次投掷消耗一份。\n荧光标记持续 12 秒，\n缓慢持续 6 秒。\n\n靠近可疑物件选显影。\n普通染料不能替代。',
'让对方看向你并减速，\n持续 2 秒。\n\n瞄准正盯着同伴的人，\n等同伴准备好再出手。\n视线被墙挡住时，\n先换个角度。',
'瞄准同伴发出邀请。\n对方须在 15 秒内同意，\n接受时相距不超过 8 格。\n\n互换外貌、显示名、魔法\n和背包，3 分钟后归还。\n用掉的东西不会回来。',
'在前方 4 格留下脚步、\n开关门或受伤的声音。\n音效持续约 6 秒，\n只扣一次魔力。\n\n声源不会跟着你移动。\n选模仿发言，选人后写台词。',
'常驻幸运 I。\n主手持杖，感受四周。\n收起手杖才能恢复魔力。\n\n留意黑色光点。\n靠近后持杖右键读残影。\n瞄准工作人员右键，\n偶尔能听见往事的片段。',
'火苗把目标轻轻推开，\n命中后燃烧 2 秒。\n建筑不会被点着。\n\n空射也会进入冷却，\n但不会扣除魔力。',
'常驻力量 I。\n瞄准角色右键举起，\n再按一次向前短抛。\n等 4 秒会自动放下。\n\n想带人越过障碍，\n先替她看看落脚处。',
'选自身，飞行 5 秒，\n同时获得 10 秒缓降。\n屋顶的木桶旁，\n用放大镜领无限风弹。\n从起点算限高 2 格，\n超高会提前结束飞行。\n\n选他人使其升空 2 秒，\n并获得 10 秒缓降。',
'常驻夜视。施法可见目标、\n注视者和带着你照片的人，\n轮廓仅你可见，持续 2 秒。\n\n相机瞄准拍人，潜行自拍。\n照片冷却好后，手持右键\n定位照片中的人 2 秒。',
'瞄准同伴，恢复 10 点\n生命并清除负面状态。\n复活后的虚弱也能解除。\n\n没有瞄准角色时，优先\n修复 3 格内的指定物件。\n周围没有物件就治疗自己。']
common=[
('手杖怎么用','主手拿手杖。','潜行＋右键　打开菜单\n点选招式，松开潜行，\n对准目标上半身右键。','多数招式要在 8 格内，\n中间不能隔墙。','看屏幕下方的魔力、\n冷却秒数和侵蚀。'),
('三天的自由','岛上住着七名预备魔女，\n你是其中之一。典狱长要\n用三天观察你们的行动，\n评估谁能安全回到岛外。','可结伴调查，寻找出路。\n第一天就能尝试离开。','前两晚两分钟内回房，\n关门时须在房内。\n锁门一分钟后天亮。\n第三晚召开最终评估。'),
('怎样找线索','靠近光点用放大镜右键。\n潜行右键翻阅调查簿。\n按 M 确认你所在的区域。\n感知越高，光点越清晰。','也翻翻箱子、书页和画背。\n有些纸条只是别人的日常。','在身份簿里记下地点、\n原话和说话的人。旧记忆\n不能代替本局找到的证据。'),
('岛上的四个人','橘雪莉　　档案员','溯源　　　摄影师','小白米　　厨娘','阿基维利　秘书'),
('先想好退路','普通死亡保留装备。\n预备魔女一旦死亡或魔女化，\n全班就无法毕业。','第三次死亡起禁闭到次日。\n被枪或魔女击杀则优先\n转为观战，终评后再集合。'),
('手背上的红痕','施法和死亡可能增加侵蚀。\n精神越高，侵蚀涨得越慢。\n有些遭遇也会改变魔法。','一旦完全魔女化，立刻\n看自己的提示，重新打开\n手杖菜单。能力和生存\n条件都可能已经改变。'),
('任务与好感','可以找工作人员接日常。','对方有空时，走到本人\n三格内，按 J 打开面板，\n选择「接取」。','日常按提示完成自动发奖，\n腾出空位后会自动补发。','试着攻略他们，\n也许会有新发现。')]
def link(label,num):
    return dict(text=label,color='dark_aqua',underlined=True,click_event=dict(action='change_page',page=num))
def sheet(header,*paragraphs):
    body='\n\n'.join(paragraphs)
    while body.count('\n')>8 and '\n\n' in body:
        body=body.replace('\n\n','\n',1)
    return dict(text='',extra=[tx(header+'\n\n','dark_red'),tx(body+'\n\n','black'),link('‹ 目录',1)])
intro=[
 ('教育基地 · 宣传册','我们将以前的魔女岛监狱改造成了一座教育基地。将一些具有魔女因子的少年收容起来，进行评测评优。培养出优秀可为社会发展做贡献的大好青年。'),
 ('基地宗旨','我们宗旨是\n收容　评优　包容\n\n“用你们的能力为国家做出贡献吧！”'),
 ('毕业前三天 · 通知','同学们，大家好。还有3天我们综评测就要结束了。大家这几天的表现我们都看在眼里。希望大家在最后几天不要松懈，继续加油争取综测都能合格，不要搞出什么幺蛾子。'),
 ('通知 · 续','出去以后找个好工作为社会做贡献。\n\n对综测成绩还有疑问的可以去二楼图书室找雪莉老师和放映室的溯源老师。实在不行问你们辅导员阿基'),
 ('走廊里的对话','“如果综测成绩不合格会怎么样？”\n\n“再学亿年喽？你指望典狱长会把我们放出去祸害世界吗？”\n\n“老实学习很枯燥吧？”'),
 ('主线 · 顺利毕业','三天后，学院将召开\n最后一次毕业评审。','品学兼优、乐于助人的同学，\n有机会获评优秀毕业生。','愿你和同伴都能如愿毕业。')]
omens=('斩断魔法的手，\n还认得每张脸吗？','有个人影，在两段\n不同的死前记忆里。','再说一遍。也许她\n已经忘了如何拒绝。','颜料在瓶中敲打，\n想回到那幅画里。','四周空无一人时，\n谁在看着你？','借来的躯壳里，\n也许还住着别的东西。','有一种声音，\n活人学不出来。','有只表停了，\n残影却还在走。','灰烬里有你自己\n烧焦的气味。','你松手之后，\n那双脚迟迟没有落地。','风托住你的脚踝，\n天穹似乎比昨天低了。','炉火深处有一点光，\n隔着眼皮也看得见。','指尖还留着温度，\n那颗心却不再跳了。')
def journal(slot,i):
    cover=dict(text='',extra=[tx('魔女岛  ·  无人毕业\n','dark_red'),tx(f'牢房 0{slot} 号　预备魔女\n\n','dark_gray'),
        tx('J 任务面板   M 全岛地图','dark_aqua'),tx('\n\n','black'),
        link('床头便条',2),tx('　','black'),link('我的魔法',3),tx('\n','black'),link('手杖操作',4),tx('　','black'),link('三天评估',5),tx('\n','black'),
        link('寻找线索',6),tx('　','black'),link('工作人员',7),tx('\n','black'),link('死亡规则',8),tx('　','black'),link('侵蚀',9),tx('\n','black'),link('任务与好感',10),tx('　','black'),link('入岛介绍',11)])
    rate='手持每秒 2 MP' if i==8 and 'vision' in obj else f'{cost[i]} MP   冷却 {cd[i]} 秒' if cost[i] else '常驻被动　不耗魔力'
    return [cover,sheet(*clues[slot-1]),sheet(spells[i],rate,tips[i-1])]+[sheet(*v,omens[i-1]) if v[0]=='手背上的红痕' else sheet(*v) for v in common]+[sheet(*v) for v in intro]
def plain(page):return ''.join(c['text'] for c in page['extra'])
preview=['# 魔女岛 · 入岛手册校对稿','按牢房各取一条便条，按固有魔法各取一页技能。每本共十六页。']
for label,pages in [('扉页',journal(1,1)[:1]),('七间牢房的便条',[journal(k,1)[1] for k in range(1,8)]),('十三种技能页',[journal(1,k)[2] for k in range(1,14)]),('共用页',journal(1,1)[3:])]:
    preview.append('## '+label)
    for page in pages:
        title,body=plain(page).split('\n',1)
        preview.append('### '+title+'\n\n'+body.strip().removesuffix('‹ 目录').strip().replace('\n','  \n'))
Path('入岛手册校对稿.md').write_text('\n\n'.join(preview)+'\n','utf8')
fn('guide/issue','execute unless score @s wi.room matches 1..7 run scoreboard players operation @s wi.room = @s wi.slot',stop('if entity @s[tag=wi.exchange]','互换结束后再来领自己的手册。'),
   [f'execute if score @s wi.room matches {k} if score @s wi.pick matches {i} run function wi:guide/s{k}_{i}' for k in range(1,8) for i in range(1,14)])
for k in range(1,8):
    for i in range(1,14):
        pages=journal(k,i)
        for p in pages:
            lengths=[sum(9 if ord(c)>127 else 6 for c in line) for line in plain(p).splitlines()]
            assert sum(max(1,(x+113)//114) for x in lengths)<=14,(plain(p),lengths)
        data=dict(title=f'入岛手册 · 0{k}号',author='魔女岛管理处',resolved=True,pages=pages)
        fn(f'guide/s{k}_{i}',f'clear @s minecraft:written_book[minecraft:custom_data~{{wi_guide:{k}}}]',
            f'give @s minecraft:written_book[minecraft:custom_data={{wi_guide:{k}}},minecraft:written_book_content={js(data)}]',
            'scoreboard players operation @s wi.guide = @s wi.pick',
            note(f'已发放 0{k} 号入岛手册。主手拿书右键，点目录查看便条和魔法。','aqua'))
