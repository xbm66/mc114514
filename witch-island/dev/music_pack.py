"""Build a private optional resource pack from supplied local audio."""
from pathlib import Path
import argparse,json,zipfile,subprocess,tempfile,re
TRACKS={'arrival':5,'day':9,'deep':17,'night':15,'last':31,'witch':24,'review':25,'graduate':22,'loop':6}
def make(src,out):
    encoders=subprocess.check_output(['ffmpeg','-hide_banner','-encoders'])
    codec=['-c:a','libvorbis','-q:a','5'] if b'libvorbis' in encoders else ['-c:a','vorbis','-strict','-2','-b:a','192k']
    files={}
    for path in sorted(src.rglob('*')):
        if not path.is_file() or path.suffix.lower() not in ('.wav','.flac','.mp3','.ogg','.m4a'):continue
        number=re.match(r'^0*(\d{1,2})(?!\d)',path.stem)
        for cue,i in TRACKS.items():
            if path.stem.lower()==cue or number and int(number.group(1))==i:
                if cue in files:raise ValueError('同一场景有两首候选，请只保留一个版本 '+cue)
                files[cue]=path
    if not files:raise ValueError('没找到对应曲号或场景名。请参照音乐导入说明。')
    out.parent.mkdir(exist_ok=True,parents=True)
    if out.exists():raise FileExistsError(out)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        tmp=Path(d)/'bgm.zip'
        with zipfile.ZipFile(tmp,'w',8) as z:
            z.writestr('pack.mcmeta',json.dumps(dict(pack=dict(description='Witch Island / Local BGM',min_format=[75,0],max_format=[75,0]))))
            sounds={}
            for cue,path in files.items():
                ogg=Path(d)/(cue+'.ogg')
                subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(path.resolve()),'-vn','-map_metadata','-1','-ac','2','-ar','44100',*codec,str(ogg)],check=True)
                z.write(ogg,'assets/wi/sounds/bgm/'+ogg.name)
                sounds['bgm.'+cue]={'sounds':[{'name':'wi:bgm/'+cue,'stream':True}]}
            z.writestr('assets/wi/sounds.json',json.dumps(sounds))
        with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
        tmp.rename(out)
    print(out,sorted(files))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--output',type=Path,default=Path('WitchIsland-Local-BGM.zip'))
    args=parser.parse_args()
    make(args.folder,args.output)
