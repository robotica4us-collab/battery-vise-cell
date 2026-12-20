// Constrained Delaunay triangulation with exact integer predicates.
// Input: n points (int64 x,y, |coord| < 2^29), m segments. Output: triangles inside (odd parity) the constraint loops.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <map>
#include <set>
typedef __int128 I;
typedef int64_t L;
struct P { L x, y; };
struct T { int v[3]; int n[3]; bool c[3]; bool dead; };   // n[i], c[i] : across edge opposite v[i]
static std::vector<P> p; static std::vector<T> t;
static std::vector<int> vt;  // one triangle per vertex
static inline int sgn(I a){ return a>0 ? 1 : a<0 ? -1 : 0; }
static inline int orient(int a,int b,int c){
  return sgn((I)(p[b].x-p[a].x)*(p[c].y-p[a].y)-(I)(p[b].y-p[a].y)*(p[c].x-p[a].x)); }
static inline int incirc(int a,int b,int c,int d){
  I ax=p[a].x-p[d].x, ay=p[a].y-p[d].y, bx=p[b].x-p[d].x, by=p[b].y-p[d].y, cx=p[c].x-p[d].x, cy=p[c].y-p[d].y;
  I A=ax*ax+ay*ay,B=bx*bx+by*by,C=cx*cx+cy*cy;
  return sgn(A*(bx*cy-by*cx)-B*(ax*cy-ay*cx)+C*(ax*by-ay*bx)); }
static int idx(const T&q,int v){ return q.v[0]==v?0:q.v[1]==v?1:q.v[2]==v?2:-1; }
static int nidx(const T&q,int n){ return q.n[0]==n?0:q.n[1]==n?1:q.n[2]==n?2:-1; }
static void link(int a,int i,int b,int oldb){ // a's neighbour i becomes b ; b's pointer to oldb -> a
  t[a].n[i]=b; if(b>=0){ int j=nidx(t[b],oldb); if(j>=0) t[b].n[j]=a; } }
