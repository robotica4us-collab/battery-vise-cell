// smallest distance from a cloud of points, moved to each place of the path, to the fixed scene (distance grid) and to a few boxes
#include <math.h>
void grid_min(const float *G, const int *N, const double *lo, double h, const float *P, int np, const double *Q, int nq, const float *R, float *best, int *arg) {
  // Q : nq x 3 shifts, R : nq x 2 = cos, sin of the turn about the X axis through the origin of the cloud
  for (int q = 0; q < nq; q++) { float b = 1e9f; int a = -1; float c = R[2*q], s = R[2*q+1]; double x0 = (Q[3*q]-lo[0])/h, y0 = (Q[3*q+1]-lo[1])/h, z0 = (Q[3*q+2]-lo[2])/h; float k = 1/h;
    for (int i = 0; i < np; i++) { float px = P[3*i], py = P[3*i+1]*c-P[3*i+2]*s, pz = P[3*i+1]*s+P[3*i+2]*c; float x = x0+px*k, y = y0+py*k, z = z0+pz*k; int X = (int)floorf(x), Y = (int)floorf(y), Z = (int)floorf(z); if (X < 0 || Y < 0 || Z < 0 || X+1 >= N[0] || Y+1 >= N[1] || Z+1 >= N[2]) continue;
      const float *g = G+((long)X*N[1]+Y)*N[2]+Z; if (g[0] > b+3*h) continue; float u = x-X, v = y-Y, w = z-Z; long sy = N[2], sx = (long)N[1]*N[2];
      float d = (1-u)*((1-v)*((1-w)*g[0]+w*g[1])+v*((1-w)*g[sy]+w*g[sy+1]))+u*((1-v)*((1-w)*g[sx]+w*g[sx+1])+v*((1-w)*g[sx+sy]+w*g[sx+sy+1])); if (d < b) { b = d; a = i; } }
    best[q] = b; arg[q] = a; } }
void box_min(const float *P, int np, const double *Q, int nq, const float *R, const double *B, const int *first, float *best, int *arg, int *which) {
  // B : boxes lo3 hi3 ; first[q]..first[q+1] are the boxes that matter at place q. negative = inside
  for (int q = 0; q < nq; q++) { float b = 1e9f; int a = -1, wh = -1; float c = R[2*q], s = R[2*q+1];
    for (int j = first[q]; j < first[q+1]; j++) { const double *L = B+6*j; for (int i = 0; i < np; i++) { double p[3] = {P[3*i]+Q[3*q], P[3*i+1]*c-P[3*i+2]*s+Q[3*q+1], P[3*i+1]*s+P[3*i+2]*c+Q[3*q+2]}, o = 0, in = -1e9; for (int k = 0; k < 3; k++) { double e = L[k]-p[k] > p[k]-L[3+k] ? L[k]-p[k] : p[k]-L[3+k]; if (e > 0) o += e*e; if (e > in) in = e; } float d = o > 0 ? sqrt(o) : in; if (d < b) { b = d; a = i; wh = j; } } }
    best[q] = b; arg[q] = a; which[q] = wh; } }
