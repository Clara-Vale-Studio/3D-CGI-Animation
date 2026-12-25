from pathlib import Path
# The counter and registration slip use the same tag and key model as the door.
src=(Path(__file__).parent/'mystery.py').read_text()
exec(src.split('for r in shots:')[0])
for o in s.objects:
 if o.name.startswith('lamp'):o.hide_render=True
board=box('counter',(0,-1.1,.743),(2,1.7,.076),b.data.materials['walnut'],.018)
box('blotter',(0,-1.09,.789),(1.1,.86,.012),b.data.materials['marine'],.006)
for y in [-1.497,-.687]:box('edge',(0,y,.796),(1.04,.002,.002),gold)
box('register',(-.088,-1.1,.8),(.58,.56,.007),bone,.002)
def printline(txt,x,y,size):
 label(txt,(x,y,.805),size,black,(0,0,0))
printline('H O T E L   A R D E N',-.088,-.89,.037)
printline('GUEST  REGISTER',-.088,-.945,.023)
printline('M O N D A Y',-.26,-1.028,.016)
printline('LEO  W.',-.26,-1.121,.039)
printline('ROOM   07',-.26,-1.231,.027)
for y in [-.975,-1.061,-1.174,-1.29]:box('line',(-.09,y,.804),(.52,.0017,.001),black)
box('pencil',(-.416,-1.1,.807),(.015,.46,.015),gold,.003,rot=(0,0,-.124))
cyl('bell',(.34,-1.065,.82),(.223,.223,.045),black,.008)
ball('dome',(.34,-1.065,.831),(.2,.2,.156),metal)
cyl('button',(.34,-1.065,.927),(.042,.042,.038),gold,.004)
pivot.location=(.064,-.946,.835);pivot.rotation_euler=(-pi/2,0,-.33)
phone.location.x=12
lamp('desk','AREA',(-.3,-1.1,1.48),16,(1,.74,.46),.53,(0,-1.1,.8))
for i in ([0,45] if test else range(52)):
 u=i/51
 look((-.39+.39*u,-1.59+.21*u,1.56-.18*u),(-.14+.13*u,-1.12,.808),46,9)
 s.render.filepath=str(dest/f'desk-{i:04}.png');b.ops.render.render(write_still=True)
