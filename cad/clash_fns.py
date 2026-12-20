import numpy as np
def inside(A, B, n=4000):
    """points on the skin of A that lie inside B"""
    r = np.random.default_rng(1); a, b, c = (A.V[A.T[:,i]] for i in range(3)); ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); i = r.choice(len(A.T), n, p=ar/ar.sum()); u = r.random((n,2)); f = u.sum(1) > 1; u[f] = 1-u[f]; P = a[i]+u[:,:1]*(b[i]-a[i])+u[:,1:]*(c[i]-a[i]); lo, hi = B.box(); P = P[((P > lo-.01) & (P < hi+.01)).all(1)]; d = np.array([.5377, .3191, .7804]); d /= np.linalg.norm(d)
    if not len(P): return 0
    A0, e1, e2 = B.V[B.T[:,0]], B.V[B.T[:,1]]-B.V[B.T[:,0]], B.V[B.T[:,2]]-B.V[B.T[:,0]]; p = np.cross(d, e2); det = (e1*p).sum(1); ok = abs(det) > 1e-12; A0, e1, e2, p, det = A0[ok], e1[ok], e2[ok], p[ok], det[ok]; cnt = np.zeros(len(P), int)
    for k in range(0, len(P), 400):
        t = P[k:k+400, None]-A0[None]; uu = (t*p).sum(-1)/det; q = np.cross(t, e1[None]); vv = (q@d)/det; h = (q*e2).sum(-1)/det; cnt[k:k+400] = ((uu >= 0) & (vv >= 0) & (uu+vv <= 1) & (h > 0)).sum(1)
    return int((cnt % 2 == 1).sum())
