"""Consistency check for the issued digital files. No hardware inputs or control outputs."""
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
import csv,hashlib,json,re
root=Path(__file__).resolve().parents[2]
rec=root/'phase-12'/'records'
def data(p):
    with (root/p).open(newline='') as f:
        rows=list(csv.DictReader(f))
        assert rows and all(None not in row and None not in row.values() for row in rows),p
        return rows
def num(p,n):
    rows=data(p)
    assert len(rows)==n,(p,len(rows))
    return rows
r9=num('phase-9/supplier-curve.csv',65)
assert abs(float(r9[0]['Required force N at 0.03 drag'])-.5634)<.00001
r10=num('phase-10/analysis/assembled.csv',29)
assert all(float(r['Max overlap mm3'])<=1e-5 for r in r10)
fault=num('phase-10/analysis/challenges.csv',28)
assert sum(r['Scenario']=='no stud follower jam' and r['Geometric result']=='clear' for r in fault)==2
ev=num('phase-10/analysis/exchange-tests.csv',957)
assert all(r['Result']=='rejected' and r['Motion or completion']=='none' for r in ev)
r11=num('phase-11/analysis/motion.csv',14)
assert all(float(r['Maximum overlap mm3'])<=1e-4 for r in r11)
pa=num('phase-11/analysis/park.csv',60)
key=[r for r in pa if r['Revision']=='K' and r['Finger mount']=='outer' and float(r['Motor turns from stop'])==.3]
assert len(key)==1 and abs(float(key[0]['Radial margin to 127 mm'])-.5776)<.0001
num('phase-11/analysis/thread-proxies.csv',56)
num(rec/'dry_poses.csv',11)
assert len(list((root/'phase-12'/'fixture').glob('*.stl')))==9
st=num(rec/'stock.csv',19)
assert sum(int(x['Pieces']) for x in st)==43
for s in st:
    assert (root/s['Review CAD']).is_file() and min(float(t) for t in s['Total excess mm in order of stock'].split(' x '))>0
for n in (10,11,12):
    dep=root/('phase-'+str(n))
    check=(dep/('records' if n==12 else 'analysis')/'second-reader.txt').read_text()
    entries=list((dep/'cad').rglob('*.step'))
    for f in entries:
        assert f.name in check and ' False ' not in check
    print('CAD review, phase',n,len(entries),'STEP files with second-reader results')
a=num(rec/'exchanges.csv',504)
assert len(set(x['Trial'] for x in a))==504 and all(not x['Disposition'] for x in a)
assert Counter((r['Drive'],r['Pack']) for r in a)=={(d,p):84 for d in ['A','B'] for p in ['P1','P2','P3']}
assert all(r['Status']=='PENDING' for r in num(rec/'gates.csv',12))
b=num(rec/'cost-register.csv',88)
assert len(set(r['ID'] for r in b))==88
html=(root/'review'/'DX6-V2-Budget.html').read_text()
saved=json.loads(re.search('id="data">(.*?)</script>',html,re.S).group(1))
assert all(all(str(y[k] if y[k]!=None else '')==x[k] for k in x) for x,y in zip(b,saved,strict=True))
for k,w in [('Low','2004.00'),('High','2037.75')]:
    t=sum(D(r[k])*int(r['Qty']) for r in b if r['Scope']!='Shared lab' and r['Basis']!='Comparison' and r[k])
    assert t==D(w)
assert len([r for r in b if r['Basis'] in ('Comparison','Open')])==53
assert len([r for r in b if r['Basis']=='Legacy est'])==11
assert len(num(rec/'reserve-limits.csv',12))==12
num(rec/'shift-examples.csv',24)
raw=(root/'phase-12'/'reference'/'Radio_gripper_revA2_assembly.step').read_bytes()
assert hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()=='d907bc73e5d8a1801d2827331f35e7878ba8e7ee'
print('Matched reference, checks, stock, blank evidence templates, budget rows and partial totals. No physical trials completed.')
