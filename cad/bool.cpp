// Mesh boolean with exact integer predicates. Vertices sit on a 2^-20 mm grid ; the cutter is nudged by a few grid steps so nothing is ever exactly touching.
#include "cdt.cpp"
#include <unordered_map>
#include <unordered_set>
#include <array>
#include <cmath>
#include <random>
#include <string>
typedef uint64_t U; typedef std::array<int,3> Tri;
static const double G=1048576.0;
struct V3{ L x,y,z; };
struct Mesh{ std::vector<V3> v; std::vector<Tri> t; std::vector<int> f; };
static int o3(const V3&a,const V3&b,const V3&c,const V3&d){
  L ax=b.x-a.x,ay=b.y-a.y,az=b.z-a.z,bx=c.x-a.x,by=c.y-a.y,bz=c.z-a.z,cx=d.x-a.x,cy=d.y-a.y,cz=d.z-a.z;
  I m1=(I)by*cz-(I)bz*cy, m2=(I)bz*cx-(I)bx*cz, m3=(I)bx*cy-(I)by*cx; return sgn((I)ax*m1+(I)ay*m2+(I)az*m3); }
static double o3d(const V3&a,const V3&b,const V3&c,const V3&d){
  double ax=b.x-a.x,ay=b.y-a.y,az=b.z-a.z,bx=c.x-a.x,by=c.y-a.y,bz=c.z-a.z,cx=d.x-a.x,cy=d.y-a.y,cz=d.z-a.z;
  return (double)((long double)ax*((long double)by*cz-(long double)bz*cy)+(long double)ay*((long double)bz*cx-(long double)bx*cz)+(long double)az*((long double)bx*cy-(long double)by*cx)); }
struct Box{ L a[3],b[3]; void clear(){ for(int i=0;i<3;i++){a[i]=(L)1<<40;b[i]=-((L)1<<40);} } void add(const V3&p){ L q[3]={p.x,p.y,p.z}; for(int i=0;i<3;i++){a[i]=std::min(a[i],q[i]);b[i]=std::max(b[i],q[i]);} } void add(const Box&o){ for(int i=0;i<3;i++){a[i]=std::min(a[i],o.a[i]);b[i]=std::max(b[i],o.b[i]);} }
  bool hit(const Box&o)const{ for(int i=0;i<3;i++) if(a[i]>o.b[i]||b[i]<o.a[i]) return false; return true; } };
struct Bvh{ struct N{ Box b; int l,r,s,e; }; std::vector<N> n; std::vector<int> id; std::vector<Box> bx;
  int build(int s,int e){ N q; q.b.clear(); for(int i=s;i<e;i++) q.b.add(bx[id[i]]); q.l=q.r=-1; q.s=s; q.e=e; int me=n.size(); n.push_back(q); if(e-s>4){ int ax=0; L w=0; for(int i=0;i<3;i++) if(q.b.b[i]-q.b.a[i]>w){w=q.b.b[i]-q.b.a[i];ax=i;} int m=(s+e)/2; std::nth_element(id.begin()+s,id.begin()+m,id.begin()+e,[&](int u,int v){return bx[u].a[ax]+bx[u].b[ax]<bx[v].a[ax]+bx[v].b[ax];}); int l=build(s,m),r=build(m,e); n[me].l=l; n[me].r=r; } return me; }
  void init(const Mesh&M){ bx.resize(M.t.size()); id.resize(M.t.size()); for(size_t i=0;i<M.t.size();i++){ bx[i].clear(); for(int k=0;k<3;k++) bx[i].add(M.v[M.t[i][k]]); id[i]=i; } n.clear(); if(!id.empty()) build(0,id.size()); }
  template<class Fn> void query(const Box&q,Fn fn){ if(n.empty()) return; std::vector<int> st{0}; while(!st.empty()){ int c=st.back(); st.pop_back(); if(!n[c].b.hit(q)) continue; if(n[c].l<0){ for(int i=n[c].s;i<n[c].e;i++) if(bx[id[i]].hit(q)) fn(id[i]); } else { st.push_back(n[c].l); st.push_back(n[c].r); } } } };