// flip edge opposite v[i] in triangle a
static void flip(int a,int i){
  int b=t[a].n[i]; int j=nidx(t[b],a);
  int va=t[a].v[i], vb=t[b].v[j], v1=t[a].v[(i+1)%3], v2=t[a].v[(i+2)%3];
  // a=(va,v1,v2) b=(vb,v2,v1)
  int a1=t[a].n[(i+1)%3], a2=t[a].n[(i+2)%3]; bool ca1=t[a].c[(i+1)%3], ca2=t[a].c[(i+2)%3];
  int jb1=idx(t[b],v1), jb2=idx(t[b],v2);
  int b1=t[b].n[jb1], b2=t[b].n[jb2]; bool cb1=t[b].c[jb1], cb2=t[b].c[jb2];
  // a1 across (va,v2) ; a2 across (va,v1) ; b1 across (vb,v2) ; b2 across (vb,v1)
  T A; A.dead=false; A.v[0]=va;A.v[1]=v1;A.v[2]=vb; A.n[0]=b2;A.n[1]=b;A.n[2]=a2; A.c[0]=cb2;A.c[1]=false;A.c[2]=ca2;
  T B; B.dead=false; B.v[0]=vb;B.v[1]=v2;B.v[2]=va; B.n[0]=a1;B.n[1]=a;B.n[2]=b1; B.c[0]=ca1;B.c[1]=false;B.c[2]=cb1;
  t[a]=A; t[b]=B;
  if(b2>=0){ int k=nidx(t[b2],b); if(k>=0) t[b2].n[k]=a; }
  if(a1>=0){ int k=nidx(t[a1],a); if(k>=0) t[a1].n[k]=b; }
  vt[va]=a; vt[v1]=a; vt[vb]=b; vt[v2]=b;
}
static void legal(std::vector<std::pair<int,int>>&st){ // pairs (tri, vertex) : edge opposite vertex
  while(!st.empty()){
    auto q=st.back(); st.pop_back();
    int a=q.first; int i=idx(t[a],q.second); if(i<0) continue;
    if(t[a].c[i]) continue; int b=t[a].n[i]; if(b<0) continue;
    int j=nidx(t[b],a); int d=t[b].v[j];
    if(incirc(t[a].v[0],t[a].v[1],t[a].v[2],d)>0){
      int v=q.second; flip(a,i);
      st.push_back({a,v}); st.push_back({b,v});
    }
  }
}
static int lastT=0;
static int insertPt(int k){ // returns existing vertex id if duplicate
  int cur=lastT; if(cur>=(int)t.size()) cur=0; int guard=0; 
  while(true){
    bool moved=false;
    int r=guard%3;
    for(int q=0;q<3;q++){ int i=(q+r)%3;
      int a=t[cur].v[(i+1)%3], b=t[cur].v[(i+2)%3];
      if(orient(a,b,k)<0){ cur=t[cur].n[i]; moved=true; break; } }
    if(!moved) break; if(++guard>10000000) return -2; if(cur<0) return -3;
  }
  lastT=cur;
  for(int i=0;i<3;i++){ int v=t[cur].v[i]; if(p[v].x==p[k].x&&p[v].y==p[k].y) return v; }
  int on=-1; for(int i=0;i<3;i++) if(orient(t[cur].v[(i+1)%3],t[cur].v[(i+2)%3],k)==0) on=i;
  std::vector<std::pair<int,int>> st;
  if(on<0){
    int a=t[cur].v[0],b=t[cur].v[1],c=t[cur].v[2]; int n0=t[cur].n[0],n1=t[cur].n[1],n2=t[cur].n[2];
    bool c0=t[cur].c[0],c1=t[cur].c[1],c2=t[cur].c[2];
    int x=t.size(), y=x+1; T z; z.dead=false; t.push_back(z); t.push_back(z);
    auto set=[&](int id,int v0,int v1,int v2,int m0,int m1,int m2,bool k0,bool k1,bool k2){ T&q=t[id]; q.dead=false; q.v[0]=v0;q.v[1]=v1;q.v[2]=v2;q.n[0]=m0;q.n[1]=m1;q.n[2]=m2;q.c[0]=k0;q.c[1]=k1;q.c[2]=k2; };
    set(cur,k,b,c,n0,x,y,c0,false,false);      // opposite k : bc
    set(x,k,c,a,n1,y,cur,c1,false,false);
    set(y,k,a,b,n2,cur,x,c2,false,false);
    if(n1>=0){int q=nidx(t[n1],cur); if(q>=0)t[n1].n[q]=x;} if(n2>=0){int q=nidx(t[n2],cur); if(q>=0)t[n2].n[q]=y;}
    vt[k]=cur; vt[a]=x; vt[b]=y; vt[c]=cur;
    st.push_back({cur,k}); st.push_back({x,k}); st.push_back({y,k});
  } else {
    int i=on, o=t[cur].n[i]; int a=t[cur].v[i], b=t[cur].v[(i+1)%3], c=t[cur].v[(i+2)%3]; bool cc=t[cur].c[i];
    int nab=t[cur].n[(i+2)%3], nac=t[cur].n[(i+1)%3]; bool cab=t[cur].c[(i+2)%3], cac=t[cur].c[(i+1)%3];
    int x=t.size(); T z; z.dead=false; t.push_back(z); int y=-1; if(o>=0){ y=t.size(); t.push_back(z);} 
    auto set=[&](int id,int v0,int v1,int v2,int m0,int m1,int m2,bool k0,bool k1,bool k2){ T&q=t[id]; q.dead=false; q.v[0]=v0;q.v[1]=v1;q.v[2]=v2;q.n[0]=m0;q.n[1]=m1;q.n[2]=m2;q.c[0]=k0;q.c[1]=k1;q.c[2]=k2; };
    int d=-1,nbd=-1,ndc=-1; bool cbd=false,cdc=false;
    if(o>=0){ int j=nidx(t[o],cur); d=t[o].v[j]; int jb=idx(t[o],b), jc=idx(t[o],c); ndc=t[o].n[jb]; nbd=t[o].n[jc]; cdc=t[o].c[jb]; cbd=t[o].c[jc]; }
    // cur=(k,a,b)  x=(k,c,a)  o=(k,b,d)  y=(k,d,c)
    set(cur,k,a,b, nab, (o>=0?o:-1), x, cab, cc, false);
    set(x,k,c,a, nac, cur, (o>=0?y:-1), cac, false, cc);
    if(nac>=0){int q=nidx(t[nac],cur); if(q>=0)t[nac].n[q]=x;}
    if(o>=0){
      set(o,k,b,d, nbd, y, cur, cbd, false, cc);
      set(y,k,d,c, ndc, x, o, cdc, cc, false);
      if(ndc>=0){int q=nidx(t[ndc],o); if(q>=0)t[ndc].n[q]=y;}
      vt[d]=o;
    }
    vt[k]=cur; vt[a]=cur; vt[b]=cur; vt[c]=x;
    st.push_back({cur,k}); st.push_back({x,k}); if(o>=0){ st.push_back({o,k}); st.push_back({y,k}); }
  }
  legal(st);
  return k;
}
// find triangle & index with edge a-b ; returns tri with edge opposite index
static bool findEdge(int a,int b,int&tri,int&i){
  int s=vt[a], c=s; // rotate around a
  for(int dir=0;dir<2;dir++){ c=s; int g=0;
    do { int k=idx(t[c],a); if(k<0) return false; for(int q=0;q<3;q++) if(t[c].v[q]==b){ tri=c; i=3-k-q; return true; }
      c = dir==0 ? t[c].n[(k+1)%3] : t[c].n[(k+2)%3]; if(++g>100000) return false; } while(c>=0 && c!=s);
    if(c==s) return false; }
  return false; }
