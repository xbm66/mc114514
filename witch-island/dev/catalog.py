"""Render the internal reference plus a read-only index of the reset snapshot."""
from pathlib import Path
from collections import defaultdict,Counter
import mistune, re, html
import mapcheck as m
out=Path('dist/联机试玩-0.16.0-alpha5')
f=next(out.glob('主持*.md'))
source=f.read_text('utf8')
m.r=next(Path('dev').glob('*任务大厅*alpha5'))
stock=defaultdict(Counter)
def record(i,loc):
    if not i or 'id' not in i:return
    a=i.get('components',{})
    title=a.get('minecraft:written_book_content',{}).get('title','')
    name=a.get('minecraft:custom_name',title)
    if isinstance(name,dict):name=name.get('text',name.get('raw',str(name)))
    stock[(str(name or '未命名'),str(i['id']))][loc]+=int(i.get('count',1))
for ch in m.n.load(m.r/'wi-start.nbt')['chunks']:
    for e in ch['tiles']:
        loc=' '.join(str(int(e[k])) for k in 'xyz')
        for i in e.get('Items',[]):record(i,loc)
        record(e.get('Book'),loc)
    for a in ch.get('actors',[]):
        record(a.get('Item'),' '.join(str(round(float(x),1)) for x in a.get('Pos',[])))
render=mistune.create_markdown(plugins=['table'])
parts=re.split(r'(?m)^## ',source)
sections=[]
for part in parts[1:]:
    title,body=part.split('\n',1)
    sections.append((title,render(body)))
rows=[]
for (name,id),counts in sorted(stock.items()):
    places='　'.join(f'<code>{html.escape(p)} ×{n}</code>' for p,n in counts.items())
    rows.append(f'<tr><td>{html.escape(name)}</td><td>{html.escape(id)}</td><td>{sum(counts.values())}</td><td>{places}</td></tr>')
sections.append(('附录 · 地图原件坐标',f'<p>重置快照中的容器、讲台和展示物，按名称与物品 ID 合并为 {len(rows)} 组。含备份和装饰，数量不代表可获得数量。坐标按 X Y Z 排列。</p><table><thead><tr><th>名称</th><th>物品 ID</th><th>合计</th><th>位置与数量</th></tr></thead><tbody>' + ''.join(rows)+'</tbody></table>'))
nav=''.join(f'<a href="#s{i}">{t.split("、")[-1].split("（")[0]}</a>' for i,(t,b) in enumerate(sections))
content=''.join(f'<section id="s{i}"><h2>{t}</h2>{b}</section>' for i,(t,b) in enumerate(sections))
page="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>魔女岛 · 主持人档案</title>
<style>
body{margin:0;background:#17121e;color:#f9ebec;font:16px/1.8 "Microsoft YaHei",sans-serif}main,header,nav{max-width:1260px;margin:auto;padding:14px 4%}header{padding-top:34px;color:#efa8b6;letter-spacing:.12em}h1{margin:0;color:#ffe0ac}nav{position:sticky;top:0;background:#281c30;display:flex;flex-wrap:wrap;align-items:center;gap:14px;z-index:1;border-bottom:1px solid #70465a}a,h3,strong{color:#ffd8a1}input{background:#16111c;color:white;border:1px solid #bd8095;border-radius:6px;padding:10px;flex:1}section{scroll-margin-top:120px}h2{color:#ffb1c2;border-top:1px solid #96506c;padding-top:24px}table{width:100%;border-collapse:collapse;font-size:15px;display:block;overflow:auto}th,td{padding:10px 14px;border:1px solid #47344b;text-align:left;vertical-align:top;min-width:100px}th{background:#51263c}tr:nth-child(odd){background:#231b2e}tr:hover{background:#39253b}code{color:#bedfde;overflow-wrap:anywhere}blockquote{border-left:3px solid #db93a7;padding-left:16px;margin-left:0}small{color:#e7afc7}
</style><header>WITCH ISLAND　 /　仅限主持人　 ·　含全部剧透<h1>魔女岛 · 无人毕业</h1>0.16.0-alpha5　联测修订</header><nav>"""+nav+"""<input placeholder="搜索任务、结局、物品或坐标" type="search" id="q"><small id="count"></small></nav><main>"""+content+"""</main>
<script>
const q=document.querySelector('#q'), count=document.querySelector('#count');
function filter(){
 const key=q.value.trim().toLowerCase();let n=0;
 for(const s of document.querySelectorAll('section')){
 let full=s.querySelector('h2').textContent.toLowerCase().includes(key),sectionHit=false,sub=full;
 for(const node of [...s.children]){
 if(node.tagName=='H3'||node.tagName=='H4')sub=full||node.textContent.toLowerCase().includes(key);
 let ok=sub||node.textContent.toLowerCase().includes(key);
 if(node.tagName=='TABLE')for(const row of node.querySelectorAll('tbody tr'))row.hidden=!sub&&!row.textContent.toLowerCase().includes(key);
 if(ok)sectionHit=true;
 node.hidden=!ok&&!/^H/.test(node.tagName);
 }
 s.hidden=!sectionHit;if(sectionHit)n++;
 }
 count.textContent=key?n+' 个章节':'';
}
q.oninput=()=>{filter();scrollTo(0,0)};
document.querySelectorAll('nav a').forEach(a=>a.onclick=()=>{q.value='';filter()})
</script></html>"""
assert len(rows)>50 and page.count('<table>')>6
f.with_suffix('.html').write_text(page,'utf8')
print(len(rows),len(sections),page.count('<table>'))
