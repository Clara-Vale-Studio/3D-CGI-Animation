import bpy as b,math,os,sys,json,struct,random
from math import sin,cos,pi,radians as rad
from mathutils import Vector as V, Quaternion as Q, Matrix
random.seed(12)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=24;s.frame_start=1;s.frame_end=312
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=20
s.eevee.taa_render_samples=20
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Dusk');s.world.color=(.23,.32,.48)
def glb(f):b.ops.import_scene.gltf(filepath=os.path.abspath(f+'.glb'))
glb('vis')
A=b.data.objects['Armature'];B=A.pose.bones
buf=open('vis.glb','rb').read()
nodes=json.loads(buf[20:20+struct.unpack('<I',buf[12:16])[0]])['nodes']
X=lambda a:Q((1,0,0),rad(a))
Y=lambda a:Q((0,1,0),rad(a))
Z=lambda a:Q((0,0,1),rad(a))
rest={}
def recur(i,q):
 n=nodes[i];r=n.get('rotation',[0,0,0,1]);q=q@Q((r[3],r[0],r[1],r[2]))
 rest[n.get('name','')]=X(90)@q@X(-90)
 for j in n.get('children',[]):recur(j,q)
recur(next(i for i,n in enumerate(nodes) if n.get('name')=='Armature'),Q())
old=set(b.data.objects);glb('walk')
def motion(f):
 s.frame_set(f)
 return {p.name:b.data.objects[p.name].matrix_world.to_quaternion()@rest[p.name].inverted() for p in B if p.name in b.data.objects},b.data.objects['Hips'].matrix_world.translation.copy()
walk=[motion(i) for i in range(47)]
for o in set(b.data.objects)-old:b.data.objects.remove(o,do_unlink=True)
def mat(name,c,r=.55,met=0,lit=0,noise=0):
 m=b.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met
 if lit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=lit
 if noise:
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=noise
  tex=t.nodes.new('ShaderNodeTexCoord');t.links.new(tex.outputs['Object'],n.inputs['Vector'])
  ramp=t.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[x*.48 for x in c],1);ramp.color_ramp.elements[1].color=(*[x*1.26 for x in c],1)
  t.links.new(n.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Base Color'])
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.012;t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
 return m
wood=mat('walnut',(.27,.094,.038),noise=6); oak=mat('honey',(.52,.24,.085),noise=12);black=mat('bronze',(.025,.032,.038),.32,.48)
brass=mat('brass',(.73,.35,.115),.26,.72); wall=mat('plaster',(.64,.49,.35),noise=24); blue=mat('marine',(.033,.115,.135),noise=16)
linen=mat('linen',(.85,.75,.59),noise=98); blanket=mat('throw',(.045,.17,.23),noise=72)
light=mat('amber',(1,.53,.19),lit=4); glass=mat('horizon',(.58,.78,1),lit=1.15);red=mat('terra',(.55,.135,.052),noise=30)
def shape(kind,n,l,d,m,r=0,parent=None,rot=(0,0,0)):
 if kind==0:b.ops.mesh.primitive_cube_add(size=1)
 elif kind==1:b.ops.mesh.primitive_cylinder_add(vertices=36,radius=.5,depth=1)
 else:b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=.5)
 o=b.context.object;o.name=n;o.dimensions=d;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.parent=parent;o.location=l;o.rotation_euler=rot;o.data.materials.append(m)
 if r:
  bevel=o.modifiers.new('soft edges','BEVEL');bevel.width=r;bevel.segments=4;bevel.harden_normals=True
 if kind==2:
  for f in o.data.polygons:f.use_smooth=True
 return o
def box(*a,**k):return shape(0,*a,**k)
def cyl(*a,**k):return shape(1,*a,**k)
def ball(*a,**k):return shape(2,*a,**k)
def lamp(name,t,l,e,c,size,target=None):
 d=b.data.lights.new(name,t);d.energy=e;d.color=c
 if t=='AREA':d.shape='DISK';d.size=size
 elif t=='SUN':d.angle=size
 else:d.shadow_soft_size=size
 o=b.data.objects.new(name,d);s.collection.objects.link(o);o.location=l
 if target:o.rotation_euler=(V(target)-V(l)).to_track_quat('-Z','Y').to_euler()
 return o
def txt(st,l,w,m):
 cu=b.data.curves.new('room','FONT');cu.body=st;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=w;cu.extrude=.006;cu.bevel_depth=.001;cu.materials.append(m)
 ob=b.data.objects.new(st,cu);s.collection.objects.link(ob);ob.location=l;ob.rotation_euler=(pi/2,0,pi)
