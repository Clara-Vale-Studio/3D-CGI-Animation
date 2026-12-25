from pathlib import Path
import asyncio,hashlib,json,sys,subprocess,time
import edge_tts
def duration(f):
 return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
async def main():
 cfg=json.load(open(sys.argv[1]));out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
 async def segment(shot):
  name,text,gap,*fx=shot
  v=cfg['voice'];rate=cfg.get('rate','+6%')
  tag=hashlib.sha256(json.dumps([text,v,rate]).encode()).hexdigest()[:16]
  mp=out/(tag+'.mp3');wj=mp.with_suffix('.json')
  if not (mp.exists() and wj.exists()):
   for k in range(4):
    try:
     words=[];data=bytearray()
     async for x in edge_tts.Communicate(text,v,rate=rate,boundary='WordBoundary').stream():
      if x['type']=='audio':data.extend(x['data'])
      if x['type']=='WordBoundary':words.append([x['text'],x['offset']/1e7,x['duration']/1e7])
     if not words or not data:raise ValueError('Empty speech or timestamps')
     mp.write_bytes(data);wj.write_text(json.dumps(words));break
    except Exception as exc:
     print(str(exc)[:130],flush=True)
     if k==3:raise
     await asyncio.sleep(1+k)
  words=json.loads(wj.read_text());start=max(0,words[0][1]-.08)
  dur=min(duration(mp),words[-1][1]+words[-1][2]+.13)-start
  print(name,round(dur+gap,2),flush=True)
  return dict(name=name,text=text,file=mp.name,start=start,words=words,duration=dur,gap=gap,sfx=fx)
 rows=[]
 for i in range(0,len(cfg['shots']),3):rows.extend(await asyncio.gather(*[segment(sh) for sh in cfg['shots'][i:i+3]]))
 fps=24;t=0
 for r in rows:
  r['first']=t;r['count']=round((r['duration']+r['gap'])*fps);t+=r['count']
 print('total',t/fps);(out/'timeline.json').write_text(json.dumps(rows,indent=1))
asyncio.run(main())
