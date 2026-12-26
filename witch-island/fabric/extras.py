
from pathlib import Path
import os,zipfile,json
def clients():
    src=Path(os.environ['WIMC'])/'versions/manosaba-客户端/mods'
    for mid,ver,suffix in [('morechathistory','1.3.1','')]:
        name=f'{mid}-{ver}{suffix}.jar'
        f,=[p for p in src.glob('*.jar') if p.name.endswith(name)]
        with zipfile.ZipFile(f) as a:
            meta=json.loads(a.read('fabric.mod.json'))
            assert a.testzip() is None and meta['id']==mid and meta['version']==ver,meta
        yield f,name
def bundle(z):
    for f,name in clients():z.write(f,'mods/'+name)
    z.writestr('THIRD-PARTY.txt',b'More Chat History 1.3.1 by JackFred (CC0-1.0)\n')
