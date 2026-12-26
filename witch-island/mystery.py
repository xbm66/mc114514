
# Keep staff controls intact. Only publish assigned objectives on student pages.
import copy
def student_pages():
    for key,raw in list(files.items()):
        if not key.startswith('data/wi/dialog/'):continue
        page=key.split('/')[-1][:-5]
        if not re.match(r'^(journal|manage[0-3]|page[0-3]_|bond[0-3]|daily[0-3]|hunt[12]|contract|raid)',page):continue
        d=json.loads(raw)
        if re.fullmatch('page[0-3]_1',page):
            d=json.loads(files[key.replace('_1.json','_0.json')])
        for line in d['body']:
            v=line['contents']
            if not isinstance(v,dict):continue
            t=v.get('text','')
            if '点击日常或好感任务' in t:v['text']='按 J 查看收到的任务，完成后按提示交付。'
        d['actions']=[a for a in d['actions'] if a['label']['text'] not in ('好感任务','放弃好感任务','放弃委托','领取待领信物')]
        for a in d['actions']:
            v=a['label']
            v['text']=v['text'].replace('查看三线进度','当前进度').replace('主线与全部进度','当前进度')
        if re.fullmatch('page[0-3]_[0-6]',page):
            j=int(page[4])
            d['actions']=[a for a in d['actions'] if a['label']['text'] not in ('查看三线进度','当前进度','好感与领奖','调查簿')]
            d['body']=d['body'][1:2]
            d['exit_action']['action']['command']='/trigger wi set 850'
        files[key]=js(d).replace('好感任务','约定').replace('专属委托','请求').replace('委托','请求')
    for j in range(4):
        # An old chat link may survive withdrawal or a new day.
        key=f'data/wi/function/field/viewbond{j}.mcfunction'
        files[key]=f'execute unless score @s wi.bond{j} matches 1..2 run return 0\n'+files[key]
        key=f'data/wi/function/missions/manage{j}.mcfunction'
        if key not in files:continue
        for b,t in [(1,1),(1,0),(0,1)]:
            d=json.loads(files[f'data/wi/dialog/manage{j}.json'])
            d['body'][0]['contents']['text']='放弃后会收回用品，需重新申请。'
            for enabled,caption,n in [(b,'放弃约定',820+j),(t,'放弃请求',824+j)]:
                if enabled:d['actions'].append(dict(label=tx(caption,'red'),width=143,action=dict(type='minecraft:run_command',command=f'/trigger wi set {n}')))
            name=f'manage{j}_{b}{t}'
            put('data/wi/dialog/'+name+'.json',d)
            gate=('if' if b else 'unless')+f' score @s wi.bond{j} matches 1..2 '+('if' if t else 'unless')+f' score @s wi.task{j} matches 1'
            files[key]=files[key].rstrip().removesuffix(f'dialog show @s wi:manage{j}')+f'execute {gate} run return run dialog show @s wi:{name}\ndialog show @s wi:manage{j}'
    for key,s in list(files.items()):
        if key.startswith(('data/wi/function/field/','data/wi/function/quest/','data/wi/function/duo/','data/wi/function/aj/')):
            files[key]='\n'.join(l.replace('好感任务','约定').replace('专属委托','请求').replace('委托','请求').replace('查看三线进度','当前进度') if 'tellraw @s ' in l else l for l in s.split('\n'))
student_pages()
