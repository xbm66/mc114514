"""Round-scoped seats for story assignments. Authority lives in the server scoreboard."""
def missions():
    def path(k):return 'data/wi/function/'+k+'.mcfunction'
    def before(k,*lines):files[path(k)]='\n'.join(lines)+'\n'+files[path(k)]
    def reset(k):return 'scoreboard players set '+k+' wi.sys 0'
    def zero(k):return 'scoreboard players set @s wi.'+k+' 0'
    def clear(*ids):return [f'clear @s *[custom_data~{{wi_proof:{i}}}]' for i in ids]
    startup=[reset('#scarfGiven'),reset('#sealGiven')]
    watch=[]; reconcile=[]; menu=[]
    for j,(x,y,z) in enumerate(posts[:4]):
        name=arcs[j][0]
        staff=f'@s[tag=wi.n{8+j},tag=wi.staff,tag=!wi.out,gamemode=!spectator]'
        fn(f'missions/near{j}','execute unless dimension minecraft:overworld run return 0',
            f'execute if entity @a[tag=wi.n{8+j},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..8] run return 1',
            f'execute if entity @s[x={x-12},y={y-2},z={z-12},dx=24,dy=4,dz=24] positioned {x+.5} {y} {z+.5} if entity @s[distance=..12] run return 1','return 0')
        if j in (0,2):
            fn(f'missions/timed{j}',f'scoreboard players set @s wi.daily{j} 2',zero('inroom' if j==0 else 'inthefield'),f'function wi:quest/endday{j}')
        fn(f'missions/testday{j}',day,[f'execute if score @s wi.today{j} matches ..1 run '+cmd for _ in range(2) for cmd in (f'scoreboard players set @s wi.daily{j} 2',f'function wi:quest/endday{j}')])
        menu.append(route(800+j,f'missions/request{j}'))
        nearby=f'@a[tag=wi.n{8+j},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..3]'
        fn(f'missions/request{j}',day,
           'execute unless entity '+nearby+' run return run title @s actionbar '+js(tx('请靠近本人至 3 格内再接取。','gold')),
           f'execute unless score @s wi.daily{j} matches 0 run return run title @s actionbar '+js(tx('已有日常或今日次数已用完。','gold')),
           f'function wi:missions/daily{j}',
           f'execute if score @s wi.daily{j} matches 1 run tellraw '+nearby+' '+js(['',dict(selector='@s'),tx(' 已接取你的日常 · ','gold'),dict(score=dict(name='@s',objective='wi.today'+str(j))),tx('/2 已完成')]))
        fn(f'missions/daily{j}',day,f'function wi:quest/offerday{j}')
        menu.extend([route(810+j,f'missions/manage{j}'),route(830+j,f'missions/desk{j}')])
        menu.extend([route(804+j,f'missions/dropask{j}'),route(816+j,f'missions/dropday{j}')])
        dialog(f'dropday{j}',name+' · 放弃日常',['收回本项任务用品，扣 1 分。'],[('确认放弃',816+j),('取消',810+j)],back=810+j)
        active=stop(f'unless score @s wi.daily{j} matches 1','没有可放弃的进行中日常。')
        fn(f'missions/dropask{j}',day,active,f'dialog show @s wi:dropday{j}')
        cleanups=[[zero('clean'),zero('inroom')],[zero('lost'),*clear(40)],
                  [zero('outside'),zero('artbook'),zero('inthefield'),*clear(41)],['function wi:kitchen/newday']]
        fn(f'missions/dropday{j}',day,active,zero('daily'+str(j)),cleanups[j],
           'execute if score @s wi.grade matches 1.. run scoreboard players remove @s wi.grade 1',
           note('日常已取消，平时分最多扣 1 分。'))
        dialog(f'manage{j}',name+' · 我的任务',['选择要查看的事项。日常奖励自动送达。'],
            [('日常详情',315+j),('当前进度',345),('放弃日常 −1',804+j),('放弃好感任务',820+j),('放弃委托',824+j)],back=340+j)
        fn(f'missions/manage{j}',day,f'dialog show @s wi:manage{j}')
        info=[]; controls=[]
        for idx,(kind,caption,offer,active) in enumerate([('bond','好感','offerbond','1..2'),('task','委托','issue','1')]):
            key=f'{kind}{j}'
            owner='#'+key
            missing='#off'+key
            startup.extend([reset(owner),reset(missing)])
            participant='@a[tag=wi.player,tag=!wi.bot]'
            owns=f'if score @s wi.seat = {owner} wi.sys'
            live=f'if score @s wi.{key} matches {active}'
            release=f'missions/free_{key}'
            abort=f'missions/drop_{key}'
            fn(release,reset(owner),reset(missing))
            cleanup=[]
            if kind=='bond':
                if j==0:cleanup=['execute if score @s wi.raid matches 1 run function wi:aj/cancelraid',*clear(33),zero('stolen')]
                if j==1:cleanup=clear(43)+[zero('ink')]
                if j==2:cleanup=clear(42)+[zero('foodask')]
                if j==3:cleanup=clear(72,73)+[zero('pantry')]
            else:
                cleanup=clear(j+1)+[zero(f'find{j}'),zero(f'alert{j}')]
                if j==0:cleanup.append('execute if score @s wi.risk matches 1..2 run function wi:aj/cancel')
                if j in (1,2):cleanup.append(zero(f'hunt{j}'))
                if j==3:cleanup.extend([zero('portions')]+[zero('cake'+str(i)) for i in range(6)])
            fn(abort,cleanup,zero(key),f'execute {owns} run function wi:{release}',note(name+'的'+caption+'已撤回。','gold'))
            offline=release
            if key=='task1':
                offline='missions/cancel_war'
                fn(offline,reset('#war'),'execute as @a[tag=wi.player,scores={wi.hunt2=1}] at @s run function wi:duo/restore',f'function wi:{release}')
                before(abort,f'execute {owns} run function wi:{offline}')
            # A timed-out offline holder is invalidated before any new input on reconnect.
            reconcile.append(f'execute {live} unless score @s wi.seat = {owner} wi.sys run function wi:{abort}')
            reconcile.append(f'execute {live} if entity @s[tag=wi.out] run function wi:{abort}')
            reconcile.append(f'execute {owns} unless score @s wi.{key} matches {active} run function wi:{release}')
            watch.extend([f'execute if score {owner} wi.sys matches 1.. run scoreboard players add {missing} wi.sys 1',
                          f'execute if score {owner} wi.sys matches 1.. as {participant} {owns} run '+reset(missing)])
            # No actor can reclaim a slot at a vacant or permanently lost post.
            for vacant in (f'unless score #joined{8+j} wi.sys matches 1',f'if score #lostNpc{8+j} wi.sys matches 1'):
                watch.append(f'execute if score {owner} wi.sys matches 1.. if score {missing} wi.sys matches 300.. {vacant} run function wi:{offline}')
            # Reserve before running the branch, since book and truce paths may finish immediately.
            original=f'quest/{offer}{j}'
            start=f'missions/start_{key}'
            files[path(start)]=files.pop(path(original))
            guard=[*day,*refuse(f'unless score @s wi.{key} matches 0','已发布或已完成。')]
            if idx:
                guard+=refuse(f'if score #quest{j} wi.sys = #round wi.sys','本局该委托已经完成。')
                guard+=refuse(f'unless score @s wi.hearts{j} matches 2','先完成两段好感任务。')
            guard+=refuse(f'if score {owner} wi.sys matches 1..',caption+'任务有人进行中，请先查看名额。')
            fn(original,guard,f'scoreboard players operation {owner} wi.sys = @s wi.seat',reset(missing),
               f'function wi:{start}',f'execute unless score @s wi.{key} matches {active} run function wi:{release}')
            done=f'quest/endbond{j}' if not idx else f'quest/verify{j}'
            before(done,f'execute unless score @s wi.seat = {owner} wi.sys run return 0')
            if key=='bond0':before(done,'execute if score @s wi.seat = #bond0 wi.sys if score @s wi.bond0 matches 2 if score @s wi.raid matches 1 if score @s wi.stolen matches 1 run scoreboard players set #sealGiven wi.sys 1')
            patch_post(done,f'function wi:{release}',True)
            info.extend([f'execute if score {owner} wi.sys matches 1.. run '+say(tx(caption+' · 学生编号 '),dict(score=dict(name=owner,objective='wi.sys')),tx('  离线秒数 '),dict(score=dict(name=missing,objective='wi.sys'))),
                         f'execute if score {owner} wi.sys matches 0 '+(f'unless score #quest{j} wi.sys = #round wi.sys ' if idx else '')+'run '+note(caption+' · 空闲','green')])
            if idx:info.append(f'execute if score #quest{j} wi.sys = #round wi.sys run '+note('委托 · 本局已完成'))
            for npc,code in [(False,820+idx*4+j),(True,840+idx*4+j)]:
                action=('revoke_' if npc else 'quit_')+key
                menu.append(route(code,'missions/'+action))
                if npc:
                    controls.append(('撤回'+caption,code))
                    fn('missions/'+action,'execute unless entity '+staff+' run return 0',
                       'execute unless score #phase wi.sys matches 1..2 run return 0',
                       stop(f'unless score {owner} wi.sys matches 1..','当前名额为空。'),
                       stop(f'unless score @s wi.targetq = {owner} wi.sys','请先选中当前任务持有人。'),
                       f'execute as {participant} {owns} {live} at @s run return run function wi:{abort}',
                       f'execute if score {missing} wi.sys matches 300.. run return run function wi:{offline}',
                       note('持有人离线满五分钟后可撤回。'))
                else:fn('missions/'+action,day,f'execute {owns} {live} run return run function wi:{abort}',note('没有可放弃的'+caption+'任务。'))
        fn(f'missions/desk{j}','execute unless entity '+staff+' run return 0',info,say(*[btn(label+'  ',code) for label,code in controls]),note('仅能撤回当前选中的学生所持任务。离线满五分钟可释放名额。'))
    fn('missions/menu',menu)
    before('route',*[f'execute if entity @s[tag=wi.player] if score @s wi matches {850+i} run return run function wi:field/nav{i}' for i in range(4)])
    before('route','execute if score @s wi matches 800..847 run return run function wi:missions/menu')
    before('warden/start',*startup)
    fn('missions/watch',watch)
    fn('missions/reconcile',reconcile)
    before('second','execute if score #started wi.sys matches 1 run function wi:missions/watch')
    before('tick','execute if score #started wi.sys matches 1 if score #phase wi.sys matches 1..2 as @a[tag=wi.player,tag=!wi.bot] at @s run function wi:missions/reconcile')
missions()