static std::map<std::pair<int,int>,int> par; // parity count per constraint
static void mark(int a,int b,bool val=true){ int tr,i; if(findEdge(a,b,tr,i)){ t[tr].c[i]=val; int o=t[tr].n[i]; if(o>=0){ int j=nidx(t[o],tr); t[o].c[j]=val; } } }
static void addSeg(int a,int b,int depth=0){
  if(a==b||depth>2000) return; int tr,i;
  if(findEdge(a,b,tr,i)){ mark(a,b); par[{std::min(a,b),std::max(a,b)}]++; return; }
  // walk from a toward b
  int s=vt[a], c=s, start=-1, si=-1;
  auto test=[&](int c)->int{ int k=idx(t[c],a); int u=t[c].v[(k+1)%3], w=t[c].v[(k+2)%3];
    int ou=orient(a,b,u), ow=orient(a,b,w);
    I du=(I)(p[u].x-p[a].x)*(p[b].x-p[a].x)+(I)(p[u].y-p[a].y)*(p[b].y-p[a].y);
    I dw=(I)(p[w].x-p[a].x)*(p[b].x-p[a].x)+(I)(p[w].y-p[a].y)*(p[b].y-p[a].y);
    if(ou==0&&du>0){ return -10-u; } if(ow==0&&dw>0){ return -10-w; }
    if(ou<0&&ow>0) return k; return -1; };
  for(int dir=0;dir<2&&start<0;dir++){ c=s; int g=0;
    do { int r=test(c); if(r<=-10){ int v=-10-r; addSeg(a,v,depth+1); addSeg(v,b,depth+1); return; }
      if(r>=0){ start=c; si=r; break; }
      int k=idx(t[c],a); c= dir==0 ? t[c].n[(k+1)%3] : t[c].n[(k+2)%3]; if(++g>100000) break; } while(c>=0&&c!=s);
  }
  if(start<0){ fprintf(stderr,"cdt: no start %d %d\n",a,b); return; }
  // collect crossing edges as vertex pairs
  std::vector<std::pair<int,int>> cr; int cu=start, ci=si; int hit=-1;
  while(true){
    int u=t[cu].v[(ci+1)%3], w=t[cu].v[(ci+2)%3]; cr.push_back({u,w});
    if(t[cu].c[ci]) fprintf(stderr,"cdt: crossing constraints (%d,%d)x(%d,%d)\n",a,b,u,w);
    int o=t[cu].n[ci]; if(o<0){ fprintf(stderr,"cdt: fell out\n"); return; } int j=nidx(t[o],cu); int d=t[o].v[j];
    if(d==b) break; int od=orient(a,b,d);
    if(od==0){ hit=d; break; }
    // next crossing edge : (d , the vertex on other side)
    // u is on right (neg) w on left (pos)
    int keep = od>0 ? u : w; // edge between d and keep is crossed
    int other= od>0 ? w : u; ci=idx(t[o],other); cu=o;
  }
  if(hit>=0){ addSeg(a,hit,depth+1); addSeg(hit,b,depth+1); return; }
  std::vector<std::pair<int,int>> nw; size_t g=0; size_t head=0; std::vector<std::pair<int,int>> q=cr;
  while(head<q.size()){
    if(++g>2000000){ fprintf(stderr,"cdt: flip loop\n"); break; }
    auto e=q[head++]; if(!findEdge(e.first,e.second,tr,i)) continue;
    int o=t[tr].n[i]; int j=nidx(t[o],tr); int va=t[tr].v[i], vb=t[o].v[j], v1=e.first, v2=e.second;
    // convex quad ?
    if(orient(va,v1,vb)*orient(va,vb,v2)>0 && orient(va,vb,v1)!=0 && orient(va,vb,v2)!=0 && orient(va,vb,v1)*orient(va,vb,v2)<0){
      flip(tr,i);
      bool cross = (va!=a&&va!=b&&vb!=a&&vb!=b) && orient(a,b,va)*orient(a,b,vb)<0;
      if(cross) q.push_back({va,vb}); else nw.push_back({va,vb});
    } else q.push_back(e);
  }
  mark(a,b); par[{std::min(a,b),std::max(a,b)}]++;
  for(int it=0;it<50;it++){ bool ch=false; for(auto&e:nw){ if((e.first==a&&e.second==b)||(e.first==b&&e.second==a)) continue;
      if(!findEdge(e.first,e.second,tr,i)||t[tr].c[i]) continue; int o=t[tr].n[i]; if(o<0) continue; int j=nidx(t[o],tr);
      if(incirc(t[tr].v[0],t[tr].v[1],t[tr].v[2],t[o].v[j])>0){ int va=t[tr].v[i],vb=t[o].v[j]; flip(tr,i); e={va,vb}; ch=true; } }
    if(!ch) break; }
}
extern "C" int cdt_run(int n,const L*xy,int m,const int*seg,int maxout,int*out,int*remap){
  p.assign(n+3,P()); t.clear(); vt.assign(n+3,-1); par.clear(); lastT=0;
  for(int i=0;i<n;i++){ p[i].x=xy[2*i]; p[i].y=xy[2*i+1]; }
  L S=(L)1<<31; p[n]={-S,-S}; p[n+1]={S,-S}; p[n+2]={0,S};
  T q; q.dead=false; q.v[0]=n;q.v[1]=n+1;q.v[2]=n+2; q.n[0]=q.n[1]=q.n[2]=-1; q.c[0]=q.c[1]=q.c[2]=false; t.push_back(q);
  vt[n]=vt[n+1]=vt[n+2]=0;
  for(int i=0;i<n;i++){ int r=insertPt(i); if(r<0){ fprintf(stderr,"cdt: insert fail %d\n",r); return -1; } remap[i]=r; }
  for(int i=0;i<m;i++) addSeg(remap[seg[2*i]],remap[seg[2*i+1]]);
  // parity flood
  std::vector<int> d(t.size(),-1); std::vector<int> st; int s0=vt[n]; d[s0]=0; st.push_back(s0);
  while(!st.empty()){ int c=st.back(); st.pop_back(); for(int i=0;i<3;i++){ int o=t[c].n[i]; if(o<0||d[o]>=0) continue;
      int a=t[c].v[(i+1)%3], b=t[c].v[(i+2)%3]; int k=0; if(t[c].c[i]){ auto it=par.find({std::min(a,b),std::max(a,b)}); k= it==par.end()?1:it->second; }
      d[o]=(d[c]+k)&1; st.push_back(o); } }
  int cnt=0; for(size_t i=0;i<t.size();i++) if(d[i]==1){ if(t[i].v[0]>=n||t[i].v[1]>=n||t[i].v[2]>=n) continue; if(cnt<maxout){ out[3*cnt]=t[i].v[0]; out[3*cnt+1]=t[i].v[1]; out[3*cnt+2]=t[i].v[2]; } cnt++; }
  return cnt;
}
