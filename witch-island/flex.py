# Vacant posts use existing quest checks. A claimed post stays reserved across disconnects.
def vacant(seat):
    return f'if score #flex wi.sys matches 1 if score #joined{seat} wi.sys matches 0'
def patch_post(name,cmd,after=False):
    key='data/wi/function/'+name+'.mcfunction'
    files[key]=(files[key]+'\n'+cmd if after else cmd+'\n'+files[key])+'\n'
for j,(x,y,z) in enumerate(posts[:4]):
    gate=vacant(8+j)
    patch_post(f'field/near{j}',f'execute {gate} positioned {x+.5} {y} {z+.5} if entity @s[distance=..5] run return 1')
    key=f'data/wi/function/field/talk{j}.mcfunction'
    line='execute unless entity @a[tag='
    assert line in files[key]
    files[key]=files[key].replace(line,f'execute {gate} run return run function wi:flex/post{j}\n'+line,1)
    fn(f'flex/post{j}',stop(f'unless function wi:field/near{j}',f'岗位空缺 · 请到 {x} {y} {z} 附近打招呼。'),
       [f'function wi:duo/exchange{j}'] if j in (1,2) else [],
       f'execute if score @s wi.daily{j} matches 0 run function wi:quest/offerday{j}',
       f'execute if score @s wi.total{j} matches 2.. if score @s wi.bond{j} matches 0 run function wi:quest/offerbond{j}',
       f'execute if score @s wi.favor{j} matches 100 if score @s wi.task{j} matches 0 run function wi:quest/issue{j}',
       f'function wi:field/page{j}')
    for action,finish in [('submit','verify'),('daily','endday'),('bond','endbond')]:
        if action=='daily' or (j==3 and action!='submit'):continue
        patch_post(f'field/{action}{j}',f'execute {gate} run function wi:quest/{finish}{j}',True)
patch_post('aj/report',f'execute {vacant(8)} run function wi:quest/endbond0',True)
patch_post('duo/throw',f'execute {vacant(10)} if score @s wi.bond1 matches 1 if score @s wi.hearts1 matches 0 if function wi:field/near2 run return run function wi:duo/contact1')
patch_post('duo/send',f'execute {vacant(9)} if function wi:field/near1 run return run function wi:duo/contact2')
patch_post('duo/ask',f'execute {vacant(9)} run function wi:duo/reply1',True)
