"""Ideal axial gaps and centered straight slots. Assumed tolerances are sensitivities only."""
from math import sqrt
from itertools import product
from pathlib import Path
import json,csv
out=Path(__file__).resolve().parents[1]/'analysis'
def save(filename,head,rows):
    with (out/filename).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split('|'));w.writerows(rows)
# For a circle to fit in the union of throat and entry, the outer cap of the
# circle at the throat edge must fit inside the larger round entry.
def allowed(r,a=6.10,b=3.70):return sqrt(a*a-b*b)-sqrt(r*r-b*b)
open_at=11-allowed(5);f_limit=allowed(4.75)
axial=[]
for sh1,sh2,boss,seat,bar in product([8.,8.05],[8.,8.05],[7.75,7.85],[3.8,3.9],[3.95,4.05]):
    s=sh1-boss;g=sh2-seat-bar
    axial.append([sh1,sh2,boss,seat,bar,round(s,4),round(g,4),round(s+g,4),round(.70-s-g,4)])
save('axial_corners.csv','Stud length|Guide length|Boss above deck|Counterbore depth|Bar thickness|Stud gap|Guide gap|Total float|Pilot travel remaining from 0.70 nominal',axial)
offsets=[[y,round(.7-y,4),round(1.30-y,4),round(1.10-y,4)] for y in [0,.15,.325,.50,.65,.70,.85]]
save('centering.csv','Combined transverse offset mm|Neck gap one side|Head overlap weaker side|Entry clearance at full release',offsets)
res={'head_first_passage_x_mm':open_at,'open_clearance_to_stop_mm':11-open_at,'follower_max_return_from_open_mm':f_limit,'follower_stop_x_mm':11-f_limit,'blocked_pin_radial_mm':.35,
     'min_float_mm':min(v[-2] for v in axial),'max_float_mm':max(v[-2] for v in axial),
     'min_pilot_reserve_mm':min(v[-1] for v in axial),
     'nominal_float_mm':.35,'nominal_pilot_reserve_mm':.35,
     'base_to_top_in':(95+1.448*25.4)/25.4,'base_to_lift80_in':(175+1.448*25.4)/25.4,'reach_in':114.25/25.4}
assert 9<open_at<10 and 1.5<f_limit<2.0 and res['max_float_mm']==.6
(out/'margins.json').write_text(json.dumps(res,indent=2)+'\n')
print(res)