box('patio',(0,4,-.12),(9,8,.22),black)
for i in range(8):
 for j in range(6):box('stone',(i-3.5,j+.5,-.042),(.994,.994,.08),wall,.005)
for x in [-2.3,2.3]:
 box('facade',(x,-.105,1.7),(3.4,.21,3.4),wall)
for x in [-.63,.63]:box('jamb',(x,0,1.18),(.08,.33,2.36),black,.009)
box('lintel',(0,0,2.85),(1.3,.26,1.02),wall)
for i in range(20):box('lath',(1.52+i*.12,.03,1.58),(.087,.11,3.16),wood if i%3 else oak,.005)
box('plaque',(-.995,.018,1.64),(.44,.07,.56),blue,.021);txt('07',(-.995,.06,1.68),.258,brass)
box('sconce',(-.99,.115,2.08),(.15,.19,.34),black,.015)
box('led',(-.99,.12,1.91),(.13,.16,.024),light)
lamp('doorlight','POINT',(-1,.22,1.85),9,(1,.5,.17),.11)
hinge=b.data.objects.new('Hinge',None);s.collection.objects.link(hinge);hinge.location=(.58,0,0)
box('door',(-.58,0,1.166),(1.16,.08,2.326),blue,.009,hinge)
for i in range(10):box('inlay',(-.58,.044,.17+i*.216),(1.12,.007,.005),black,0,hinge)
for side in [-1,1]:
 box('lock',(-1.025,side*.055,1.115),(.087,.035,.26),black,.01,hinge)
 cyl('axle',(-1.025,side*.1,1.143),(.039,.039,.08),brass,.004,hinge,(pi/2,0,0))
 box('lever',(-.932,side*.14,1.143),(.218,.036,.034),brass,.009,hinge)
for x in [-1.58,1.15]:
 cyl('pot',(x,.38,.25),(.45,.45,.52),red,.025)
 for i in range(13):
  q=i*2.4;h=random.uniform(.44,.92)
  ball('leaf',(x+.104*cos(q),.38+.104*sin(q),.5+h*.32),(.083,.045,h),blue if i%2 else mat('sage',(.11,.2,.076)),rot=(.36,0,q))
for j in range(12):
 box('rail',(2.42,.4+j*.53,.53),(.045,.045,1.06),black)
box('railing',(2.42,3,1.06),(.095,6,.08),wood,.01)
box('sky',(0,8.25,2),(40,.1,12),glass)
for i in range(13):
 x=random.uniform(-7,7);h=random.uniform(.65,2.0)
 box('skyline',(x,7.2,h*.5),(.83,.8,h),blue if i%2 else wall)
# Interior
box('floor',(0,-3.4,-.065),(9,7,.12),wood)
for i in range(34):box('board',(0,-.1-i*.2,-.017),(8,.198,.034),wood if i%4 else oak,.002)
box('back',(0,-6,1.65),(8,.2,3.3),blue)
box('wall',(3.45,-3,1.65),(.18,6,3.3),blue)
box('ceiling',(0,-3,3.24),(8,6,.18),wall)
box('window',(-3.5,-3,1.65),(.1,6,3.3),glass)
for i in range(15):box('blinds',(-3.36,-3,.33+.19*i),(.15,6,.065),wood,.007,rot=(0,-.52,0))
box('rug',(1.64,-4.07,.015),(3.1,2.76,.025),blanket,.012)
for i in range(3):box('weave',(1.64,-5.27+i*.052,.03),(3.07,.014,.004),linen)
cx=1.67
box('bed base',(cx,-3.48,.22),(1.69,2.25,.39),wood,.052)
box('mattress',(cx,-3.48,.47),(1.64,2.19,.23),linen,.095)
box('bedspread',(cx,-4.06,.583),(1.68,1.12,.055),blanket,.026)
for i in range(3):box('stitch',(cx,-4.44+i*.036,.613),(1.66,.011,.004),oak)
box('bed head',(cx,-2.32,.75),(1.78,.135,1.28),wood,.06)
for i in range(8):box('pad',(cx-.735+i*.21,-2.41,.945),(.208,.13,.75),blue,.042)
box('pillow',(cx,-3.13,.645),(1.12,.69,.174),linen,.086)
for x in [cx-1.23,cx+1.23]:
 box('nightstand',(x,-2.97,.32),(.56,.64,.62),wood,.032)
 for z in [.23,.477]:
  box('drawer',(x,-3.297,z),(.51,.04,.217),oak,.011);ball('knob',(x,-3.338,z),(.06,.065,.06),brass)
 cyl('foot',(x,-2.9,.652),(.24,.24,.032),brass,.01);cyl('stem',(x,-2.9,.82),(.037,.037,.34),black)
 cyl('lamp',(x,-2.9,1.07),(.335,.335,.32),light,.017)
 lamp('glow','POINT',(x,-3.09,1.04),40,(1,.386,.11),.26)
