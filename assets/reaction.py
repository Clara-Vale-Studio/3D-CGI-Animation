import bpy as b,sys,os,math
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=b.context.scene;O=b.data.objects;c=s.camera
s.render.resolution_percentage=85;s.eevee.taa_render_samples=12
for x in (c,c.data):x.animation_data_clear()
s.frame_set(281)
O['Armature'].animation_data_clear()
for obj in ['Wolf3D_Head','EyeLeft','EyeRight']:
 O[obj].data.shape_keys.animation_data_clear()
for o in O:
 if o.type=='LIGHT' and o.name in ['warm','sun','rim','day']:o.data.energy*=.034
 if o.type=='LIGHT' and o.name.startswith('glow'):o.data.energy*=.22
s.world.color=(.028,.057,.125)
d=b.data.lights.new('moon','AREA');d.energy=18;d.color=(.24,.57,1);d.shape='DISK';d.size=1.3
l=b.data.objects.new('moon',d);s.collection.objects.link(l);l.location=(2.65,-3.5,1.8);l.rotation_euler=(V((1.67,-3.2,.8))-l.location).to_track_quat('-Z','Y').to_euler()
head=O['Armature'].pose.bones['Head'];q=head.rotation_quaternion.copy()
def ease(x):x=min(1,max(x,0));return x*x*(3-2*x)
for i in ([4,36,71] if '--test' in sys.argv else range(76)):
 u=i/75;wake=ease((i-13)/5);turn=ease((i-17)/26)
 for ob in ['Wolf3D_Head','EyeLeft','EyeRight']:
  kb=O[ob].data.shape_keys.key_blocks
  for side in ['Left','Right']:
   for n,v in [('eyeBlink',1-wake),('eyeWide',.3*wake),('browInnerUp',.26*wake),('eyeLookOut',.12*turn if side=='Right' else 0),('eyeLookIn',.12*turn if side=='Left' else 0)]:
    if n+side in kb:kb[n+side].value=v
 head.rotation_quaternion=q@Q((0,1,0),.44*turn)
 c.location=(1.49+.13*u,-3.55+.1*u,1.56-.098*u);v=V((1.67,-3.215,.804))-c.location
 c.rotation_quaternion=v.to_track_quat('-Z','Y');c.data.lens=51;c.data.dof.focus_distance=v.length;c.data.dof.aperture_fstop=5
 s.render.filepath=str(root/('proof' if '--test' in sys.argv else 'shots')/f'reaction-{i:04}.png');b.ops.render.render(write_still=True)
