"""Get the sample rig and compatible mocap directly from their publishers."""
import hashlib, pathlib, subprocess
root=pathlib.Path(__file__).resolve().parents[1]/'assets'
files={
 'vis.glb':('visage/adf92f2c8abf0934e35bf8976904b0967b40ffff/public/male.glb','b06bd9df4d7d71d92774f895be31305cb8ff26f966f4c353beb82d3ccd94bea2'),
 'walk.glb':('animation-library/c841f8ba6f290b62fa0a3c19dddd0e5e8444f1e5/masculine/glb/locomotion/M_Walk_001.glb','26494e403396fcdff668e79b2b9477a11b29e97c71e2a384ea4bc72c1b9b8b0a')}
for name,(src,expected) in files.items():
 dest=root/name
 if dest.exists():data=dest.read_bytes()
 else:data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','120','https://raw.githubusercontent.com/readyplayerme/'+src])
 if hashlib.sha256(data).hexdigest()!=expected:raise SystemExit('Unexpected content for '+name+'. Kept existing files untouched.')
 if not dest.exists():dest.write_bytes(data)
 print('Verified',name)
