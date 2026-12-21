"""Clearance comparison. Battery absent electrically. No wiring or mounting solids."""
from sample import *
def review():
 d=buildE()
 for k in ('E01_60F','E02_60F'):del d[k]
 test={}
 for i,z in enumerate((-11,11),1):
    test['F0'+str(i)+'_100F']=(bore(-66,z,9.25,18,78.5),'bank','217EB1')
 for k in ('E03_board','E04_converter','E05_passives'):
    b,g,c=d.pop(k)
    test[k+'_shift']=(b.translate((0,18.5,0)),g,c)
 test['F07_12V_boost_space']=(box(-79,-63.76,95,100.59,-7.62,7.62),'boost','F19B36')
 paired=list(combinations(test.items(),2))
 rows=[]; bad=[]
 for (k,(a,g,c)),(n,(b,group,_)) in paired+[(k,v) for k in test.items() for v in d.items()]:
    aa=a.BoundingBox();bb=b.BoundingBox()
    dist=math.sqrt(sum(max(getattr(aa,u+'min')-getattr(bb,u+'max'),getattr(bb,u+'min')-getattr(aa,u+'max'),0.)**2 for u in 'xyz'))
    v=a.intersect(b).Volume() if dist<1e-6 else 0.
    if v>1.e-6:bad.append((k,n,v))
    near=round(a.distance(b),5) if dist<5 else None
    rows.append([k,n,round(dist,5),near,round(v,8)])
 print('Pairs',len(rows),'conflicts',bad,flush=True)
 print(sorted([x for x in rows if x[3]!=None],key=lambda a:a[3])[:14],flush=True)
 with (out/'analysis'/'bank_clearances.csv').open('w') as f:
    csv.writer(f).writerows([['New','Other','Bounding box lower bound mm','CAD distance if lower bound under 5 mm','Overlap mm3'],*rows])
 assert not bad
 step('F05-reserve-space-only',test)
 state=(out.parent/'mesh.json').read_bytes() if (out.parent/'mesh.json').exists() else None
 mesh(test)
 p=out.parent/'mesh.json'
 p.replace(out.parent/'bank.json')
 if state:p.write_bytes(state)
 with (out/'analysis'/'bank_import.csv').open('w') as f:csv.writer(f).writerows([['File','Solids','Original mm3','Reimport mm3'],*results])
if __name__=='__main__':review()