for i in range(3):box('book',(.48,-3.12,.662+.043*i),(.29,.205,.041),[blue,linen,red][i],.006,rot=(0,0,i*.14))
lamp('sun','SUN',(-4,4,5),2.9,(1,.72,.45),.09,(0,0,0))
lamp('day','AREA',(0,2.6,4),370,(.8,.89,1),4,(0,1,1))
lamp('warm','AREA',(-2.83,-4.2,2.55),270,(1,.59,.31),2.7,(1,-3.7,.8))
lamp('rim','AREA',(3.1,-3.8,2.74),126,(.42,.67,1),2,(1.6,-3,.93))
for o in s.objects:
 if o.name.split('.')[0] in ['bed base','mattress','bedspread','stitch','pillow']:o.location.z-=.065
for i in range(23):
 x=random.uniform(-6,6);h=random.uniform(.9,2.6)
 box('tower',(x,7.9,h/2),(.68,.4,h),blue if i%2 else wall)
 for j in range(3):
  for k in range(2):box('pane',(x-.14+.28*k,7.686,h-.18-.32*j),(.14,.02,.19),light if (i+j)%4==1 else black)
cam=b.data.objects.new('Camera',b.data.cameras.new('Cinema'));s.collection.objects.link(cam);s.camera=cam
cam.data.clip_start=.035;cam.data.clip_end=80
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def ler(a,c,t):return a+(c-a)*t
def view(p,d,l):
 cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(V(d)-V(p)).to_track_quat('-Z','Y');cam.data.lens=l
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(V(d)-V(p)).length;cam.data.dof.aperture_fstop=4.5
def key(o,*ns):
 for n in ns:o.keyframe_insert(n,frame=f)
