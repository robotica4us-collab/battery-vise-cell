"""Regenerate the Rev C reports. Nominal geometry only. See README for exclusions."""
from cartridge import *
from itertools import combinations
def validate(d,jobs):
    out=D/'checks'
    s={k:t[0] for k,t in d.items()}
    ext={k:bounds(t) for k,t in s.items()}
    pack=[k for k in d if d[k][1] in moving]
    fixed=[k for k in d if k not in pack]
    vise=[k for k in d if d[k][1]=='vise']
    items=[k for k in d if k not in vise]
    rows=[];pairs=[]
    def rec(k,v,u,check,ex):
        status=('PASS' if check else 'FAIL') if check!=None else 'REVIEW'
        rows.append([k,round(v,6),u,status,ex]);print(k,v,u,status,flush=True)
    def disjoint(a,b):
        return any(a[i+1]<=b[i]+1e-6 or b[i+1]<=a[i]+1e-6 for i in [0,2,4])
    def volume(a,b):
        return abs(a.intersect(b).Volume())
    def scan(label,ps,delta=0):
        n=0;cnt=0;peak=0
        for i,j in ps:
            n+=1
            bb=ext[i].copy();bb[4]+=delta;bb[5]+=delta
            if disjoint(bb,ext[j]):continue
            cnt+=1
            v=volume(s[i].translate((0,0,delta)) if delta else s[i],s[j])
            if v>1e-5:print('HIT',i,j,v,flush=True)
            pairs.append([label,i,j,round(v,8)])
            peak=max(peak,v)
        rec(label,peak,'mm3',peak<1e-5,'%s candidate pairs. %s tested with solid Booleans after bounding boxes.'%(n,cnt))
    scan('Drive pairs',combinations(items,2))
    scan('Drive vs vise',((a,b) for a in items for b in vise))
    for dZ in [.5,4,8,10,14,16,25,80]:
        scan('Lift '+str(dZ)+' mm',((a,b) for a in pack for b in fixed),dZ)
    # Full continuous path for the only fixed objects rising above deck.
    # Conservatively enclose each guide in a cylinder of major diameter.
    hits=[volume(s['P01_cartridge'],hole(x,y,3.995,43.,120.)) for x,y in guides]
    rec('Full guide cylinders vs P01',max(hits),'mm3',max(hits)<1.e-5,'Only the two free guide pins project above deck. Assumes vertical extraction.')
    # At 180 degrees, flag a collision before connector entry. Wrong-side approaches
    # other than this centered reversal still require a fault study.
    wrong=s['P01_cartridge'].rotate((0,58,0),(0,58,1),180).translate((0,0,12))
    rejected=[volume(wrong,s['REF_guide_'+str(i)]) for i in (1,2)]
    rec('Reversed centered dry fit',sum(rejected),'mm3',sum(rejected)>1,'Positive intersection at 12 mm above deck means centered reverse insertion is obstructed.')
    pc=s['P01_cartridge'];b=s['SPACE_protected_pack_148x67x30'];h=s['H01C_receiver_body']
    rec('Pack minimum to case',pc.distance(b),'mm',None,'Bare nominal module excludes lead exit, insulation, pads, PCM variation and allowed swell.')
    rec('Vertical stack spare',83.-48.-30.,'mm',None,'Includes 1.5 below and 3.5 mm above the pack. Not free play for a real module.')
    rec('Lead turn space above red envelope',83.-68.85,'mm',None,'Check 14 AWG strain relief and actual minimum bend radius, including potting and insulation.')
    rec('Housing projection',max(ext[a][3] for a in items),'mm',max(ext[a][3] for a in items)<=114.30,'Unmeasured machine. 4.50 in packaging screen only.')
    rec('Cartridge outer width',max(ext[k][1] for k in pack)-min(ext[k][0] for k in pack),'mm',None,'Across lock flanges, 0.3 per side inside 204 body width.')
    rec('Cartridge shoulder to front',112.5,'mm',None,'Replaces previous 160 x 80 x 42 dummy.')
    rec('High point above vise base',max(ext[k][5] for k in items)+P.screw_above_base,'mm',None,'Measure both installations. No latch indicator or hand clearance included.')
    rec('High point at 80 mm lift',86+80+P.screw_above_base,'mm',None,'Trial stroke, outside machine geometry.')
    rec('Guide projection',59.-44.,'mm',None,'15 mm to tip, 13.5 to full diameter.')
    rec('Guide to cam spindle margin',59.-44.-(44.-34.5),'mm',None,'Nominal tip lead over clamp spindle. Connector leading edge depends on actual mounting.')
    rec('Round radial clearance',4.32-3.995,'mm',None,'Check residual float versus fine cam alignment. Slot relieves X at the opposite end.')
    gap=min(s[k].distance(s['CHECK_Moving_jaw_limit']) for k in items)
    rec('Drive to carrier',gap,'mm',gap>0,'Nominal 9 in standard opening, before jaw plate changes.')
    rec('Ring nominal loaded area',s['REF_contact_face_seal'].Volume()/1.5,'mm2',None,'No material chosen. Evaluate required compression force and leak paths.')
    rec('P01 plus P02',sum(s[k].Volume()*2.70/1e6 for k in ('P01_cartridge','P02_top_plate')),'kg',None,'6061 assumption. Excludes pack and all other hardware.')
    for path,keys in jobs.items():
        t=cq.importers.importStep(str(path)).val()
        valids=t.isValid() and len(t.Solids())==len(keys) and abs(t.Volume()-sum(s[k].Volume() for k in keys))<.05
        rec(path.name,len(t.Solids()),'solids',valids,'STEP count, volume and BRep validity.')
    def tab(file,headers,values):
        with (out/file).open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(headers);wr.writerows(values)
    tab('results.csv',['Test','Value','Unit','Result','Limits'],rows)
    tab('booleans.csv',['Trial','First','Second','Common volume mm3'],pairs)
    tab('model.csv',['Name','Group','Removable','Xmin','Xmax','Ymin','Ymax','Zmin','Zmax','Volume mm3'],[[k,d[k][1],k in pack,*ext[k],round(s[k].Volume(),5)] for k in d])
    tab('datums.csv',['Reference','X','Y','Description in mm'],[[lab+str(i+1),x,y,note] for lab,centers,note in [('Turn',locks,'Receiver and knob common axis. Confirm clock and fit to print'),('Guide',guides,'Round on negative X. X relief slot on positive X'),('M3',screws,'Lid screw axis, length and thread detail provisional'),('SBS',[port],'Mated space split at Z44. Carrier design pending')] for i,(x,y) in enumerate(centers)])
    assert not any(row[3]=='FAIL' for row in rows)
if __name__=='__main__':
    d=stages();validate(d,exportC(d))
