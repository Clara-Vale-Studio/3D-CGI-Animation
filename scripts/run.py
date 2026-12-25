"""Run from any directory. The named output folder owns the script, renderer, media and timeline."""
import json,sys,os,shutil,subprocess as sp,hashlib,re,argparse
from pathlib import Path
here=Path(__file__).resolve().parent;skill=here.parent
arg=argparse.ArgumentParser()
arg.add_argument('project',type=Path);arg.add_argument('--stage',choices=['init','voice','proof','render','edit','check','all'],default='all')
opt=arg.parse_args();out=opt.project.expanduser().resolve();stage=opt.stage
if stage=='init' or (stage=='all' and not out.exists()):
 if out.exists() and any(out.iterdir()):sys.exit('Use an empty project folder for initialization.')
 shutil.copytree(skill/'assets',out,dirs_exist_ok=True)
 if stage=='init':sys.exit(0)
cfg=json.loads((out/'episode.json').read_text())
def run(*args,cwd=out):
 print('+',*args,flush=True);sp.run(list(map(str,args)),check=True,cwd=cwd)
names=[x[0] for x in cfg['shots']]
if len(names)!=len(set(names)) or not all(re.fullmatch('[a-z0-9_-]+',a) for a in names):sys.exit('Give each shot a unique lowercase name.')
for r in cfg['shots']:
 if not r[1].strip() or r[2]<0:sys.exit('Every narrated shot needs text and a nonnegative gap.')
for name,cuts in cfg.get('cuts',{}).items():
 if name not in names or not cuts or cuts[-1][0]!=1:sys.exit('Bad cut list for '+name)
 prev=0
 for end,src,a,z in cuts:
  if not prev<end<=1 or not re.fullmatch('[a-z0-9_-]+',src) or min(a,z)<0:sys.exit('Check clip '+src)
  prev=end
if stage in ('voice','all'):
 run(sys.executable,here/'narrate.py',out/'episode.json',out/'voice')
rows=json.loads((out/'voice/timeline.json').read_text())
if [(r['name'],r['text'],r['gap'],r['sfx']) for r in rows]!=[(a,b,c,d) for a,b,c,*d in cfg['shots']]:sys.exit('Run --stage voice again after editing the script.')
total=sum(r['count'] for r in rows);print('Timing:',total,'frames,',round(total/24,3),'seconds.')
for r in rows:
 tag=hashlib.sha256(json.dumps([r['text'],cfg['voice'],cfg.get('rate','+6%')]).encode()).hexdigest()[:16]
 if r['file']!=tag+'.mp3':sys.exit('Refresh the voice cache with --stage voice')
lines=['# '+cfg['title'],'',cfg.get('genre',''),'','| Seconds | Shot | Narration |','|---|---|---|']
for r in rows:lines.append('| %.2f–%.2f | %s | %s |'%(r['first']/24,(r['first']+r['count'])/24,r['name'],r['text']))
(out/'script.md').write_text('\n'.join(lines)+'\n')
if stage in ('proof','render','all'):
 blender=os.getenv('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
 if not Path(blender).exists():sys.exit('Set BLENDER to the Blender executable.')
 blend=out/'AfterHours.blend'
 def render(*args):run(blender,'-b',*args)
 if not blend.exists():render('--python-exit-code','1','-P','room.py')
 if stage!='proof' and any(c[1]=='actor' for cuts in cfg.get('cuts',{}).values() for c in cuts):
  (out/'actor').mkdir(exist_ok=True)
  if not all((out/'actor'/f'{i:04}.png').exists() for i in range(1,313)):
   render(blend,'-o',str(out/'actor'/'####'),'-a')
 for part in cfg.get('renderers',['mystery.py','reaction.py']):
  if not re.fullmatch(r'[a-zA-Z0-9_-]+\.py',part):raise ValueError(part)
  render(blend,'--python-exit-code','1','-P',out/part,'--',out,*(['--test'] if stage=='proof' else []))
if stage in ('edit','check','all'):
 missing=[]
 for r in rows:
  for end,key,first,last in cfg.get('cuts',{}).get(r['name'],[[1,r['name'],0,r['count']-1]]):
   for num in range(min(first,last),max(first,last)+1):
    path=out/'actor'/f'{num:04}.png' if key=='actor' else out/'shots'/f'{key}-{num:04}.png'
    if not path.is_file() or path.stat().st_size==0:missing.append(str(path))
 if missing:sys.exit('Missing %s frames, starting with %s'%(len(missing),missing[0]))
 if stage!='check':
  run(sys.executable,here/'sound.py',out)
  run('node',here/'edit.cjs',out)
 film=out/'film.mp4'
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',film]))['streams']
 v=next(x for x in streams if x['codec_type']=='video')
 a=next(x for x in streams if x['codec_type']=='audio')
 if (v['width'],v['height'],int(v['nb_frames']))!=(720,1280,total) or abs(float(a['duration'])-total/24)>.06:sys.exit('Timing or size mismatch')
 run('ffmpeg','-v','error','-xerror','-i',film,'-f','null','-')
 run('ffmpeg','-v','error','-y','-i',film,'-vf',f'fps=18/{total/24},scale=180:320,tile=6x3','-frames:v','1',out/'review.jpg')
 print(film)