static U ek(int a,int b){ if(a>b) std::swap(a,b); return ((U)a<<32)|(U)(unsigned)b; }
struct KH{ size_t operator()(const std::array<int,4>&k)const{ U h=1469598103934665603ULL; for(int x:k){ h^=(U)(unsigned)x; h*=1099511628211ULL; h^=h>>29; } return h; } };
static std::string err;
static std::mt19937_64 rng(12345);
static bool inside(const Mesh&M,double x,double y,double z){ // signed ray count
  std::uniform_real_distribution<double> un(-1,1);
  for(int tr=0;tr<60;tr++){ double dx=un(rng),dy=un(rng),dz=un(rng); double l=std::sqrt(dx*dx+dy*dy+dz*dz); if(l<.2) continue; dx/=l;dy/=l;dz/=l; int c=0; bool bad=false;
    for(auto&t:M.t){ const V3&a=M.v[t[0]],&b=M.v[t[1]],&q=M.v[t[2]]; double e1x=b.x-a.x,e1y=b.y-a.y,e1z=b.z-a.z,e2x=q.x-a.x,e2y=q.y-a.y,e2z=q.z-a.z; double px=dy*e2z-dz*e2y,py=dz*e2x-dx*e2z,pz=dx*e2y-dy*e2x; double det=e1x*px+e1y*py+e1z*pz; double nn=std::sqrt((e1x*e1x+e1y*e1y+e1z*e1z)*(e2x*e2x+e2y*e2y+e2z*e2z)); if(nn==0) continue;
      double tx=x-a.x,ty=y-a.y,tz=z-a.z; double qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x; if(std::fabs(det)<1e-9*nn){ double area=std::sqrt(std::pow(e1y*e2z-e1z*e2y,2)+std::pow(e1z*e2x-e1x*e2z,2)+std::pow(e1x*e2y-e1y*e2x,2)); if(area<1e-9*nn) continue; double h=std::fabs(tx*(e1y*e2z-e1z*e2y)+ty*(e1z*e2x-e1x*e2z)+tz*(e1x*e2y-e1y*e2x))/area; if(h<2){ bad=true; break; } continue; }
      double u=(tx*px+ty*py+tz*pz)/det, v=(dx*qx+dy*qy+dz*qz)/det, s=(e2x*qx+e2y*qy+e2z*qz)/det; const double e=1e-9; if(u<-e||v<-e||u+v>1+e||s<-1e-3) continue; if(u<e||v<e||u+v>1-e||std::fabs(s)<1e-3){ bad=true; break; } c+=det>0?1:-1; }
    if(!bad) return c!=0; }
  err="ray"; return false; }
