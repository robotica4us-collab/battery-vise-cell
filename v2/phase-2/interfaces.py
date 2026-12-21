"""Tabulate the modeled hole axes, in the common assembled frame. Review use only."""
from dx6_phase2 import *
def save_axes():
    rows=[]
    def log(part,feature,direction,x,y,z,detail):
        rows.append([part,feature,direction,*[round(f,5) for f in (x,y,z)],detail])
    for i,(x,z) in enumerate(mount,1):
        log('H01','Mount %d'%i,'+Y',x,36.50,z,'8 dia spot to Y44.25. 4.30 dia to Y68.25. M4 x 30 reference with 1 mm seal washer.')
    for i,(x,z) in enumerate(alignment,1):
        log('H01','Motor locator %d'%i,'-Y',x,plate,z,'4 dia x 6.35 cylindrical depth. Pin fit pending.')
    for i,(x,z) in enumerate(capbolts,1):
        log('H01','Cover tap %d'%i,'-Y',x,plate,z,'M5 reference. 4.20 dia x 13.25 cylindrical core. Check tap lead and drill point.')
        log('H02','Cover clearance %d'%i,'-Y',x,front,z,'9.60 dia x 5.60 spot. 5.50 dia through. M5 x 50 reference.')
    for side in sides:
        log('H01','Height adjuster','+Z',side*P.adjust_x,P.adjust_y,-9,'M6 x 20 reference. Tap lower 15 from below. 5 dia access through. Socket facing up.')
        log('H01','Clamp pad stud','-X' if side>0 else '+X',side*w,P.pad_y,P.pad_z,'M8 reference. 6.8 dia through. Final pad and swivel neck pending.')
    for i,(x,z) in enumerate(drive,1):
        log('H03','Output screw %d'%i,'+Y',x,5.5,z,'7.30 dia to Y42.30, 4.5 dia through. M4 x 10 reference. Shares socket corner relief.')
    for i,(x,z) in enumerate(dowels,1):
        log('H03','Output locator %d'%i,'-Y',x,face,z,'4 dia x 4 flat-bottom model. Match pin length, bottom type and fit to vendor.')
    with (root/'checks/axes.csv').open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['Study part','Interface','Direction into part','Face X mm','Face Y mm','Face Z mm','Nominal geometry only • mm • no production tolerances'])
        wr.writerows(rows)
if __name__=='__main__':save_axes()
