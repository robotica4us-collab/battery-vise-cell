import ctypes, numpy as np, os
_l = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libcdt.so'))
_l.cdt_run.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
def cdt(pts, segs):
    pts = np.asarray(pts, float); segs = np.asarray(segs, np.int32).reshape(-1, 2)
    lo = pts.min(0); hi = pts.max(0); c = (lo+hi)/2; s = max((hi-lo).max(), 1e-9)
    q = np.round((pts-c)/s*2**28).astype(np.int64).copy()
    n = len(q); mx = 4*n+64
    out = np.zeros((mx, 3), np.int32); rm = np.zeros(n, np.int32)
    k = _l.cdt_run(n, q.ctypes.data, len(segs), segs.ctypes.data, mx, out.ctypes.data, rm.ctypes.data)
    if k < 0: raise RuntimeError('cdt')
    return out[:k].copy(), rm
if __name__ == '__main__':
    import math
    # square with circular hole + random interior pts
    P=[(0,0),(10,0),(10,10),(0,10)]; S=[(0,1),(1,2),(2,3),(3,0)]
    n=64; b=len(P)
    for i in range(n): P.append((5+3*math.cos(2*math.pi*i/n),5+3*math.sin(2*math.pi*i/n))); S.append((b+i,b+(i+1)%n))
    T,_=cdt(P,S); P=np.array(P)
    a=0.5*abs(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]) if False else ((P[T[:,1],0]-P[T[:,0],0])*(P[T[:,2],1]-P[T[:,0],1])-(P[T[:,1],1]-P[T[:,0],1])*(P[T[:,2],0]-P[T[:,0],0]))).sum()
    print(len(T), a, 100-0.5*n*9*math.sin(2*math.pi/n))
    rng=np.random.default_rng(1)
    for trial in range(200):
        m=rng.integers(5,60); ang=np.sort(rng.random(m))*2*math.pi; r=1+9*rng.random(m)
        Q=np.c_[r*np.cos(ang),r*np.sin(ang)]; S=[(i,(i+1)%m) for i in range(m)]
        A=0.5*abs((Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1]).sum())
        T,_=cdt(Q,S)
        a=0.5*np.abs((Q[T[:,1],0]-Q[T[:,0],0])*(Q[T[:,2],1]-Q[T[:,0],1])-(Q[T[:,1],1]-Q[T[:,0],1])*(Q[T[:,2],0]-Q[T[:,0],0])).sum()
        if ang.max()-ang.min()>0 and abs(a-A)>1e-5*A: print('bad',trial,a,A)