struct UF{ std::vector<int> p; int f(int x){ while(p[x]!=x){ p[x]=p[p[x]]; x=p[x]; } return x; } void u(int a,int b){ a=f(a); b=f(b); if(a!=b) p[a]=b; } };
typedef std::array<double,3> Q3;
static int boolop(const Mesh&A,const Mesh&B,int op,Mesh&R){
  // returns 0 ok, 1 exact zero met (nudge again), 2 failure
  const Mesh*M[2]={&A,&B}; int nA=A.v.size(), nB=B.v.size(); std::vector<Q3> X; std::unordered_map<std::array<int,4>,int,KH> pid; std::unordered_map<int,std::vector<std::pair<int,int>>> seg[2]; std::unordered_map<U,std::vector<std::pair<double,int>>> ep[2]; std::unordered_set<U> cons;
  Bvh bb; bb.init(B); bool zero=false, fail=false;
  for(size_t i=0;i<A.t.size()&&!zero&&!fail;i++){ Box q; q.clear(); for(int k=0;k<3;k++) q.add(A.v[A.t[i][k]]); bb.query(q,[&](int j){ if(zero||fail) return;
      const Tri&ta=A.t[i],&tb=B.t[j]; const V3*a[3]={&A.v[ta[0]],&A.v[ta[1]],&A.v[ta[2]]},*b[3]={&B.v[tb[0]],&B.v[tb[1]],&B.v[tb[2]]}; int s[3],u[3]; for(int k=0;k<3;k++) s[k]=o3(*b[0],*b[1],*b[2],*a[k]); if(s[0]&&s[0]==s[1]&&s[1]==s[2]) return; for(int k=0;k<3;k++) u[k]=o3(*a[0],*a[1],*a[2],*b[k]); if(u[0]&&u[0]==u[1]&&u[1]==u[2]) return;
      if(!s[0]||!s[1]||!s[2]||!u[0]||!u[1]||!u[2]){ zero=true; return; }
      int pt[6],np=0;
      auto edge=[&](int side,const Mesh&E,int e0,int e1,const V3*c[3],int other){ if(e0>e1) std::swap(e0,e1); const V3&p=E.v[e0],&r=E.v[e1]; int w0=o3(p,r,*c[0],*c[1]),w1=o3(p,r,*c[1],*c[2]),w2=o3(p,r,*c[2],*c[0]); if(!w0||!w1||!w2){ zero=true; return; } if(w0!=w1||w1!=w2) return;
        std::array<int,4> k{side,e0,e1,other}; auto it=pid.find(k); int id; if(it==pid.end()){ id=X.size(); pid[k]=id; double d0=std::fabs(o3d(*c[0],*c[1],*c[2],p)),d1=std::fabs(o3d(*c[0],*c[1],*c[2],r)),t=d0/(d0+d1); X.push_back({p.x+t*(double)(r.x-p.x),p.y+t*(double)(r.y-p.y),p.z+t*(double)(r.z-p.z)}); ep[side][ek(e0,e1)].push_back({t,id}); } else id=it->second; if(np<6) pt[np++]=id; };
      for(int k=0;k<3&&!zero;k++) if(s[k]!=s[(k+1)%3]) edge(0,A,ta[k],ta[(k+1)%3],b,j);
      for(int k=0;k<3&&!zero;k++) if(u[k]!=u[(k+1)%3]) edge(1,B,tb[k],tb[(k+1)%3],a,i);
      if(zero||np==0) return; if(np!=2){ err="pair "+std::to_string(np); fail=true; return; } seg[0][i].push_back({pt[0],pt[1]}); seg[1][j].push_back({pt[0],pt[1]}); cons.insert(ek(nA+nB+pt[0],nA+nB+pt[1])); }); }
  if(zero) return 1; if(fail) return 2;
  // global ids : A verts, B verts, crossing points
  int base=nA+nB; auto pos=[&](int g)->Q3{ if(g<nA) return {(double)A.v[g].x,(double)A.v[g].y,(double)A.v[g].z}; if(g<base) return {(double)B.v[g-nA].x,(double)B.v[g-nA].y,(double)B.v[g-nA].z}; return X[g-base]; };
  R.v.clear(); R.t.clear(); R.f.clear(); std::vector<Tri> keep; std::vector<int> kf;
  for(int side=0;side<2;side++){ const Mesh&S=*M[side]; int off=side?nA:0; for(auto&e:ep[side]) std::sort(e.second.begin(),e.second.end()); std::vector<Tri> T; std::vector<int> F; std::vector<int> touch;
    for(size_t i=0;i<S.t.size();i++){ const Tri&t=S.t[i]; std::vector<int> ring; bool cut=seg[side].count(i);
      for(int k=0;k<3;k++){ int a=t[k],b=t[(k+1)%3]; ring.push_back(off+a); auto it=ep[side].find(ek(a,b)); if(it!=ep[side].end()){ auto&l=it->second; if(a<b) for(auto&q:l) ring.push_back(base+q.second); else for(int z=(int)l.size()-1;z>=0;z--) ring.push_back(base+l[z].second); } }
      if(!cut&&ring.size()==3){ T.push_back({off+t[0],off+t[1],off+t[2]}); F.push_back(S.f[i]); continue; }
      std::vector<int> loc=ring; std::unordered_map<int,int> ix; for(size_t k=0;k<ring.size();k++) ix[ring[k]]=k; std::vector<int> sg; int nr=ring.size(); for(int k=0;k<nr;k++){ sg.push_back(k); sg.push_back((k+1)%nr); }
      if(cut) for(auto&q:seg[side][i]){ int e[2]; int g[2]={base+q.first,base+q.second}; for(int z=0;z<2;z++){ auto it=ix.find(g[z]); if(it==ix.end()){ ix[g[z]]=loc.size(); e[z]=loc.size(); loc.push_back(g[z]); } else e[z]=it->second; } sg.push_back(e[0]); sg.push_back(e[1]); sg.push_back(e[0]); sg.push_back(e[1]); }
      Q3 p0=pos(ring[0]); std::vector<Q3> P(loc.size()); for(size_t k=0;k<loc.size();k++){ Q3 q=pos(loc[k]); P[k]={q[0]-p0[0],q[1]-p0[1],q[2]-p0[2]}; }
      Q3 a=pos(off+t[0]),b=pos(off+t[1]),c=pos(off+t[2]); double n[3]={(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])}; int ax=0; for(int k=1;k<3;k++) if(std::fabs(n[k])>std::fabs(n[ax])) ax=k; int iu=(ax+1)%3,iv=(ax+2)%3; bool fl=n[ax]<0;
      double lo[2]={1e30,1e30},hi[2]={-1e30,-1e30}; for(auto&q:P){ lo[0]=std::min(lo[0],q[iu]);hi[0]=std::max(hi[0],q[iu]);lo[1]=std::min(lo[1],q[iv]);hi[1]=std::max(hi[1],q[iv]); } double sc=std::max(std::max(hi[0]-lo[0],hi[1]-lo[1]),1.0); double k2=268435456.0/sc;
      std::vector<L> xy; for(auto&q:P){ xy.push_back(std::llround((q[iu]-(lo[0]+hi[0])/2)*k2)); xy.push_back(std::llround((q[iv]-(lo[1]+hi[1])/2)*k2)); } int np=loc.size(); std::vector<int> out(3*(4*np+64)),rm(np); int cn=cdt_run(np,xy.data(),sg.size()/2,sg.data(),4*np+64,out.data(),rm.data()); if(cn<=0){ if(np>3&&std::fabs(n[ax])<sc*4) { /* sliver : fan */ for(int k=1;k+1<nr;k++){ T.push_back({ring[0],ring[k],ring[k+1]}); F.push_back(S.f[i]); } continue; } err="cdt "+std::to_string(cn); return 2; }
      for(int k=0;k<np;k++) if(rm[k]!=k) touch.push_back(1);
      for(int k=0;k<cn;k++){ int x=loc[out[3*k]],y=loc[out[3*k+1]],z=loc[out[3*k+2]]; if(fl) std::swap(y,z); T.push_back({x,y,z}); F.push_back(S.f[i]); } }
    if(!touch.empty()){ err="merged points"; return 1; }
    UF uf; uf.p.resize(T.size()); for(size_t i=0;i<T.size();i++) uf.p[i]=i; std::unordered_map<U,int> em; em.reserve(T.size()*2); for(size_t i=0;i<T.size();i++) for(int k=0;k<3;k++){ U e=ek(T[i][k],T[i][(k+1)%3]); if(cons.count(e)) continue; auto it=em.find(e); if(it==em.end()) em[e]=i; else uf.u(i,it->second); }
    std::unordered_map<int,std::pair<double,int>> big; auto area=[&](int i){ Q3 a=pos(T[i][0]),b=pos(T[i][1]),c=pos(T[i][2]); double x=(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),y=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),z=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); double l=std::max({std::hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]),std::hypot(c[0]-a[0],c[1]-a[1],c[2]-a[2]),1.0}); return std::sqrt(x*x+y*y+z*z)/l; };
    for(size_t i=0;i<T.size();i++){ int r=uf.f(i); double w=area(i); auto it=big.find(r); if(it==big.end()||it->second.first<w) big[r]={w,(int)i}; }
    std::unordered_map<int,bool> in; for(auto&q:big){ int i=q.second.second; Q3 a=pos(T[i][0]),b=pos(T[i][1]),c=pos(T[i][2]); in[q.first]=inside(*M[1-side],(a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3,(a[2]+b[2]+c[2])/3); }
    for(size_t i=0;i<T.size();i++){ bool q=in[uf.f(i)]; bool k = op==0 ? !q : op==2 ? q : side==0 ? !q : q; if(!k) continue; Tri t=T[i]; int f=F[i]; if(op==1&&side==1){ std::swap(t[1],t[2]); f=f|(1<<30); } keep.push_back(t); kf.push_back(f); } }
  std::unordered_map<int,int> mp; std::map<std::array<L,3>,int> wl; for(auto&t:keep){ Tri q; for(int k=0;k<3;k++){ auto it=mp.find(t[k]); if(it==mp.end()){ Q3 p=pos(t[k]); int id=R.v.size(); R.v.push_back({(L)std::llround(p[0]),(L)std::llround(p[1]),(L)std::llround(p[2])}); mp[t[k]]=id; q[k]=id; } else q[k]=it->second; } R.t.push_back(q); } R.f=kf; return 0; }
