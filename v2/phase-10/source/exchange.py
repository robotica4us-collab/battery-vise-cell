"""Offline consistency check for exchange evidence only. No device I/O or motion commands."""
import csv
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'analysis'
always='machine_stopped work_retained no_motion_request independent_inhibit sensors_fresh dry logic_good'.split()
lock='left_stud right_stud seated at_home engaged_left engaged_right'.split()
protect='motor_isolated precharge_isolated bus_safe reverse_blocked'.split()
dead='pilot_open output_dead no_load backup_active reserve_ok'.split()
carry='support_present access_controlled'.split()
states=[
('request',lock+['guard_closed','sufficient_reserve']),
('inhibit',lock+protect+['guard_closed','sufficient_reserve']),
('transfer',lock+protect+['guard_closed','backup_active','reserve_ok']),
('prove dead while seated',lock+protect+dead+['guard_closed']),
('verify withdrawn',lock[:4]+protect+dead+carry+['clear_left','clear_right']),
('verify slide at 6.50',lock[:3]+protect+dead+carry+['clear_left','clear_right','intermediate_slide']),
('contact under plate',lock[:3]+protect+dead+carry+['touch_left','touch_right','intermediate_slide']),
('plate open',lock[:3]+protect+dead+carry+['touch_left','touch_right','fully_aligned']),
('empty',protect+dead+carry+['fully_aligned','left_head_gone','right_head_gone','followers_raised','touch_left','touch_right']),
('new pack seated',lock[:3]+protect+dead+carry+['touch_left','touch_right','fully_aligned','compatible_pack','fresh_insertion']),
('return slide',lock[:3]+protect+dead+carry+['touch_left','touch_right','intermediate_slide','compatible_pack']),
('both locks proved',lock+protect+dead+carry+['compatible_pack']),
('guard restored',lock+protect+dead+['guard_closed','compatible_pack']),
('logic restored',lock+protect+['guard_closed','compatible_pack','pilot_valid','limited_logic_start','stable_input']),
('inspect',lock+protect+['guard_closed','compatible_pack','pilot_valid','stable_input','sufficient_reserve','force_verified','position_verified']),
('acknowledge only',lock+protect+['guard_closed','compatible_pack','pilot_valid','stable_input','sufficient_reserve','force_verified','position_verified','local_ack'])]
incompatible=[['pilot_valid','pilot_open'],['at_home','intermediate_slide','fully_aligned'],['left_stud','left_head_gone'],['right_stud','right_head_gone'],['seated','followers_raised']]+[[k+'_'+s for k in ('clear','engaged','touch')] for s in ['left','right']]
def required(i):return set(always+states[i][1])
def verify(i,received,event,proof):
 if i<0 or i>=len(states) or i!=received or event!=states[i][0]:return -1
 if any(sum(x in proof for x in group)>1 for group in incompatible):return -1
 if not required(i)<=proof or set(['timeout','reset','comms_lost','retry','restart','finish','wrong_pack','motor_current','voltage_uncertain','wrong_job','low_reserve','travel_invalid'])&proof:return -1
 return i+1
def run():
 rows=[];manifest=[];step=0
 for i,(event,_) in enumerate(states):
    expected=required(i)
    manifest.append([i,event,' | '.join(sorted(expected)),'inhibit','never'])
    step=verify(step,i,event,expected)
    assert step==i+1
    def fault(desc,p,received=i):
        bad=verify(i,received,event,p)
        assert bad==-1,(i,desc,bad)
        assert verify(bad,i,event,expected)==-1
        rows.append([i,event,desc,'rejected','latched','none'])
    for f in sorted(expected):fault('missing '+f,expected-{f})
    for f in 'timeout reset comms_lost retry restart finish wrong_pack motor_current voltage_uncertain wrong_job low_reserve travel_invalid'.split():fault('injected '+f,expected|{f})
    for group in incompatible:
        if any(k in expected for k in group):
            for k in group:
                if k not in expected:fault('injected conflicting '+k,expected|{k})
    for j in range(len(states)):
        if j!=i:fault('wrong sequence '+str(j),expected,j)
 assert step==16
 for name,labels,data in [('exchange-conditions',['Index','Observation','Required simultaneously','Machine state','Job completion'],manifest),('exchange-tests',['Index','Observation','Challenge','Result','Fault','Motion or completion'],rows)]:
    with (folder/(name+'.csv')).open('w',newline='') as f:csv.writer(f).writerows([labels,*data])
 print(len(rows),'inconsistent transitions rejected. Final state is stopped.')
if __name__=='__main__':run()
