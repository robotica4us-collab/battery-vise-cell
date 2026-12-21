"""Second STEP reader using the local FreeCAD system Python installation."""
import sys
from pathlib import Path
sys.path.append('/usr/lib/freecad-python3/lib')
import FreeCAD as App,Part
print('FreeCAD',App.Version()[:3])
d=Path(__file__).resolve().parents[1]/'cad'
for name in sorted(d.rglob('*.step')):
 q=Part.read(str(name))
 print(name.relative_to(d),len(q.Solids),q.isValid(),round(q.Volume,4))
 assert q.isValid() and len(q.Solids)>0
