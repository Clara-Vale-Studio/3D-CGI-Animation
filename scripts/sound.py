import numpy as np,subprocess,wave,sys,json
from pathlib import Path
p=Path(sys.argv[1]);tl=json.loads((p/'voice/timeline.json').read_text())
sr=48000
N=sum(x['count'] for x in tl)*2000
voice=np.zeros(N);fx=np.zeros(N);rng=np.random.default_rng(19)
def add(t,a):
 i=int(t*sr);n=min(len(a),N-i)
 if i>=0 and n>0:fx[i:i+n]+=a[:n]
def sound(t,d,vol,band,attack=.01,tail=0,partials=()):
 n=int(d*sr);time=np.arange(n)/sr
 f=np.fft.rfftfreq(n,1/sr);lo,hi=band
 signal=np.fft.irfft(np.fft.rfft(rng.normal(size=n))*np.exp(-.5*((f-(lo+hi)*.5)/((hi-lo)*.38))**2),n)
 signal/=max(signal.std(),.001)
 for hz,g in partials:signal+=g*np.sin(2*np.pi*hz*time)
 env=(1-np.exp(-time/attack))*np.exp(-tail*time)*np.minimum(1,(d-time)/min(.055,d*.28))
 add(t,signal*vol*env)
def tap(t,g):
 sound(t,.29,g*.10,(108,310),.001,27,[(188,1.85),(352,.7),(661,.55)])
 sound(t,.11,g*.07,(680,2800),.0006,72,[(1298,.54)])
 sound(t+.007,.29,g*.022,(44,125),.003,21)
for x in tl:
 off=x['first']/24;ln=x['count']/24
 pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(p/'voice'/x['file']),'-ac','1','-ar','48000','-f','f32le','-'])
 a=np.frombuffer(pcm,dtype='<f4').astype(float);i=int(x['start']*sr);a=a[i:i+min(x['count']*2000,round(x['duration']*sr))]
 a[:160]*=np.linspace(0,1,160);a[-430:]*=np.linspace(1,0,430)
 voice[x['first']*2000:x['first']*2000+len(a)]=a
 if 'knock' in x['sfx']:
  for dt,g in zip([.04,.43,.75],[.96,.74,.59]):tap(off+x['duration']+dt,g)
 if 'click' in x['sfx']:
  tm=off+ln*(.74 if x['name']=='again' else .545)
  sound(tm,.16,.071,(1100,3400),.001,56,[(621,1.8)])
  sound(tm,min(6.9,N/sr-tm),.014,(65,220),.43,0,[(93,.32)])
  sound(tm,1.67,.009,(340,1300),.33,1)
 if x['name']=='walk':
  for t in [.34,1.05,1.79,2.42]:sound(off+t,.3,.065,(62,250),.002,19,[(98,1.25)])
 if x['name']=='handle':
  for t in [.75,.88]:sound(off+t,.23,.047,(340,1050),.001,34,[(967,1.2)])
 if x['name']=='quiet':sound(off+.63*ln,.19,.022,(85,160),.004,35)
 if x['name'] in ('rest','pad','quiet'):sound(off+.3,1.27,.012,(235,1100),.26,1)
for t in np.arange(0,N/sr,2.4):sound(t,2.85,.003,(56,320),.4,.08)
for d,g in [(.035,.13),(.083,.085),(.151,.048)]:
 k=int(d*sr);fx[k:]+=fx[:-k]*g
speech=voice*(.126/max(.001,voice.std()))
out=speech+fx
cfg=json.loads((p/'episode.json').read_text())
music=cfg.get("music",{})
if music is not False and music.get("enabled",True):
 path=p/music.get("file","underscore.wav")
 if not path.is_file():
  if "file" in music:raise FileNotFoundError(path)
  path=Path(__file__).resolve().parents[1]/"assets"/"underscore.wav"
 raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-ac","1","-ar",str(sr),"-f","f32le","-"])
 cue=np.frombuffer(raw,dtype="<f4").astype(float)
 if len(cue)<sr or cue.std()<.00001:raise ValueError("Invalid music cue")
 # The original 53.8 s piece resolves over the last phrase. Repeat an interior passage for longer narration.
 if len(cue)+sr//20<N:
  loop=cue[:round(.88*len(cue))];cross=min(sr, len(loop)//5)
  n=int(np.ceil((N-len(cue))/(len(loop)-cross)))
  u=np.linspace(0,np.pi/2,cross)
  for _ in range(n):
   cue=np.r_[loop[:-cross],loop[-cross:]*np.cos(u)+cue[:cross]*np.sin(u),cue[cross:]]
 if len(cue)>N:
  cue=cue[:N].copy()
  k=min(960,N);cue[-k:]*=np.linspace(1,0,k)
 bed=np.pad(cue,(0,N-len(cue)))
 gain=np.ones(N)
 def duck(a,b,db):
  i=max(0,int(a*sr));j=min(N,int(b*sr))
  if i>=j:return
  lo=max(0,i-int(.14*sr));hi=min(N,j+int(.28*sr));g=10**(-abs(db)/20)
  gain[lo:hi]=np.minimum(gain[lo:hi],np.r_[np.linspace(1,g,i-lo),np.full(j-i,g),np.linspace(g,1,hi-j)])
 for x in tl:
  a=x["first"]/24;b=a+x["count"]/24
  if "knock" in x["sfx"]:duck(a+x["duration"]-.07,b,music.get("duck_db",10))
  if "click" in x["sfx"]:duck(a+.49*(b-a),a+.85*(b-a),4)
  if x["name"] in music.get("quiet_shots",[]):duck(a,b,28)
 bed*=speech.std()*10**(music.get("relative_db",-17)/20)/max(1e-6,bed.std())
 out+=bed*gain
 print("Music relative to speech after ducking (RMS dB)",round(20*np.log10(max(1.e-8,(bed*gain).std())/max(1.e-8,speech.std())),2))
out=.93*np.tanh(out/.93)
with wave.open(str(p/'mix.wav'),'wb') as w:
 w.setparams((1,2,sr,0,'NONE','NONE'));w.writeframes((out*32767).astype('<i2').tobytes())
