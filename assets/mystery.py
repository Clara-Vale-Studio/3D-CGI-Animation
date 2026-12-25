# Executed in Blender with a packed character scene loaded. No edits to source .blend.
import bpy as b,os,sys,math,json
from pathlib import Path
from math import pi,sin,cos,radians as rad
from mathutils import Vector as V
s=b.context.scene;O=b.data.objects
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
shots=json.loads((root/'voice/timeline.json').read_text())
test='--test' in sys.argv
dest=root/('proof' if test else 'shots');dest.mkdir(exist_ok=True)
s.render.resolution_percentage=36 if test else 85;s.eevee.taa_render_samples=4 if test else 10
cam=s.camera
for obj in [cam,cam.data,O['Hinge']]:obj.animation_data_clear()
O['Hinge'].rotation_euler.z=0
for ob in O:
 if ob.type=='MESH' and ob.name.startswith(('Wolf3D','Eye')):ob.hide_render=True
# geometry helpers from this skill's set builder
src=(Path(__file__).parent/'room.py').read_text()
exec(src[src.index('def mat('):src.index("wood=mat(")])
exec(src[src.index('def shape('):src.index("box('patio'")])
def label(body,loc,size,material,rotation=(pi/2,0,0),parent=None):
 c=b.data.curves.new('label','FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.0004;c.materials.append(material)
 o=b.data.objects.new(body,c);s.collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=rotation;return o
def empty(title,xyz):
 ob=b.data.objects.new(title,None);s.collection.objects.link(ob);ob.location=xyz;return ob
def E(x):x=max(0,min(1,x));return x*x*(3-2*x)
def look(p,q,lens,ap=5.6):
 cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(V(q)-V(p)).to_track_quat('-Z','Y');cam.data.lens=lens
 cam.data.dof.focus_distance=(V(p)-V(q)).length;cam.data.dof.aperture_fstop=ap
black=mat('black rubber',(.008,.012,.019),.32)
bone=mat('cream',(.74,.63,.46),noise=93);metal=mat('satin gold',(.94,.48,.083),.34,.53)
red=mat('ribbon',(.67,.012,.014),noise=140);gold=mat('foil',(1,.64,.16),.28,.35)
screen=mat('screen',(.002,.007,.012));digits=mat('LCD',(1,.135,.035),lit=3.6)
teal=mat('indicator',(.025,.92,.62),lit=2.2)
white=mat('clean plastic',(.68,.7,.73))
# Clock next to bed
box('digital clock',(.48,-3.112,.847),(.34,.142,.145),black,.025)
box('screen',(.48,-3.183,.847),(.314,.014,.118),screen,.006)
digit=label('2:13',(.466,-3.191,.85),.108,digits)
label('AM',(.597,-3.191,.833),.022,digits)
for z in [.814,.832]:ball('led',(.36,-3.194,z),(.006,.005,.006),digits)
lamp('clock fill','POINT',(.45,-3.27,.87),.27,(1,.084,.025),.06)
# brass key, ring and numbered pendant
pivot=empty('Ribbon anchor',(-.36,-.146,1.145))
b.ops.mesh.primitive_torus_add(major_radius=.035,minor_radius=.004,major_segments=40,minor_segments=8)
ring=b.context.object;ring.parent=pivot;ring.rotation_euler=(0,pi/2,0);ring.data.materials.append(metal)
box('lanyard',(0,0,-.111),(.033,.007,.18),red,.002,pivot)
for dx in [-.013,.013]:box('thread',(dx,-.004,-.112),(.0015,.001,.166),gold,0,pivot)
box('brass luggage tag',(0,0,-.265),(.121,.015,.161),metal,.007,pivot)
box('enamel',(0,-.008,-.265),(.104,.002,.143),black,.001,pivot)
box('inset',(0,-.009,-.265),(.099,.001,.138),gold,0,pivot)
label('07',(0,-.011,-.268),.073,black,parent=pivot)
label('ROOM',(0,-.011,-.218),.016,black,parent=pivot)
box('stripe',(0,-.011,-.311),(.066,.001,.003),red,0,pivot)
cyl('stud',(0,-.009,-.193),(.012,.012,.009),metal,0,pivot,(pi/2,0,0))
key=empty('key loop',(0,0,0));key.parent=pivot;key.location=(.008,.001,-.025);key.rotation_euler.y=-.53
cyl('key bow',(0,0,-.022),(.049,.049,.007),metal,0,key,(pi/2,0,0))
box('key blade',(0,0,-.075),(.014,.007,.084),metal,.002,key)
for i in range(3):box('teeth',(.006,0,-.104+i*.008),(.022-.004*(i%2),.007,.004),metal,0,key)
pad=empty('towel',(-.34,-.082,.876))
for i in range(3):
 box('fold',(0,-i*.026+.025,0),(.33,.031,.205-i*.012),bone,.015,pad)
for x in [-.117,-.104]:box('stitch',(x,-.043,0),(.005,.002,.17),red,.001,pad)
# wall unit
box('unit',(0,-.272,2.71),(1.02,.26,.336),white,.05)
box('vent',(0,-.397,2.628),(.88,.027,.105),black,.013)
slats=[box('vane',(0,-.415,2.595+.032*i),(.866,.043,.012),white,.004) for i in range(3)]
led=label('18°',(.15,-.411,2.773),.066,teal)
label('A I R',(-.334,-.406,2.765),.032,black)
# phone stands between the bed and the door
phone=empty('phone',(-.18,-1.68,1.02))
box('case',(0,0,0),(.098,.015,.195),black,.007,phone)
box('lenses',(0,.009,.058),(.063,.009,.056),black,.003,phone)
for x,z in [(-.017,.068),(.013,.048)]:
 cyl('optic',(x,.015,z),(.024,.024,.009),metal,.003,phone,(pi/2,0,0))
 cyl('glass',(x,.021,z),(.02,.02,.005),screen,.001,phone,(pi/2,0,0))
box('display',(0,-.008,0),(.089,.002,.18),b.data.materials['marine'],0,phone)
label('REC',(.006,-.01,.066),.018,white,parent=phone)
ball('led',(-.024,-.011,.066),(.009,.005,.009),digits,parent=phone)
label('02:12:59',(0,-.01,-.048),.015,white,parent=phone)
cyl('tripod',(0,0,-.56),(.024,.024,.96),black,0,phone)
for o in s.objects:
 if o.type=='LIGHT' and o.name in ['day','sun','warm','rim']:o.data.energy*=.04
 if o.name.startswith('lamp'):o.hide_render=False
s.world.color=(.038,.069,.145)
lamp('interior key','AREA',(-1.55,-1.44,2),74,(1,.62,.3),1.08,(0,0,1.1))
lamp('cool fill','AREA',(1.4,-1.14,1.84),46,(.3,.58,1),.93,(0,0,1.25))
lamp('patio night','AREA',(1,2.1,2.7),91,(.34,.59,1),2.4,(0,0,1.15))
lamp('air light','AREA',(-.65,-1.12,2.38),22,(.4,.7,1),.64,(0,-.28,2.7))
lamp('kicker','AREA',(-.86,-2.28,1.63),35,(.49,.65,1),.74,(0,-1.46,1.05))
def shot(n,u,t,r):
 phone.location.x=-.18 if n=='phone' else 15
 pad.location.x=-.34 if n in ('again','quiet') else (-.34-.65*(1-E(u*2)) if n=='pad' else 15)
 digit.data.body='2:12' if n=='time' else '2:13'
 on=E((u-.54)*5) if n=='fan' else (E((u-.55)*5) if n=='again' else 1)
 for o in slats:o.rotation_euler.x=.12+on*1.1
 led.hide_render=on<.25
 a=.29
 if n=='swing':
  x=t-r['duration']
  a-=.77*E((t-.24)/1.44)*(1-E((x+.44)/.48))
  for start,length,amp in [(.04,.39,.41),(.43,.32,.21),(.75,.25,.096)]:
   if start<x<start+length:a-=amp*sin(pi*(x-start)/length)
 if n=='air':a-=.13*E((u-.53)*2.2)
 if n in ('quiet','pad','again'):a=.04
 if n=='quiet':a-=.35*sin(pi*min(1,u*1.55))
 pivot.rotation_euler.x=a;key.rotation_euler.y=-.46+.04*sin(t*5) if n=='swing' else -.46
 if n in ('clock','time','again') and (n!='clock' or t<2.43) and (n!='again' or u<.5):
  sign=1 if n=='time' else -1
  look((.48+sign*(.16-.11*u),-4.29+.19*u,1.04),(.48,-3.16,.85),43+8*u,5)
 elif n=='clock':look((-1.53+.27*u,1.41-.55*u,1.28+.47*u),(-.985,.046,1.66),45,4)
 elif n in ('front','dark'):
  j=t-r['duration'];trem=.006*sum(math.exp(-18*(j-d)) if j>=d else 0 for d in [.04,.43,.75])
  look((.09,3.17-.72*u,1.52),(-.04+trem,0,1.23),39+3*u)
 elif n=='wake':look((-2.05,2.57,2.94),(0,.88,1.17),24,16)
 elif n=='phone':
  if u<.44:look((.12,-1.34,1.14),(-.18,-1.68,1.06),56,6)
  else:look((-.26+.07*u,-2.17-.31*u,1.08),(-.18,-1.68,1.04),44,9)
 elif n in ('fan','again'):look((.32-.32*u,-2.58+.22*u,2.15+.22*u),(0,-.34,2.69),43+4*u,8)
 elif n=='tag' and u<.42:look((-.78+.25*u,-1.29,1.4),(-.37,-.13,1.116),48+24*u,5)
 elif n=='swing':
  look((-1.12-.15*u,-.62+.22*u,1.04),(-.36,-.15,.941),41+3*u,12)
 elif n=='quiet':look((.33,-.28-.14*u,.94),(-.36,-.13,.905),49,11)
 elif n=='pad':look((-.89+.38*u,-.9,1.25-.25*u),(-.36,-.107,.907),43+12*u,8)
 else:look((-.57+.21*u,-1.04+.29*u,1.02),(-.36,-.12,.939),49+9*u,7)
for r in shots:
 n=r['name']
 if n in ['walk','handle','enter','rest','sleep']:continue
 if os.getenv('ONLY') and n not in os.environ['ONLY'].split(','):continue
 num=r['count']
 for i in ([int(num*.32),int(num*.8)] if test else range(num)):
  path=dest/f'{n}-{i:04}.png'
  if not test and path.exists() and not os.getenv('ONLY'):continue
  shot(n,i/(num-1),i/24,r);s.render.filepath=str(path);b.ops.render.render(write_still=True)
