import sys
sys.path.append('/usr/lib/freecad-python3/lib')
import FreeCAD as App,Part
from pathlib import Path
print('FreeCAD',App.Version()[:3])
for p in sorted((Path(__file__).resolve().parents[1]/'cad').rglob('*.step')):
 s=Part.read(str(p.absolute()));print(p.name,len(s.Solids),s.isValid(),round(s.Volume,4));assert s.isValid()
