"""Collect the dry strip, window around one pin and rejected layout into a viewer payload."""
from fixture import *
import json
data=inert()
window=box(-62,-41,46.85,50.5,25,57)
subset={}
for k in ['A','C','F1','J1']:
    s,g,c=data[k]
    for i,z in enumerate(s.intersect(window).Solids()):
        subset['Window_'+k+'_'+str(i)]=(z,'cut_'+g,c)
mesh(subset)
def read(p):return json.loads((out.parent/(p+'.json')).read_text())
dry=read('fixture')
partnames=dict(A='Base',B='Stud carrier',C='Slide',D='Headed stud',E='Guide',F='Simulated stop',H='Travel gauge',J='Drop gauge')
for v in dry:
    n=v['name'];v['name']=n+' · '+('Filament keeper' if 'tie' in n else partnames[n[0]])
cut=read('mesh')
for v in cut:
    v['name']=partnames[v['name'].split('_')[1][0]]+' section'
link=read('bridge')
for v in link:v['group']='linked_'+v['group']
print(len(dry),len(cut),len(link))
(out.parent/'review.json').write_text(json.dumps(dry+cut+link,separators=(',',':')))
