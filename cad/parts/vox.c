// solid -> voxels, height maps, and what a straight end mill can reach.  gcc -O3 -march=native -shared -fPIC
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
// V already in voxel units. voxel (x,y,z) has its center at (x+.5, y+.5, z+.5). o[z*ny*nx + y*nx + x]
void voxelize(const double *V, const int *T, int nt, int nx, int ny, int nz, uint8_t *o){
  memset(o, 0, (size_t)nx*ny*nz);
  for (int t = 0; t < nt; t++){
    const double *a = V+3*T[3*t], *b = V+3*T[3*t+1], *c = V+3*T[3*t+2];
    double d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if (fabs(d) < 1e-12) continue;
    double x0 = fmin(a[0], fmin(b[0], c[0])), x1 = fmax(a[0], fmax(b[0], c[0])), y0 = fmin(a[1], fmin(b[1], c[1])), y1 = fmax(a[1], fmax(b[1], c[1]));
    int ix0 = (int)ceil(x0-.5), ix1 = (int)floor(x1-.5), iy0 = (int)ceil(y0-.5), iy1 = (int)floor(y1-.5); if (ix0 < 0) ix0 = 0; if (iy0 < 0) iy0 = 0; if (ix1 >= nx) ix1 = nx-1; if (iy1 >= ny) iy1 = ny-1;
    for (int y = iy0; y <= iy1; y++){ double py = y+.5;
      for (int x = ix0; x <= ix1; x++){ double px = x+.5;
        double w0 = ((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/d, w1 = ((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/d, w2 = 1-w0-w1;
        if (w0 < 0 || w1 < 0 || w2 < 0) continue; double z = w0*a[2]+w1*b[2]+w2*c[2]; int k = (int)ceil(z-.5); if (k < 0) k = 0; if (k < nz) o[((size_t)k*ny+y)*nx+x] ^= 1; } } }
  for (int z = 1; z < nz; z++){ uint8_t *p = o+(size_t)z*ny*nx, *q = p-(size_t)ny*nx; for (size_t i = 0; i < (size_t)nx*ny; i++) p[i] ^= q[i]; }
}
// height of the solid seen from axis ax (0 x, 1 y, 2 z), from the + side (s=1) or the - side (s=0). h counts voxels from the far side, 0 = nothing there. h is [v*nu+u] with (u,v) = the two other axes in order
void height(const uint8_t *o, int nx, int ny, int nz, int ax, int s, int *h){
  int n[3] = {nx, ny, nz}; size_t st[3] = {1, (size_t)nx, (size_t)nx*ny}; int u = ax == 0 ? 1 : 0, v = ax == 2 ? 1 : 2, N = n[ax];
  for (int j = 0; j < n[v]; j++) for (int i = 0; i < n[u]; i++){ const uint8_t *p = o+i*st[u]+j*st[v]; int r = 0; if (s){ for (int k = N-1; k >= 0; k--) if (p[k*st[ax]]){ r = k+1; break; } } else { for (int k = 0; k < N; k++) if (p[k*st[ax]]){ r = N-k; break; } } h[(size_t)j*n[u]+i] = r; }
}
// disc dilation (mx=1) or erosion (mx=0) of an int image, pixels outside count as 0 for dilation and are ignored for erosion. van Herk is not worth it for these sizes : row runs
void disc(const int *a, int w, int h, double r, int mx, int *out){
  int R = (int)floor(r); int *half = malloc(sizeof(int)*(2*R+1)); for (int j = -R; j <= R; j++) half[j+R] = (int)floor(sqrt(r*r-j*j));
  // sliding window max per row for every distinct half width, kept in a small cache
  int *buf = malloc(sizeof(int)*(size_t)w*h*(1)); int *dq = malloc(sizeof(int)*(w+1)); for (size_t i = 0; i < (size_t)w*h; i++) out[i] = mx ? 0 : 1<<30;
  for (int d = 0; d <= R; d++){ int used = 0; for (int j = -R; j <= R; j++) if (half[j+R] == d) used = 1; if (!used) continue;
    for (int y = 0; y < h; y++){ const int *p = a+(size_t)y*w; int *q = buf+(size_t)y*w; int f = 0, b = 0; // window [x-d, x+d]
      for (int x = 0; x < w+d; x++){ if (x < w){ while (b > f && (mx ? p[dq[b-1]] <= p[x] : p[dq[b-1]] >= p[x])) b--; dq[b++] = x; } int c = x-d; if (c >= 0 && c < w){ while (dq[f] < c-d) f++; q[c] = p[dq[f]]; } } }
    for (int j = -R; j <= R; j++) if (half[j+R] == d) for (int y = 0; y < h; y++){ int k = y+j; if (k < 0 || k >= h) continue; const int *q = buf+(size_t)k*w; int *o = out+(size_t)y*w; if (mx) for (int x = 0; x < w; x++){ if (q[x] > o[x]) o[x] = q[x]; } else for (int x = 0; x < w; x++){ if (q[x] < o[x]) o[x] = q[x]; } } }
  free(half); free(buf); free(dq);
}
// keep only what is still under the surface c left by a cut from this side
void under(uint8_t *m, int nx, int ny, int nz, int ax, int s, const int *c){
  int n[3] = {nx, ny, nz}; size_t st[3] = {1, (size_t)nx, (size_t)nx*ny}; int u = ax == 0 ? 1 : 0, v = ax == 2 ? 1 : 2, N = n[ax];
  for (int j = 0; j < n[v]; j++) for (int i = 0; i < n[u]; i++){ uint8_t *p = m+i*st[u]+j*st[v]; int h = c[(size_t)j*n[u]+i]; if (s){ for (int k = N-1; k >= h; k--) p[k*st[ax]] = 0; } else { for (int k = 0; k < N-h; k++) p[k*st[ax]] = 0; } }
}
// 6-connected blobs of m. returns the count, lab gets 1..n
int blobs(const uint8_t *m, int nx, int ny, int nz, int *lab){
  size_t N = (size_t)nx*ny*nz; memset(lab, 0, N*sizeof(int)); size_t cap = 1<<16, n = 0; size_t *q = malloc(cap*sizeof(size_t)); int c = 0;
  for (size_t i = 0; i < N; i++){ if (!m[i] || lab[i]) continue; lab[i] = ++c; n = 0; q[n++] = i; while (n){ size_t p = q[--n]; int x = p%nx, y = (p/nx)%ny, z = p/((size_t)nx*ny); size_t nb[6]; int k = 0; if (x) nb[k++] = p-1; if (x < nx-1) nb[k++] = p+1; if (y) nb[k++] = p-nx; if (y < ny-1) nb[k++] = p+nx; if (z) nb[k++] = p-(size_t)nx*ny; if (z < nz-1) nb[k++] = p+(size_t)nx*ny; for (int i2 = 0; i2 < k; i2++) if (m[nb[i2]] && !lab[nb[i2]]){ lab[nb[i2]] = c; if (n == cap){ cap *= 2; q = realloc(q, cap*sizeof(size_t)); } q[n++] = nb[i2]; } } }
  free(q); return c;
}
// orthographic picture : depth and triangle id. V in pixel units, +z towards the eye
void raster(const double *V, const int *T, int nt, int w, int h, float *z, int *id){
  for (size_t i = 0; i < (size_t)w*h; i++){ z[i] = -1e30f; id[i] = -1; }
  for (int t = 0; t < nt; t++){ const double *a = V+3*T[3*t], *b = V+3*T[3*t+1], *c = V+3*T[3*t+2]; double d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if (fabs(d) < 1e-12) continue;
    int x0 = (int)ceil(fmin(a[0], fmin(b[0], c[0]))-.5), x1 = (int)floor(fmax(a[0], fmax(b[0], c[0]))-.5), y0 = (int)ceil(fmin(a[1], fmin(b[1], c[1]))-.5), y1 = (int)floor(fmax(a[1], fmax(b[1], c[1]))-.5); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= w) x1 = w-1; if (y1 >= h) y1 = h-1;
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++){ double px = x+.5, py = y+.5, w0 = ((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/d, w1 = ((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/d, w2 = 1-w0-w1; if (w0 < -1e-9 || w1 < -1e-9 || w2 < -1e-9) continue; float q = (float)(w0*a[2]+w1*b[2]+w2*c[2]); size_t i = (size_t)y*w+x; if (q > z[i]){ z[i] = q; id[i] = t; } } }
}