// collapse vertices that carry no shape : inside a flat patch, or in the middle of a straight edge
static void simplify(Mesh&M,double tol){
  int nv=M.v.size(); std::vector<std::vector<int>> vt_(nv); std::vector<char> dead(M.t.size(),0); for(size_t i=0;i<M.t.size();i++) for(int k=0;k<3;k++) vt_[M.t[i][k]].push_back(i);
  auto P=[&](int i)->Q3{ return {(double)M.v[i].x,(double)M.v[i].y,(double)M.v[i].z}; }; auto nrm=[&](Q3 a,Q3 b,Q3 c,double&len)->Q3{ Q3 n={(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])}; len=std::sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); return n; };
  auto dist=[](Q3 a,Q3 b){ return std::sqrt((a[0]-b[0])*(a[0]-b[0])+(a[1]-b[1])*(a[1]-b[1])+(a[2]-b[2])*(a[2]-b[2])); };
  std::vector<int> q; std::vector<char> inq(nv,1); for(int i=0;i<nv;i++) q.push_back(i); size_t h=0; size_t lim=(size_t)nv*12+1000;
  while(h<q.size()&&h<lim){ int v=q[h++]; inq[v]=0; std::vector<int> T; for(int t:vt_[v]) if(!dead[t]) T.push_back(t); vt_[v]=T; if(T.empty()) continue;
    std::map<int,std::pair<int,int>> nb; for(int t:T) for(int k=0;k<3;k++){ int w=M.t[t][k]; if(w==v) continue; auto it=nb.find(w); if(it==nb.end()) nb[w]={t,-1}; else it->second.second=t; }
    std::vector<int> fe; bool open=false; for(auto&e:nb){ if(e.second.second<0){ open=true; break; } if(M.f[e.second.first]!=M.f[e.second.second]) fe.push_back(e.first); } if(open) continue;
    std::vector<int> cand; Q3 pv=P(v); if(fe.empty()) for(auto&e:nb) cand.push_back(e.first); else if(fe.size()==2){ Q3 a=P(fe[0]),b=P(fe[1]); double l=dist(a,b),u=dist(a,pv),w=dist(b,pv); if(l<1) continue; double x=(pv[0]-a[0])*(b[0]-a[0])+(pv[1]-a[1])*(b[1]-a[1])+(pv[2]-a[2])*(b[2]-a[2]); double s=x/(l*l); double off=std::sqrt(std::max(0.0,u*u-s*s*l*l)); (void)w; if(off>tol||s<=0||s>=1) continue; cand=fe; } else continue;
    std::sort(cand.begin(),cand.end(),[&](int a,int b){ return dist(P(a),pv)<dist(P(b),pv); }); bool done=false;
    for(int w:cand){ Q3 pw=P(w); std::unordered_set<int> nw; for(int t:vt_[w]) if(!dead[t]) for(int k=0;k<3;k++) if(M.t[t][k]!=w) nw.insert(M.t[t][k]); int common=0; for(auto&e:nb) if(nw.count(e.first)) common++; if(common!=2) continue; bool ok=true;
      for(int t:T){ const Tri&x=M.t[t]; if(x[0]==w||x[1]==w||x[2]==w) continue; Q3 p[3],r[3]; for(int k=0;k<3;k++){ p[k]=P(x[k]); r[k]= x[k]==v ? pw : p[k]; } double l0,l1; Q3 n0=nrm(p[0],p[1],p[2],l0),n1=nrm(r[0],r[1],r[2],l1); double big=std::max({dist(r[0],r[1]),dist(r[1],r[2]),dist(r[2],r[0]),1.0}); if(l1/big<8){ ok=false; break; } double bg0=std::max({dist(p[0],p[1]),dist(p[1],p[2]),dist(p[2],p[0]),1.0}); if(l0/bg0>64){ double d=std::fabs((pw[0]-p[0][0])*n0[0]+(pw[1]-p[0][1])*n0[1]+(pw[2]-p[0][2])*n0[2])/l0; if(d>tol*1.5&&d>tol*dist(pw,pv)/(l0/bg0)){ ok=false; break; } if(n0[0]*n1[0]+n0[1]*n1[1]+n0[2]*n1[2]<.99*l0*l1){ ok=false; break; } } else { if(n0[0]*n1[0]+n0[1]*n1[1]+n0[2]*n1[2]<0){ /* a sliver may turn over : ask its face */ bool good=false; for(int u:T) if(u!=t&&M.f[u]==M.f[t]){ Q3 a[3]; for(int k=0;k<3;k++) a[k]=P(M.t[u][k]); double lu; Q3 nu=nrm(a[0],a[1],a[2],lu); double bg=std::max({dist(a[0],a[1]),dist(a[1],a[2]),dist(a[2],a[0]),1.0}); if(lu/bg>64){ good=nu[0]*n1[0]+nu[1]*n1[1]+nu[2]*n1[2]>.99*lu*l1; break; } } if(!good){ ok=false; break; } } } }
      if(!ok) continue; for(int t:T){ Tri&x=M.t[t]; if(x[0]==w||x[1]==w||x[2]==w){ dead[t]=1; continue; } for(int k=0;k<3;k++) if(x[k]==v) x[k]=w; vt_[w].push_back(t); } vt_[v].clear(); for(auto&e:nb) if(!inq[e.first]){ inq[e.first]=1; q.push_back(e.first); } done=true; break; } (void)done; }
  Mesh N; std::vector<int> mp(nv,-1); for(size_t i=0;i<M.t.size();i++) if(!dead[i]){ Tri t; for(int k=0;k<3;k++){ int v=M.t[i][k]; if(mp[v]<0){ mp[v]=N.v.size(); N.v.push_back(M.v[v]); } t[k]=mp[v]; } N.t.push_back(t); N.f.push_back(M.f[i]); } M=N; }
