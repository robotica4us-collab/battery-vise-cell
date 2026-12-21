"""Offline truth table for the design review. No hardware or timing implementation.
Variables mean verified evidence from distinct sources, not raw controller inputs.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import csv
def run():
    out=Path(__file__).resolve().parents[1]/'analysis'
    # Classify one evidence snapshot. This deliberately excludes transition monitoring.
    fields=['seated_left','seated_right','head_left','head_right','plate_captured',
            'pin_left_in','pin_right_in','inhibit_proven','machine_stopped','retention_ok',
            'instrument_health','pilot_open','contacts_safe','backup_ready','service_request']
    seen=Counter()
    with (out/'logic_review.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields+['Supports initial release evaluation','Supports seated source evaluation'])
        for bits in product((0,1),repeat=len(fields)):
            q=dict(zip(fields,bits))
            common=all(q[k] for k in fields[:11])
            release=common and all(q[k] for k in fields[11:])
            # Closed pilot is assumed healthy only in this idealized binary table.
            # Separate rated limited startup and fault-handling requirements apply.
            seated=common and not q['service_request'] and not q['pilot_open']
            assert not (release and seated)
            if not (q['head_left'] and q['head_right']):assert not release and not seated
            seen['tested']+=1;seen['service']+=int(release);seen['seated']+=int(seated)
            if sum(bits)>=14 or (not q['head_left'] and sum(bits)==12 and not q['service_request'] and not q['pilot_open']) or seated:
                w.writerow([*bits,int(release),int(seated)])
    assert seen['tested']==32768 and seen['service']==1 and seen['seated']==4
    print(seen)
if __name__=='__main__':run()