def pose(f):
 t=(f-1)/24
 def E(a,c):return ease((t-a)/(c-a))
 # armature deltas in world coordinates
 M={};root=V((0,0,0))
 for n in B.keys():M[n]=Q()
 def aim(n,v):M[n]=(B[n].bone.tail_local-B[n].bone.head_local).rotation_difference(V(v))
 def walkat(x):
  i=min(45,int(x));w=x-i;u,p=walk[i];v,q=walk[i+1]
  for n in u:M[n]=u[n].slerp(v[n],w)
  return p.lerp(q,w)
 def arms():
  for side,sign in [('Right',-1),('Left',1)]:
   aim(side+'Arm',(sign*.12,.13,-1));aim(side+'ForeArm',(sign*.09,-.24,-1));M[side+'Hand']=M[side+'ForeArm']
   aim(side+'UpLeg',(sign*.024,-.102,-1));aim(side+'Leg',(sign*.024,.098,-1))
 def reach(wrist,w):
  start=V((-.166,.038,1.503))+root-V((0,-.01,1.019))
  d=wrist-start;axis=d.normalized();l=min(.539,d.length)
  pole=V((-.88,.15,-1));pole=(pole-axis*pole.dot(axis)).normalized()
  q=(.285**2-.252**2+l*l)/(2*l)
  elbow=start+axis*q+pole*max(0,.285**2-q*q)**.5
  saved=M.copy();aim('RightArm',elbow-start);aim('RightForeArm',wrist-elbow)
  M['RightHand']=M['RightForeArm']
  for n in ['RightArm','RightForeArm','RightHand']:M[n]=saved[n].slerp(M[n],w)
 opening=E(3.48,4.98)
 hinge.rotation_euler.z=1.51*opening;key(hinge,'rotation_euler')
 blink=sum(E(i,i+.086)-E(i+.129,i+.245) for i in (1.35,3.8,5.35,7.64,9.68))+E(11.7,12.32)
 if t<6.5:
  arms();idle=M.copy()
  if t<4.25:
   p=walkat(min(45,t*18.9));blend=E(2.08,2.6)
   for n in M:M[n]=M[n].slerp(idle[n],blend)
   root=(p+V((0,3.76,.014))).lerp(V((0,.54,1.015)),blend)
   root.y-=.27*E(3.55,4.3)
   M['Head']=M['Head']@X(16*E(2.1,2.98))@Z(-16*E(2.15,2.9))
   a=1.51*opening
   handle=V((.58-.94*cos(a)-.14*sin(a),-.94*sin(a)+.14*cos(a),1.143))
   reach(handle+V((.006,.126,.079)),E(2.36,3.21)*(1-E(3.91,4.23)))
  else:
   p=walkat(4+(t-4.25)*18.45);root=p+V((-.045,.47,.014))
   M['Head']=M['Head']@Z(24*E(5.14,6.32))
  if t<2.5:
   view((-1.67+E(0,2.5)*.47,root.y+2.19,1.32+.34*E(0,2.5)),(0,root.y-.36,1.04+.21*E(0,2.5)),37+5*t)
  elif t<4.25:
   view((-1.39,1.19-.20*E(2.5,4.25),1.46),(-.29,.17-.46*opening,1.25),48+3*E(2.5,4.25))
  else:
   view((-.66,-2.34-(t-4.25)*1.07,1.52),(0,root.y,1.17+.18*E(4.25,6.5)),35+4*E(4.25,6.5))
 else:
  arms()
  sit=E(6.68,8.12);lie=E(8.38,10.73);up=E(8.61,10.12)
  root=V((cx,ler(-4.845,-4.268,sit)+.46*E(9.21,10.34),1.014-.355*sit+.02*lie))
  bend=24*sin(pi*sit)-91*lie+1.1*sin(t*3.1)
  for n in ['Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder']:M[n]=X(bend)
  M['Head']=X(bend+9*sit-7*lie+7*sin(pi*lie))@Z(10*sin(4*t)*.22-12*E(10.65,11.71))@Y(3*lie)
  for side,sg in [('Right',-1),('Left',1)]:
   M[side+'UpLeg']=X(-83*sit-16*sin(pi*up)-7*up)
   M[side+'Leg']=X(6*sin(pi*sit)-6*sit-84*up)
   M[side+'Foot']=X(-71*up)
   if t<8.61:
    # Sagittal leg IK, planted heels
    dy=-4.796-root.y-.003;dz=.125-root.z-.005
    dist=min(.899,(dy*dy+dz*dz)**.5)
    flex=math.acos(max(-1,min(1,(dist*dist-.458**2-.444**2)/(2*.458*.444))))
    alpha=math.atan2(dy,-dz)-math.atan2(.444*sin(flex),.458+.444*cos(flex))
    M[side+'UpLeg']=X(math.degrees(alpha)-.7)
    M[side+'Leg']=X(math.degrees(alpha+flex)-5.5)
   else:
    M[side+'Leg']=X(4-94*up)
    M[side+'UpLeg']=X(-83-16*sin(pi*up)-7*up)
   M[side+'Arm']=X(bend*.4+20*sin(pi*sit)-53*lie)@M[side+'Arm']
   M[side+'ForeArm']=X(bend*.4-29*sit-21*lie)@M[side+'ForeArm']
   M[side+'Hand']=M[side+'ForeArm']
  if t<8.5:
   view((-.66,-5.65,1.34+.1*sit),(cx,-4.59,.99-.12*sit),36+5*sit)
  elif t<10.75:
   view((-.52,-4.59+1.04*lie,1.24+.53*lie),(cx,root.y+.30*lie,root.z+.34*(1-lie)),42+5*lie)
  else:
   v=E(10.75,13);view((cx-.17+.13*v,-3.80+.32*v,1.87-.25*v),(cx,-3.215,.79),51+5*v)
 for ey in ['LeftEye','RightEye','HeadTop_End']:M[ey]=M['Head']
 for bone in B:
  name=bone.name
  if 'Hand' in name and not name.endswith('Hand') and (t>=6.5 or 2.4<t<4.25):M[name]=M[name[:name.index('Hand')+4]]
  r=bone.bone.matrix_local.to_quaternion()
  bone.rotation_quaternion=r.inverted()@(M[bone.parent.name].inverted() if bone.parent else Q())@M[name]@r
  key(bone,'rotation_quaternion')
 hip=B['Hips'];hip.location=hip.bone.matrix_local.inverted()@root;key(hip,'location')
 for obj in ['Wolf3D_Head','EyeLeft','EyeRight']:
  kb=b.data.objects[obj].data.shape_keys.key_blocks
  for k in ['eyeBlinkLeft','eyeBlinkRight']:
   if k in kb:kb[k].value=blink;key(kb[k],'value')
 key(cam,'location','rotation_quaternion');key(cam.data,'lens');key(cam.data.dof,'focus_distance')
for f in range(1,313):pose(f)
for i,txt in [(1,'Arrival'),(61,'Handle'),(103,'Inside'),(157,'Sit'),(205,'Recline'),(259,'Rest')]:s.timeline_markers.new(txt,frame=i)
b.ops.file.pack_all()
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('AfterHours.blend'))