static Mesh RES; static Mesh load(int nv,const double*v,int nt,const int*t,const int*f){ Mesh M; M.v.resize(nv); for(int i=0;i<nv;i++) M.v[i]={(L)std::llround(v[3*i]*G),(L)std::llround(v[3*i+1]*G),(L)std::llround(v[3*i+2]*G)}; M.t.resize(nt); M.f.assign(f,f+nt); for(int i=0;i<nt;i++) M.t[i]={t[3*i],t[3*i+1],t[3*i+2]}; return M; }
extern "C" int mb_run(int na,const double*va,int ta,const int*tta,const int*fa,int nb,const double*vb,int tb,const int*ttb,const int*fb,int op,double tol,int*nv,int*nt){
  Mesh A=load(na,va,ta,tta,fa); std::uniform_int_distribution<int> jd(5,23); for(int k=0;k<40;k++){ Mesh B=load(nb,vb,tb,ttb,fb); L dx=jd(rng)*(rng()&1?1:-1),dy=jd(rng)*(rng()&1?1:-1),dz=jd(rng)*(rng()&1?1:-1); for(auto&p:B.v){ p.x+=dx; p.y+=dy; p.z+=dz; if(k>3){ p.x+=(int)(rng()%5)-2; p.y+=(int)(rng()%5)-2; p.z+=(int)(rng()%5)-2; } } err.clear(); int r=boolop(A,B,op,RES); if(r==0&&err.empty()){ if(tol>0) simplify(RES,tol*G); *nv=RES.v.size(); *nt=RES.t.size(); return 0; } if(r==2&&k>12){ fprintf(stderr,"bool: %s\n",err.c_str()); return 2; } } fprintf(stderr,"bool: gave up %s\n",err.c_str()); return 1; }
extern "C" void mb_get(double*v,int*t,int*f){ for(size_t i=0;i<RES.v.size();i++){ v[3*i]=RES.v[i].x/G; v[3*i+1]=RES.v[i].y/G; v[3*i+2]=RES.v[i].z/G; } for(size_t i=0;i<RES.t.size();i++){ for(int k=0;k<3;k++) t[3*i+k]=RES.t[i][k]; f[i]=RES.f[i]; } }
