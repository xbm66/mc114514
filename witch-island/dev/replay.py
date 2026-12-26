"""Freeze the two playable islands after all release patches, never from a live save."""
from audit_final import chunks,read,n
from collections import defaultdict

def snapshot(dst):
    assert dst.parent.name=='dev' and not (dst/'playerdata').exists()
    actors=defaultdict(list)
    terrain={}
    for p,i,raw in chunks(dst):
        if p.parent.parent!=dst:continue
        if p.parent.name=='entities':
            for e in read(raw)['Entities']:
                if e['id']=='minecraft:wind_charge':continue
                x,y,z=e['Pos']
                actors[int(x//16),int(z//16)].append(e)
            continue
        _,rx,rz,_=p.name.split('.')
        x,z=int(rx)*32+i//4%32,int(rz)*32+i//128
        if not (-6<=x<=9 and -11<=z<=10 or -47<=x<=-30 and 2<=z<=19):continue
        c=read(raw)
        assert (x,z)==(c['xPos'],c['zPos'])
        sections=[n.Compound(Y=s['Y'],states=s['block_states']) for s in c['sections'] if 5<=s['Y']<=12]
        assert len(sections)==8
        terrain[x,z]=n.Compound(x=n.Int(x),z=n.Int(z),sections=n.List[n.Compound](sections),tiles=c['block_entities'],ticks=c['block_ticks'])
    assert len(terrain)==676 and set(actors)<=set(terrain),set(actors)-set(terrain)
    for k,v in actors.items():terrain[k]['actors']=n.List[n.Compound](v)
    doc=n.File({'format':n.Int(1),'chunks':n.List[n.Compound](terrain[k] for k in sorted(terrain))})
    doc.save(dst/'wi-start.nbt',gzipped=True)
    print('reset template',len(terrain),'chunks',sum(len(v) for v in actors.values()),'entities')
