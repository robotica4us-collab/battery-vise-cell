"""Inert fit strip, intentionally separate from machine geometry. No powered use."""
from latch import *
import struct
from collections import Counter
def mesh_check(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+n*50
    rows=[data[i:i+50] for i in range(84,len(data),50)]
    valid=[r for r in rows if len(set(struct.iter_unpack('<3f',r[12:48])))==3]
    if n!=len(valid):
        # Some Open CASCADE triangles collapse when converted to 32-bit STL.
        # Discard only coincident vertex pairs and verify all remaining edges.
        n=len(valid)
        data=data[:80]+struct.pack('<I',n)+b''.join(valid)
        path.write_bytes(data)
    edges=Counter()
    xyz=[[],[],[]]
    for i in range(n):
        row=struct.unpack_from('<12fH',data,84+i*50)
        a,b,c=row[3:6],row[6:9],row[9:12]
        for point in (a,b,c):
            for k,m in enumerate(point):xyz[k].append(m)
        assert a!=b and b!=c and a!=c
        for pair in ((a,b),(b,c),(c,a)):edges[pair]+=1
    assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
    return n, [round(t,5) for vals in xyz for t in (min(vals),max(vals))]
