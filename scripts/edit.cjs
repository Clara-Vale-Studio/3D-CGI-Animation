const {loadImage,createCanvas}=require('@napi-rs/canvas'),path=require('path'),fs=require('fs'),{once}=require('events'),{spawn}=require('child_process')
const root=path.resolve(process.argv[2]),load=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8')),cfg=load('episode.json'),rows=load('voice/timeline.json')
const W=720,H=1280,c=createCanvas(W,H),g=c.getContext('2d'),fps=24
const font=process.env.GAME_FONT||'Arial'
function letter(text,x,y,size,fill='white',align='left',outline=0){
 g.textAlign=align;g.textBaseline='middle';g.font='bold '+size+'px "'+font+'"';g.fillStyle=fill;g.lineJoin='round'
 if(outline){g.lineWidth=outline;g.strokeStyle='#11151ce8';g.strokeText(text,x,y)}
 g.fillText(text,x,y)
}
function words(r,t){
 if(cfg.captions===false)return
 let i=r.words.findIndex((w,j)=>t>=w[1]-r.start-.055&&t<Math.min((r.words[j+1]?.[1]??1e5)-.055,w[1]+w[2]+.24)-r.start)
 if(i<0)return
 let groups=[],a=[]
 g.font='bold 53px "'+font+'"'
 for(let j=0;j<r.words.length;j++){
  let txt=r.words[j][0]
  if(a.length>=3||g.measureText([...a.map(e=>e.txt),txt].join(' ')).width>608){groups.push(a);a=[]}
  a.push({j,txt})
 }
 groups.push(a)
 const hints=cfg.phrases?.[r.name]
 if(hints){
   let index=0
   const chunks=hints.map(line=>line.split(/\s+/).map(txt=>({txt,j:index++})))
   const norm=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu,'')
   if(index===r.words.length && chunks.flat().every(({txt,j})=>norm(txt)===norm(r.words[j][0])))groups=chunks
 }
 const group=groups.find(q=>q.some(v=>v.j===i))
 let size=53;let w=g.measureText(group.map(x=>x.txt).join(' ')).width
 if(w>612)size=Math.floor(53*612/w)
 g.font='bold '+size+'px "'+font+'"'
 let x=(720-g.measureText(group.map(x=>x.txt).join(' ')).width)/2
 for(const {txt,j} of group){
  letter(txt,x,cfg.textY?.[r.name]??941,size,j===i?'#ffda54':'white','left',10);x+=g.measureText(txt+' ').width
 }
}
function fx(r,t){
 if(!(cfg.security||[]).includes(r.name))return
 g.fillStyle='#0e1c2850';g.fillRect(0,0,W,H)
 for(let j=0;j<H;j+=6){g.fillStyle='#02081619';g.fillRect(0,j,W,2)}
 g.fillStyle='#111820ad';g.fillRect(37,83,643,64)
 letter('CAM 03   /   HALL',58,116,26)
 letter('02:13:0'+Math.floor(t),653,116,27,'white','right')
 if(t%1<.72){g.fillStyle='#ff4947';g.beginPath();g.arc(430,115,9,0,Math.PI*2);g.fill()}
}
async function run(){
 const args=['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','720x1280','-r','24','-i','pipe:0','-i',path.join(root,'mix.wav'),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-crf','16','-preset','fast','-c:a','aac','-b:a','192k','-movflags','+faststart',path.join(root,'film.tmp.mp4')]
 const enc=spawn('ffmpeg',args,{stdio:['pipe','ignore','inherit']});const done=once(enc,'close')
 for(let r of rows){
  let cuts=cfg.cuts?.[r.name]||[[1,r.name,0,r.count-1]]
  let last=0
  for(let [end,key,start,finish] of cuts){
   const until=Math.round(end*r.count)
   for(let i=last;i<until;i++){
    let n=Math.round(start+(finish-start)*(i-last)/Math.max(1,until-last-1))
    let file=path.join(root,key==='actor'?'actor':'shots',(key==='actor'?'':key+'-')+String(n).padStart(4,'0')+'.png')
    const img=await loadImage(file);g.drawImage(img,0,0,W,H);fx(r,i/fps);words(r,i/fps)
    if(!enc.stdin.write(c.data()))await once(enc.stdin,'drain')
   }
   last=until
  }
  if(last!==r.count)throw Error('Incomplete cuts '+r.name)
  console.log('Finished '+r.name)
 }
 enc.stdin.end();let [exit]=await done;if(exit)throw Error('ffmpeg failed')
 fs.renameSync(path.join(root,'film.tmp.mp4'),path.join(root,'film.mp4'))
}
run().catch(e=>{console.error(e);process.exit(1)})
