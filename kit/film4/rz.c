// software renderer: 4x visibility buffer, deferred batch shading, shadow maps, ssao, bloom, dof, god rays
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <immintrin.h>
#ifndef W
#define W 1920
#define H 1080
#endif
#define PW (W+32)
#define SM 2048
#define KM 1024
#define BN 2048
typedef float f; typedef uint32_t u;
#define SIMD _Pragma("GCC ivdep")
#define AL __attribute__((aligned(64)))
static inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f lerpf(f a,f b,f t){return a+(b-a)*t;}
static inline f sstep(f a,f b,f x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
typedef struct{int nv,ni;f*p,*n,*c,*uv;u*ix;f cx,cy,cz,r;}Geo;
typedef struct{int w,h,n;uint8_t*mip[13];int mw[13],mh[13];}Tex;
typedef struct{int n;f*d;}Inst;
static Geo*G;static int nG;static Tex*TX;static int nT;static Inst*IN;static int nIn;
typedef struct{int geom,tex,flags,inst;f col[3],emis,rim,grain,gs,wind,spec,gloss,fill,alpha;int lod;f lodD,maxD,pad;f m[12];}Draw; //32
enum{F_DBL=1,F_CAST=2,F_RECV=4,F_DECAL=8,F_GROUND=16,F_UNLIT=64,F_WATER=128,F_BLEND=256,F_ADD=512,F_VEG=1024,F_NOFOG=2048,F_CLEAR=4096,F_SOFT=8192,F_LITB=16384,F_TRANS=32768,F_NOFLIP=65536,F_BUMP=131072,F_MOSS=262144,F_SNOW=524288,F_WETR=524288};
static f E[224];
#define UV(i) (&E[i])
// ---- frame vertex / triangle pools
#define MV 9000000
#define MT 9000000
static f*vx,*vy,*vz,*nx,*ny,*nz,*cr,*cg,*cb,*vu,*vv,*sx,*sy,*iw;static int nv;
typedef struct{f a0,b0,c0,a1,b1,c1;int v0,v1,v2;int draw;f lod;}Tri;static Tri*T;static int nt;
typedef struct{Draw*d;f cx,cy,cz;}Bl;
static f*zb[4];static u*ib[4];static f*sm,*km;
static Draw*D;static int nD;static f*tint; // per triangle draw-instance tint kept in vertex colour
static f*xm(size_t n){void*p;if(posix_memalign(&p,64,n*4+256))exit(3);memset(p,0,n*4+256);return p;}
static f *cR,*cG,*cB,*NX,*NY,*NZ,*ZL;
static void rast(f*zp,u*ip,int bw,int bh,f x0,f y0,f z0,f x1,f y1,f z1,f x2,f y2,f z2,f ox,f oy,u id,f ia){
 f mny=fminf(y0,fminf(y1,y2)),mxy=fmaxf(y0,fmaxf(y1,y2));int ya=(int)ceilf(mny-oy),yb=(int)floorf(mxy-oy);if(ya<0)ya=0;if(yb>bh-1)yb=bh-1;if(ya>yb)return;
 f mnx=fminf(x0,fminf(x1,x2)),mxx=fmaxf(x0,fmaxf(x1,x2));if(mxx-ox<0||mnx-ox>bw-1)return;
 f zx=((z1-z0)*(y2-y0)-(z2-z0)*(y1-y0))*ia,zy=((z2-z0)*(x1-x0)-(z1-z0)*(x2-x0))*ia;
 f ex[3]={x0,x1,x2},ey[3]={y0,y1,y2};f A[3],Bk[3];int typ[3]; // x=A*y+B, typ 1 lower bound, -1 upper
 for(int i=0;i<3;i++){int j=(i+1)%3;f dy=ey[j]-ey[i];if(fabsf(dy)<1e-7f){typ[i]=0;continue;}A[i]=(ex[j]-ex[i])/dy;Bk[i]=ex[i]-A[i]*ey[i];typ[i]=(dy*(ia>0?1:-1))<0?1:-1;}
 __m512 step=_mm512_set_ps(15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,0),vzx=_mm512_set1_ps(zx);__m512i vid=_mm512_set1_epi32(id);__m512 sx16=_mm512_mul_ps(step,vzx);
 for(int y=ya;y<=yb;y++){f py=y+oy;f lo=mnx-ox,hi=mxx-ox;for(int i=0;i<3;i++){if(!typ[i])continue;f x=A[i]*py+Bk[i]-ox;if(typ[i]>0){if(x>lo)lo=x;}else if(x<hi)hi=x;}
  int xa=(int)ceilf(lo-1e-3f),xb=(int)floorf(hi+1e-3f);if(xa<0)xa=0;if(xb>bw-1)xb=bw-1;if(xa>xb)continue;
  f*zr=zp+(size_t)y*(bw==W?PW:bw);u*ir=ip?ip+(size_t)y*PW:0;f zz=z0+(xa+ox-x0)*zx+(py-y0)*zy;
  for(int x=xa;x<=xb;x+=16,zz+=16*zx){int n=xb-x+1;__mmask16 k=n>=16?0xffff:(1u<<n)-1;__m512 z=_mm512_add_ps(_mm512_set1_ps(zz),sx16);__m512 o=_mm512_maskz_loadu_ps(k,zr+x);__mmask16 q=_mm512_mask_cmp_ps_mask(k,z,o,_CMP_GT_OQ);if(q){_mm512_mask_storeu_ps(zr+x,q,z);if(ir)_mm512_mask_storeu_epi32(ir+x,q,vid);}}}}
// sun shadow basis
static f SR[3],SU[3],SD[3],SC[3],SE,KR[3],KU[3],KF[3],KT;
static void basis(f*d,f*r,f*u_){f ux=0,uy=1,uz=0;if(fabsf(d[1])>.99f){ux=1;uy=0;}r[0]=d[1]*uz-d[2]*uy;r[1]=d[2]*ux-d[0]*uz;r[2]=d[0]*uy-d[1]*ux;f l=1/sqrtf(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]);for(int i=0;i<3;i++)r[i]*=l;u_[0]=r[1]*d[2]-r[2]*d[1];u_[1]=r[2]*d[0]-r[0]*d[2];u_[2]=r[0]*d[1]-r[1]*d[0];}
static inline f wind(f x,f z,f T_){return sinf(x*.18f+z*.13f-T_*1.5f)*.6f+sinf(x*.9f+z*.7f-T_*3.1f)*.25f+.25f;}
static f*tvx,*tvy,*tvz;
static void xform(Geo*g,const f*m,f wk,f ph){f T_=E[16],K=E[17];f a=m[0],b=m[1],c=m[2],d=m[3],e=m[4],q=m[5],h=m[6],i=m[7],j=m[8],k=m[9],l=m[10],o=m[11];const f*p=g->p;int n=g->nv;
 SIMD for(int t=0;t<n;t++){f x=p[t*3],y=p[t*3+1],z=p[t*3+2];tvx[t]=a*x+b*y+c*z+d;tvy[t]=e*x+q*y+h*z+i;tvz[t]=j*x+k*y+l*z+o;}
 if(wk>0){f w=wind(d,o,T_)*wk*K,ff=1;SIMD for(int t=0;t<n;t++){f y=p[t*3+1];f s=y*y*w;tvx[t]+=s;tvz[t]+=s*.45f;}(void)ff;(void)ph;}}
static int NCL;static int hidden(f x,f z,f*hs){*hs=1;for(int i=0;i<NCL;i++){f*c=&E[142+i*4];f dx=x-c[0],dz=z-c[1],d=sqrtf(dx*dx+dz*dz);if(d<c[2])return 1;if(c[3]>0&&d<c[2]+c[3]){f s=.4f+.6f*(d-c[2])/c[3];if(s<*hs)*hs=s;}}return 0;}
static void shadowGeo(Draw*dr,Geo*g,const f*m,int key){f sc=sqrtf(fmaxf(m[0]*m[0]+m[4]*m[4]+m[8]*m[8],fmaxf(m[1]*m[1]+m[5]*m[5]+m[9]*m[9],m[2]*m[2]+m[6]*m[6]+m[10]*m[10])));
 f x=m[0]*g->cx+m[1]*g->cy+m[2]*g->cz+m[3],y=m[4]*g->cx+m[5]*g->cy+m[6]*g->cz+m[7],z=m[8]*g->cx+m[9]*g->cy+m[10]*g->cz+m[11],R=g->r*sc;
 if(!key){f px=x-SC[0],py=y-SC[1],pz=z-SC[2];f a=px*SR[0]+py*SR[1]+pz*SR[2],b=px*SU[0]+py*SU[1]+pz*SU[2];if(fabsf(a)>SE+R||fabsf(b)>SE+R)return;}
 else{f px=x-E[69],py=y-E[70],pz=z-E[71];f d=px*KF[0]+py*KF[1]+pz*KF[2];if(d<-R||px*px+py*py+pz*pz>(E[75]+R)*(E[75]+R))return;}
 xform(g,m,dr->wind,0);int n=g->nv;static f*ax,*ay,*az;static int cap;if(cap<n){cap=n+1000;ax=xm(cap);ay=xm(cap);az=xm(cap);}
 if(!key){f k=SM/(2*SE);SIMD for(int i=0;i<n;i++){f px=tvx[i]-SC[0],py=tvy[i]-SC[1],pz=tvz[i]-SC[2];ax[i]=(px*SR[0]+py*SR[1]+pz*SR[2]+SE)*k;ay[i]=(px*SU[0]+py*SU[1]+pz*SU[2]+SE)*k;az[i]=(px*SD[0]+py*SD[1]+pz*SD[2])+500;}}
 else{SIMD for(int i=0;i<n;i++){f px=tvx[i]-E[69],py=tvy[i]-E[70],pz=tvz[i]-E[71];f d=px*KF[0]+py*KF[1]+pz*KF[2];f q=d>.05f?1/d:-1;az[i]=q;ax[i]=((px*KR[0]+py*KR[1]+pz*KR[2])*q/KT*.5f+.5f)*KM;ay[i]=((px*KU[0]+py*KU[1]+pz*KU[2])*q/KT*.5f+.5f)*KM;}}
 int S=key?KM:SM;f*buf=key?km:sm;for(int t=0;t<g->ni;t+=3){u a=g->ix[t],b=g->ix[t+1],c=g->ix[t+2];if(key&&(az[a]<0||az[b]<0||az[c]<0))continue;f ar=(ax[b]-ax[a])*(ay[c]-ay[a])-(ax[c]-ax[a])*(ay[b]-ay[a]);if(fabsf(ar)<1e-6f)continue;rast(buf,0,S,S,ax[a],ay[a],az[a],ax[b],ay[b],az[b],ax[c],ay[c],az[c],.5f,.5f,0,1/ar);}}
static void addTri(int a,int b,int c,int d,int dbl,int fl,f tw){f x0=sx[a],y0=sy[a],x1=sx[b],y1=sy[b],x2=sx[c],y2=sy[c];f ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fl)ar=-ar;if(ar>=0&&!dbl)return;if(fl)ar=-ar;if(fabsf(ar)<1e-5f)return;f mnx=fminf(x0,fminf(x1,x2)),mxx=fmaxf(x0,fmaxf(x1,x2)),mny=fminf(y0,fminf(y1,y2)),mxy=fmaxf(y0,fmaxf(y1,y2));if(mxx<0||mnx>W||mxy<0||mny>H||nt>=MT-2)return;
 if(floorf(mnx*4+.25f)==floorf(mxx*4+.25f)&&mxx-mnx<.12f)return;
 f ia=1/ar;Tri*t=&T[nt];t->a0=(y1-y2)*ia;t->b0=(x2-x1)*ia;t->c0=(x1*y2-x2*y1)*ia;t->a1=(y2-y0)*ia;t->b1=(x0-x2)*ia;t->c1=(x2*y0-x0*y2)*ia;t->v0=a;t->v1=b;t->v2=c;t->draw=d;t->lod=0;
 if(tw>0){f ua=fabsf((vu[b]-vu[a])*(vv[c]-vv[a])-(vu[c]-vu[a])*(vv[b]-vv[a]))*tw*tw;t->lod=.5f*log2f(ua/fabsf(ar)+1e-9f)-.35f;}
 nt++;u id=nt;static const f ox[4]={.125f,.375f,.625f,.875f},oy[4]={.625f,.125f,.875f,.375f};for(int s=0;s<4;s++)rast(zb[s],ib[s],W,H,x0,y0,iw[a],x1,y1,iw[b],x2,y2,iw[c],ox[s],oy[s],id,ia);}
static f FP[4][3];
static void proj(int i){f dx=vx[i]-E[0],dy=vy[i]-E[1],dz=vz[i]-E[2];f a=dx*E[3]+dy*E[4]+dz*E[5],b=dx*E[6]+dy*E[7]+dz*E[8],c=dx*E[9]+dy*E[10]+dz*E[11];f q=1/c;iw[i]=q;sx[i]=(a*q/E[12]*.5f+.5f)*W;sy[i]=(.5f-b*q/E[13]*.5f)*H;}
static int vis(f x,f y,f z,f R){f dx=x-E[0],dy=y-E[1],dz=z-E[2];f a=dx*E[3]+dy*E[4]+dz*E[5],b=dx*E[6]+dy*E[7]+dz*E[8],c=dx*E[9]+dy*E[10]+dz*E[11];if(c<-R)return 0;f kx=sqrtf(1+E[12]*E[12]),ky=sqrtf(1+E[13]*E[13]);return fabsf(a)<c*E[12]+R*kx&&fabsf(b)<c*E[13]+R*ky;}
static void mainGeo(int di,Draw*dr,Geo*g,const f*m,const f*tn){int n=g->nv;if(nv+n>MV-64)return;xform(g,m,dr->wind,0);int o=nv;
 f c00=m[5]*m[10]-m[6]*m[9],c01=m[6]*m[8]-m[4]*m[10],c02=m[4]*m[9]-m[5]*m[8],c10=m[2]*m[9]-m[1]*m[10],c11=m[0]*m[10]-m[2]*m[8],c12=m[1]*m[8]-m[0]*m[9],c20=m[1]*m[6]-m[2]*m[5],c21=m[2]*m[4]-m[0]*m[6],c22=m[0]*m[5]-m[1]*m[4];f det=m[0]*c00+m[1]*c01+m[2]*c02;f sg=det<0?-1:1;
 memcpy(vx+o,tvx,n*4);memcpy(vy+o,tvy,n*4);memcpy(vz+o,tvz,n*4);const f*q=g->n,*c=g->c,*w=g->uv;f r=dr->col[0],gg=dr->col[1],b=dr->col[2];if(tn){r*=tn[0];gg*=tn[1];b*=tn[2];}
 SIMD for(int i=0;i<n;i++){f a=q[i*3],e=q[i*3+1],h=q[i*3+2];nx[o+i]=(c00*a+c01*e+c02*h)*sg;ny[o+i]=(c10*a+c11*e+c12*h)*sg;nz[o+i]=(c20*a+c21*e+c22*h)*sg;cr[o+i]=c[i*3]*r;cg[o+i]=c[i*3+1]*gg;cb[o+i]=c[i*3+2]*b;vu[o+i]=w[i*2];vv[o+i]=w[i*2+1];}
 if((dr->flags&F_VEG)&&E[18]>0){f k=E[18];SIMD for(int i=0;i<n;i++){f l=(cr[o+i]*.35f+cg[o+i]*.5f+cb[o+i]*.15f);cr[o+i]+=(l*1.75f-cr[o+i])*k;cg[o+i]+=(l*1.12f-cg[o+i])*k;cb[o+i]+=(l*.45f-cb[o+i])*k;}}
 f N0=E[14];int bad=0;{f ex=E[0],ey=E[1],ez=E[2];SIMD for(int i=o;i<o+n;i++){f dx=vx[i]-ex,dy=vy[i]-ey,dz=vz[i]-ez;f a=dx*E[3]+dy*E[4]+dz*E[5],bb=dx*E[6]+dy*E[7]+dz*E[8],cc=dx*E[9]+dy*E[10]+dz*E[11];f q_=1/cc;iw[i]=cc>N0?q_:cc-N0-1e-6f;sx[i]=(a*q_/E[12]*.5f+.5f)*W;sy[i]=(.5f-bb*q_/E[13]*.5f)*H;}for(int i=o;i<o+n;i++)bad|=iw[i]<=0;}
 nv+=n;int dbl=dr->flags&F_DBL,fl=det<0;if(dr->flags&F_NOFLIP)dbl=1;f tw=dr->tex>=0?(f)TX[dr->tex].w:0;
 for(int t=0;t<g->ni;t+=3){int a=o+g->ix[t],b_=o+g->ix[t+1],c_=o+g->ix[t+2];if(bad){int k=(iw[a]>0)+(iw[b_]>0)+(iw[c_]>0);if(k==0)continue;if(k<3){int in[3]={a,b_,c_},out[4],no=0;for(int i=0;i<3;i++){int p=in[i],s=in[(i+1)%3];int pi=iw[p]>0,si=iw[s]>0;if(pi)out[no++]=p;if(pi!=si){f zp=(vx[p]-E[0])*E[9]+(vy[p]-E[1])*E[10]+(vz[p]-E[2])*E[11],zs=(vx[s]-E[0])*E[9]+(vy[s]-E[1])*E[10]+(vz[s]-E[2])*E[11];f h=(N0*1.001f-zp)/(zs-zp);if(nv>=MV-4)break;int v=nv++;
#define LI(X) X[v]=X[p]+(X[s]-X[p])*h
   LI(vx);LI(vy);LI(vz);LI(nx);LI(ny);LI(nz);LI(cr);LI(cg);LI(cb);LI(vu);LI(vv);proj(v);out[no++]=v;}}
   for(int i=2;i<no;i++)addTri(out[0],out[i-1],out[i],di,dbl,fl,tw);continue;}}
  addTri(a,b_,c_,di,dbl,fl,tw);}}
// ---- noise
static inline f hs(int x,int y,int z){u h=(u)x*374761393u+(u)y*668265263u+(u)z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return (f)((h^(h>>16))&0xffffff)*(1.f/16777215.f);}
static inline f n3(f x,f y,f z){f fx=floorf(x),fy=floorf(y),fz=floorf(z);int X=(int)fx,Y=(int)fy,Z=(int)fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);f a=hs(X,Y,Z),b=hs(X+1,Y,Z),c=hs(X,Y+1,Z),d=hs(X+1,Y+1,Z),e=hs(X,Y,Z+1),g=hs(X+1,Y,Z+1),h=hs(X,Y+1,Z+1),i=hs(X+1,Y+1,Z+1);a+=(b-a)*x;c+=(d-c)*x;e+=(g-e)*x;h+=(i-h)*x;a+=(c-a)*y;e+=(h-e)*y;return a+(e-a)*z;}
static f s2l[256];
static void texs(int id,f u_,f v_,f lod,f*o){Tex*t=&TX[id];int l=(int)(lod+.5f);if(l<0)l=0;if(l>=t->n)l=t->n-1;int w=t->mw[l],h=t->mh[l];u_-=floorf(u_);v_-=floorf(v_);f x=u_*w-.5f,y=(1-v_)*h-.5f;int xi=(int)floorf(x),yi=(int)floorf(y);f fx=x-xi,fy=y-yi;int x0=(xi+w)%w,x1=(xi+1+w)%w,y0=(yi+h)%h,y1=(yi+1+h)%h;uint8_t*p=t->mip[l],*a=p+(y0*w+x0)*4,*b=p+(y0*w+x1)*4,*c=p+(y1*w+x0)*4,*d=p+(y1*w+x1)*4;f k0=(1-fx)*(1-fy),k1=fx*(1-fy),k2=(1-fx)*fy,k3=fx*fy;for(int i=0;i<3;i++)o[i]=s2l[a[i]]*k0+s2l[b[i]]*k1+s2l[c[i]]*k2+s2l[d[i]]*k3;o[3]=(a[3]*k0+b[3]*k1+c[3]*k2+d[3]*k3)*(1/255.f);}
// ---- sky for a batch of directions
static void skyB(int n,f*restrict X,f*restrict Y,f*restrict Z,f*restrict R,f*restrict Gg,f*restrict Bb,int disc){f T_=E[15],cl=E[53],st=E[60],mo=E[61],gl=E[62];
 SIMD for(int i=0;i<n;i++){f x=X[i],y=Y[i],z=Z[i];f h=y>0?y:0;f k=clampf(h*1.5f,0,1);k=sqrtf(k)*(.8f+.2f*k);f r=lerpf(E[37],E[34],k),g=lerpf(E[38],E[35],k),b=lerpf(E[39],E[36],k);f s=x*E[19]+y*E[20]+z*E[21];s=s>0?s:0;f s2=s*s,s6=s2*s2*s2,s12=s6*s6,s36=s12*s12*s12;f q=(s6*.45f+s36*.6f)*(1-mo*.75f)*gl;r+=E[40]*q;g+=E[41]*q;b+=E[42]*q;R[i]=r;Gg[i]=g;Bb[i]=b;}
 if(disc)for(int i=0;i<n;i++){f s=X[i]*E[19]+Y[i]*E[20]+Z[i]*E[21];if(mo<.5f){f k=sstep(.9988f,.9993f,s)*6;R[i]+=E[57]*k;Gg[i]+=E[58]*k;Bb[i]+=E[59]*k;}else if(s>.99f){f m=sstep(.99865f,.99885f,s);f t=.72f+.35f*n3(X[i]*70,Y[i]*70,Z[i]*70);R[i]=lerpf(R[i],1.5f*t,m);Gg[i]=lerpf(Gg[i],1.55f*t,m);Bb[i]=lerpf(Bb[i],1.5f*t,m);f gg=powf(s,900)*.55f;R[i]+=.5f*gg;Gg[i]+=.6f*gg;Bb[i]+=.9f*gg;}}
 if(st>0){f mx=.55f,my=.35f,mz=-.76f;SIMD for(int i=0;i<n;i++){f y=Y[i]>0?Y[i]:0;f x=X[i]*230,yy=Y[i]*230,z=Z[i]*230;f fx=floorf(x),fy=floorf(yy),fz=floorf(z);f h=hs((int)fx,(int)fy,(int)fz);f dx=x-fx-.5f,dy=yy-fy-.5f,dz=z-fz-.5f;f d=sqrtf(dx*dx+dy*dy+dz*dz);f bnd=X[i]*mx+Y[i]*my*-1+Z[i]*mz*-1;bnd=1-fabsf(bnd)*3.2f;bnd=bnd>0?bnd:0;f th=.988f-.03f*bnd;f on=h>th?1.f:0.f;f k=clampf((.45f-d)/.45f,0,1);k=k*k*on*(.35f+1.6f*hs((int)fx+7,(int)fy,(int)fz))*st*(y*3>1?1:y*3)*1.6f;f neb=bnd*bnd*(.35f+.9f*n3(X[i]*6,Y[i]*6,Z[i]*6))*.10f*st*(y*3>1?1:y*3);R[i]+=k*.95f+neb*.8f;Gg[i]+=k*.97f+neb*.75f;Bb[i]+=k*1.05f+neb*1.25f;}}
 if(cl>.01f){SIMD for(int i=0;i<n;i++){f y=Y[i];f q=1.6f/((y>0?y:0)+.14f);f px=X[i]*q+T_*.012f,pz=Z[i]*q;f a=n3(px,pz,1)*.52f+n3(px*2.1f,pz*2.1f,2)*.27f+n3(px*4.3f,pz*4.3f,3)*.14f+n3(px*8.9f,pz*8.9f,4)*.07f;f c=clampf((a+cl*.24f-.60f)/.2f,0,1);c=c*c*(3-2*c);f hz=clampf((y-.01f)/.14f,0,1);c*=hz;f s=X[i]*E[19]+y*E[20]+Z[i]*E[21];s=s>0?s:0;f lit=1.05f-.38f*clampf((a+cl*.24f-.68f)/.22f,0,1);f s3=s*s*s;f al=c*(cl*1.6f<1?cl*1.6f:1)*.9f;R[i]+=((E[54]*(1+.2f*s3)+E[40]*.45f*s3)*lit-R[i])*al;Gg[i]+=((E[55]*(1+.2f*s3)+E[41]*.45f*s3)*lit-Gg[i])*al;Bb[i]+=((E[56]*(1+.2f*s3)+E[42]*.45f*s3)*lit-Bb[i])*al;}}}
// ---- batch shading
typedef struct{int n;int px[BN];f wt[BN];u id[BN];f X[BN],Y[BN];}Batch;
#define A_(n) static f n[BN+16] AL
A_(bx);A_(by);A_(bz);A_(bnx);A_(bny);A_(bnz);A_(br);A_(bg);A_(bb);A_(em);A_(rm);A_(gr);A_(gsz);A_(spc);A_(gls);A_(fil);A_(vdx);A_(vdy);A_(vdz);A_(zz_);A_(shd);A_(ksh);A_(lr);A_(lg);A_(lb);A_(unl);A_(wat);A_(gnd);A_(rcv);A_(nfg);A_(trn);A_(bmp);A_(mos);A_(sno);
static void shade(Batch*b,f*OR,f*OG,f*OB){int n=b->n;
 for(int i=0;i<n;i++){Tri*t=&T[b->id[i]-1];f x=b->X[i],y=b->Y[i];f b0=t->a0*x+t->b0*y+t->c0,b1=t->a1*x+t->b1*y+t->c1;b0=clampf(b0,0,1);b1=clampf(b1,0,1);f b2=1-b0-b1;if(b2<0){f s=1/(b0+b1);b0*=s;b1*=s;b2=0;}int p=t->v0,q=t->v1,r=t->v2;b0*=iw[p];b1*=iw[q];b2*=iw[r];f w=1/(b0+b1+b2);b0*=w;b1*=w;b2*=w;zz_[i]=w;
#define IT(X) (X[p]*b0+X[q]*b1+X[r]*b2)
  bx[i]=IT(vx);by[i]=IT(vy);bz[i]=IT(vz);bnx[i]=IT(nx);bny[i]=IT(ny);bnz[i]=IT(nz);br[i]=IT(cr);bg[i]=IT(cg);bb[i]=IT(cb);Draw*d=&D[t->draw];em[i]=d->emis;rm[i]=d->rim;gr[i]=d->grain;gsz[i]=d->gs;spc[i]=d->spec;gls[i]=d->gloss;fil[i]=d->fill;int fl=d->flags;unl[i]=(fl&F_UNLIT)?1:0;wat[i]=(fl&F_WATER)?1:0;gnd[i]=(fl&F_GROUND)?1:0;rcv[i]=(fl&F_RECV)?1:0;nfg[i]=(fl&F_NOFOG)?0:1;trn[i]=(fl&F_TRANS)?.55f:0;bmp[i]=(fl&F_BUMP)?1:0;mos[i]=(fl&F_MOSS)?1:0;sno[i]=(fl&F_SNOW)?1:0;
  if(d->tex>=0){f o[4];f U_=IT(vu),V_=IT(vv);if(fl&F_DECAL){if(U_>0&&U_<1&&V_>0&&V_<1){texs(d->tex,U_,V_,t->lod,o);f a=o[3];br[i]+=(o[0]-br[i])*a;bg[i]+=(o[1]-bg[i])*a;bb[i]+=(o[2]-bb[i])*a;if(d->pad>0)em[i]=d->pad*a;}}else{texs(d->tex,U_,V_,t->lod,o);br[i]*=o[0];bg[i]*=o[1];bb[i]*=o[2];}}
  if((fl&F_DBL)&&!(fl&F_NOFLIP)){f s=(bx[i]-E[0])*bnx[i]+(by[i]-E[1])*bny[i]+(bz[i]-E[2])*bnz[i];if(s>0){bnx[i]=-bnx[i];bny[i]=-bny[i];bnz[i]=-bnz[i];}}}
 f T_=E[15];int anyW=0;for(int i=0;i<n;i++)anyW|=wat[i]>0;
 SIMD for(int i=0;i<n;i++){f l=1/sqrtf(bnx[i]*bnx[i]+bny[i]*bny[i]+bnz[i]*bnz[i]+1e-12f);bnx[i]*=l;bny[i]*=l;bnz[i]*=l;f dx=bx[i]-E[0],dy=by[i]-E[1],dz=bz[i]-E[2];f q=1/sqrtf(dx*dx+dy*dy+dz*dz+1e-9f);vdx[i]=dx*q;vdy[i]=dy*q;vdz[i]=dz*q;}
 // bump from noise gradient, moss on upward faces
 {int any=0;for(int i=0;i<n;i++)any|=bmp[i]>0;if(any)SIMD for(int i=0;i<n;i++){f s=gsz[i]*1.7f,x=bx[i]*s,y=by[i]*s,z=bz[i]*s;f fd=1/(1+zz_[i]*.06f);f e=.09f;
#define BH(X,Y,Z) (n3(X,Y,Z)*.55f+n3((X)*2.7f,(Y)*2.7f,(Z)*2.7f)*.3f+n3((X)*6.9f,(Y)*6.9f,(Z)*6.9f)*.15f)
  f h=BH(x,y,z),hx=BH(x+e,y,z)-h,hy=BH(x,y+e,z)-h,hz=BH(x,y,z+e)-h;f k=bmp[i]*fd*7.5f;f d=hx*bnx[i]+hy*bny[i]+hz*bnz[i];f a=bnx[i]-(hx-d*bnx[i])*k,b_=bny[i]-(hy-d*bny[i])*k,c=bnz[i]-(hz-d*bnz[i])*k;f l=1/sqrtf(a*a+b_*b_+c*c);bnx[i]=a*l;bny[i]=b_*l;bnz[i]=c*l;
  f m=mos[i]*clampf((bny[i]*.75f+n3(bx[i]*1.3f,by[i]*1.3f,bz[i]*1.3f)*1.1f-.92f)*3.2f,0,1);f q=.65f+.7f*n3(bx[i]*22,by[i]*22,bz[i]*22);br[i]+=(.085f*q-br[i])*m;bg[i]+=(.15f*q-bg[i])*m;bb[i]+=(.022f*q-bb[i])*m;spc[i]*=1-m;}}
 // procedural surface detail
 SIMD for(int i=0;i<n;i++){f x=bx[i],y=by[i],z=bz[i],s=gsz[i];f a=n3(x*s,y*s,z*s),c=n3(x*s*4.3f+9,y*s*4.3f,z*s*4.3f);f k=1+gr[i]*(a+.6f*c-.8f);f g=n3(x*.12f,3,z*.12f)*.6f+n3(x*.9f,5,z*.9f)*.4f;f w=n3(x*.05f+7,1,z*.05f)*.6f*gnd[i];f k2=lerpf(1,.72f+.5f*g,gnd[i]);k*=k2;br[i]*=k*(1+.25f*w);bg[i]*=k*(1+.05f*w);bb[i]*=k*(1-.3f*w);}
 if(E[139]>0)SIMD for(int i=0;i<n;i++){f q=n3(bx[i]*1.7f,by[i]*1.7f,bz[i]*1.7f);f m=sno[i]*clampf((bny[i]*1.15f+q*.5f+E[139]*1.1f-1.42f)*5.f,0,1);f k=.80f+.14f*n3(bx[i]*.7f,2,bz[i]*.7f)+.08f*n3(bx[i]*19,by[i]*19,bz[i]*19);br[i]+=(.86f*k-br[i])*m;bg[i]+=(.92f*k-bg[i])*m;bb[i]+=(1.02f*k-bb[i])*m;trn[i]*=1-m;}
 if(E[140]>0)SIMD for(int i=0;i<n;i++){f m=sno[i]*E[140]*(1-wat[i]);br[i]*=1-.42f*m;bg[i]*=1-.4f*m;bb[i]*=1-.36f*m;spc[i]+=(.9f-spc[i])*m*clampf(bny[i],0,1);gls[i]+=(46-gls[i])*m;}
 if(anyW)for(int i=0;i<n;i++)if(wat[i]>0){f x=bx[i],z=bz[i],s=gsz[i],t=T_*spc[i];f e=.12f;f fd=1/(1+zz_[i]*.035f);
#define WH(X,Z) (n3((X)*s+t*.5f,t*.35f,(Z)*s)*.6f+n3((X)*s*2.7f-t*.6f,t*.5f+4,(Z)*s*2.7f+t*.4f)*.3f+n3((X)*s*6.1f,t*.9f,(Z)*s*6.1f-t)*.1f)
  f h=WH(x,z),hx=WH(x+e,z),hz=WH(x,z+e);f a=gls[i]*fd;bnx[i]=-(hx-h)/e*a;bnz[i]=-(hz-h)/e*a;bny[i]=1;f l=1/sqrtf(bnx[i]*bnx[i]+1+bnz[i]*bnz[i]);bnx[i]*=l;bny[i]*=l;bnz[i]*=l;}
 // sun shadow, 9-tap rotated pcf
 {f k=SM/(2*SE);f tx=2*SE/SM;f rad=E[200]>0?1.5f:fmaxf(1.1f,.035f/tx);SIMD for(int i=0;i<n;i++){f nb=tx*1.6f+.012f;f px=bx[i]+bnx[i]*nb-SC[0],py=by[i]+bny[i]*nb-SC[1],pz=bz[i]+bnz[i]*nb-SC[2];f a=(px*SR[0]+py*SR[1]+pz*SR[2]+SE)*k,c=(px*SU[0]+py*SU[1]+pz*SU[2]+SE)*k,d=(px*SD[0]+py*SD[1]+pz*SD[2])+500+tx*1.2f+.01f;
   int in=(a>4)&(a<SM-5)&(c>4)&(c<SM-5);a=in?a:8;c=in?c:8;f r=E[200]>0?.6f:hs((int)b->X[i],(int)b->Y[i],1)*6.2831f;f cs=(1-r*r*.5f+r*r*r*r*.04166f);cs=cosf(r);f sn=sinf(r);f s=0;
   s+=sm[(int)(c+(sn*.3f)*rad)*SM+(int)(a+cs*.3f*rad)]<d;s+=sm[(int)(c+cs*.75f*rad)*SM+(int)(a-sn*.75f*rad)]<d;s+=sm[(int)(c-sn*.95f*rad)*SM+(int)(a-cs*.95f*rad)]<d;s+=sm[(int)(c-cs*1.15f*rad)*SM+(int)(a+sn*1.15f*rad)]<d;f c7=.7071f*(cs-sn),s7=.7071f*(cs+sn);s+=sm[(int)(c+s7*1.4f*rad)*SM+(int)(a+c7*1.4f*rad)]<d;s+=sm[(int)(c-s7*.55f*rad)*SM+(int)(a-c7*.55f*rad)]<d;s+=sm[(int)(c+c7*1.5f*rad)*SM+(int)(a-s7*1.5f*rad)]<d;s+=sm[(int)(c-c7*1.3f*rad)*SM+(int)(a+s7*1.3f*rad)]<d;
   f v=s*.125f;f ed=fmaxf(fabsf(a-SM*.5f),fabsf(c-SM*.5f))/(SM*.5f);f fo=clampf((ed-.86f)*8,0,1);v=v+(1-v)*fo;shd[i]=in&&rcv[i]>0?v:1;}}
 SIMD for(int i=0;i<n;i++){f nl=bnx[i]*E[22]+bny[i]*E[23]+bnz[i]*E[24];f bk=clampf(-nl,0,1)*trn[i]+trn[i]*.25f;nl=(clampf(nl,0,1)+bk)*shd[i];f h=bny[i]*.5f+.5f;f fl=-(bnx[i]*vdx[i]+bny[i]*vdy[i]+bnz[i]*vdz[i]);fl=(fl>0?fl:0)*fil[i]*E[52];lr[i]=E[25]*nl+lerpf(E[31],E[28],h)+fl;lg[i]=E[26]*nl+lerpf(E[32],E[29],h)+fl;lb[i]=E[27]*nl+lerpf(E[33],E[30],h)+fl;}
 if(E[72]+E[73]+E[74]>0){f R=E[75];int use=E[82]>0;SIMD for(int i=0;i<n;i++){f dx=E[69]-bx[i],dy=E[70]-by[i],dz=E[71]-bz[i];f d2=dx*dx+dy*dy+dz*dz;f d=sqrtf(d2);f q=1/(d+1e-4f);dx*=q;dy*=q;dz*=q;f nl=bnx[i]*dx+bny[i]*dy+bnz[i]*dz;nl=clampf(nl*.85f+.15f,0,1);f at=powf(d+.05f,-E[76]);f w=1-(d/R)*(d/R)*(d/R)*(d/R);w=w>0?w*w:0;f sp=-(dx*KF[0]+dy*KF[1]+dz*KF[2]);f cn=clampf((sp-E[80])/(E[81]-E[80]+1e-5f),0,1);cn=cn*cn*(3-2*cn);f v=1;
   if(use){f px=bx[i]+bnx[i]*.03f-E[69],py=by[i]+bny[i]*.03f-E[70],pz=bz[i]+bnz[i]*.03f-E[71];f dd=px*KF[0]+py*KF[1]+pz*KF[2];f iq=1/(dd>.05f?dd:.05f);f a=((px*KR[0]+py*KR[1]+pz*KR[2])*iq/KT*.5f+.5f)*KM,c=((px*KU[0]+py*KU[1]+pz*KU[2])*iq/KT*.5f+.5f)*KM;int in=(dd>.05f)&(a>4)&(a<KM-5)&(c>4)&(c<KM-5);a=in?a:8;c=in?c:8;f z=iq*(1+.012f)+.0015f;f r=hs((int)b->X[i],(int)b->Y[i],2)*6.2831f;f cs=cosf(r)*1.7f,sn=sinf(r)*1.7f;f s=0;s+=km[(int)(c+sn)*KM+(int)(a+cs)]<z;s+=km[(int)(c+cs)*KM+(int)(a-sn)]<z;s+=km[(int)(c-sn)*KM+(int)(a-cs)]<z;s+=km[(int)(c-cs)*KM+(int)(a+sn)]<z;s+=km[(int)c*KM+(int)a]<z;v=in?s*.2f:1;}
   f k=nl*at*w*cn*v;lr[i]+=E[72]*k;lg[i]+=E[73]*k;lb[i]+=E[74]*k;ksh[i]=v;}}
 for(int j=0;j<4;j++){f*p=&E[83+j*7];if(p[3]+p[4]+p[5]<=0)continue;SIMD for(int i=0;i<n;i++){f dx=p[0]-bx[i],dy=p[1]-by[i],dz=p[2]-bz[i];f d=sqrtf(dx*dx+dy*dy+dz*dz)+1e-4f;f nl=(bnx[i]*dx+bny[i]*dy+bnz[i]*dz)/d;nl=clampf(nl*.8f+.2f,0,1);f w=1-(d/p[6])*(d/p[6])*(d/p[6])*(d/p[6]);w=w>0?w*w:0;f k=nl*w/(powf(d,1.6f)+.05f);lr[i]+=p[3]*k;lg[i]+=p[4]*k;lb[i]+=p[5]*k;}}
 if(E[200]>0){SIMD for(int i=0;i<n;i++){f nl=bnx[i]*E[22]+bny[i]*E[23]+bnz[i]*E[24];f t=sstep(.10f,.17f,nl)*sstep(.30f,.62f,shd[i]);f loc=(lr[i]-E[31]*.5f-E[28]*.5f-E[25]*(nl>0?nl:0)*shd[i])*E[209];loc=loc>0?loc:0;loc=sstep(.12f,.2f,loc)*.5f+sstep(.5f,.6f,loc)*.4f;lr[i]=lerpf(E[202],E[25],t)+loc*E[210];lg[i]=lerpf(E[203],E[26],t)+loc*E[211];lb[i]=lerpf(E[204],E[27],t)+loc*E[212];rm[i]=0;gr[i]*=.3f;}}
 // combine
 SIMD for(int i=0;i<n;i++){f u_=unl[i];f r=br[i]*lerpf(lr[i],1,u_),g=bg[i]*lerpf(lg[i],1,u_),b_=bb[i]*lerpf(lb[i],1,u_);f sd=vdx[i]*E[19]+vdy[i]*E[20]+vdz[i]*E[21];sd=sd>0?sd:0;f nv_=fabsf(bnx[i]*vdx[i]+bny[i]*vdy[i]+bnz[i]*vdz[i]);f fr=1-nv_;fr=fr*fr*fr;f rk=fr*E[50]*rm[i]*(.35f+.65f*sd);r+=E[47]*rk*(.25f+br[i]);g+=E[48]*rk*(.25f+bg[i]);b_+=E[49]*rk*(.25f+bb[i]);
  f sw=(1-wat[i])*spc[i];f hx=E[22]-vdx[i],hy=E[23]-vdy[i],hz=E[24]-vdz[i];f hl=1/sqrtf(hx*hx+hy*hy+hz*hz+1e-6f);f nh=(bnx[i]*hx+bny[i]*hy+bnz[i]*hz)*hl;nh=nh>0?nh:0;f sp=powf(nh,gls[i]+1);sp=E[200]>0?sstep(.45f,.55f,sp)*.35f:sp;sp*=sw*shd[i];r+=E[25]*sp;g+=E[26]*sp;b_+=E[27]*sp;f e=em[i];r+=br[i]*e;g+=bg[i]*e;b_+=bb[i]*e;br[i]=r;bg[i]=g;bb[i]=b_;}
 if(anyW){static f rx[BN+16] AL,ry[BN+16] AL,rz[BN+16] AL,s0[BN+16] AL,s1[BN+16] AL,s2[BN+16] AL;SIMD for(int i=0;i<n;i++){f k=2*(vdx[i]*bnx[i]+vdy[i]*bny[i]+vdz[i]*bnz[i]);rx[i]=vdx[i]-k*bnx[i];ry[i]=fabsf(vdy[i]-k*bny[i])+.02f;rz[i]=vdz[i]-k*bnz[i];}skyB(n,rx,ry,rz,s0,s1,s2,0);
  SIMD for(int i=0;i<n;i++){f w=wat[i];f c=-(vdx[i]*bnx[i]+vdy[i]*bny[i]+vdz[i]*bnz[i]);c=clampf(c,0,1);f q=1-c;f fr=.05f+.95f*q*q*q*q*q;fr=fr*.85f+.06f;f sp=rx[i]*E[22]+ry[i]*E[23]+rz[i]*E[24];sp=sp>0?sp:0;f p2=sp*sp;p2*=p2;p2*=p2;p2*=p2;p2*=p2;p2*=p2;p2*=p2;sp=p2*2.2f*(.3f+.7f*shd[i]);br[i]=lerpf(br[i],lerpf(br[i],s0[i],fr)+E[25]*sp,w);bg[i]=lerpf(bg[i],lerpf(bg[i],s1[i],fr)+E[26]*sp,w);bb[i]=lerpf(bb[i],lerpf(bb[i],s2[i],fr)+E[27]*sp,w);}}
 SIMD for(int i=0;i<n;i++){f d=zz_[i];f q=d*E[46];f ff=1-expf(-q*sqrtf(q));f y=by[i];f yk=y/60;yk=clampf(yk,0,1);ff*=1-.45f*yk;f my=y*.5f+E[1]*.5f;my=my>0?my:0;f mf=1-expf(-d*E[63]*expf(-my*E[64]));ff=ff+(1-ff)*mf;ff=clampf(ff*nfg[i],0,1);f s=vdx[i]*E[19]+vdy[i]*E[20]+vdz[i]*E[21];s=s>0?s:0;f s5=s*s;s5=s5*s5*s;br[i]+=(lerpf(E[43],E[40],s5)-br[i])*ff;bg[i]+=(lerpf(E[44],E[41],s5)-bg[i])*ff;bb[i]+=(lerpf(E[45],E[42],s5)-bb[i])*ff;}
 for(int i=0;i<n;i++){int p=b->px[i];f w=b->wt[i];OR[p]+=br[i]*w;OG[p]+=bg[i]*w;OB[p]+=bb[i]*w;NX[p]=bnx[i];NY[p]=bny[i];NZ[p]=bnz[i];}}
// ---- transparent
static void blendTri(Draw*d,f*p,f*uv,f*c){f X[3],Y[3],Q[3];for(int i=0;i<3;i++){f dx=p[i*3]-E[0],dy=p[i*3+1]-E[1],dz=p[i*3+2]-E[2];f a=dx*E[3]+dy*E[4]+dz*E[5],b=dx*E[6]+dy*E[7]+dz*E[8],q=dx*E[9]+dy*E[10]+dz*E[11];if(q<E[14])return;q=1/q;Q[i]=q;X[i]=(a*q/E[12]*.5f+.5f)*W;Y[i]=(.5f-b*q/E[13]*.5f)*H;}
 f ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(ar)<1e-4f)return;f ia=1/ar;f mnx=fminf(X[0],fminf(X[1],X[2])),mxx=fmaxf(X[0],fmaxf(X[1],X[2])),mny=fminf(Y[0],fminf(Y[1],Y[2])),mxy=fmaxf(Y[0],fmaxf(Y[1],Y[2]));int xa=(int)fmaxf(0,mnx),xb=(int)fminf(W-1,mxx),ya=(int)fmaxf(0,mny),yb=(int)fminf(H-1,mxy);int ad=d->flags&F_ADD,soft=d->flags&F_SOFT;
 f a0=(Y[1]-Y[2])*ia,b0=(X[2]-X[1])*ia,c0=(X[1]*Y[2]-X[2]*Y[1])*ia,a1=(Y[2]-Y[0])*ia,b1=(X[0]-X[2])*ia,c1=(X[2]*Y[0]-X[0]*Y[2])*ia;
 f lit[3]={1,1,1};if(d->flags&F_LITB){for(int k=0;k<3;k++)lit[k]=E[25+k]*.45f+E[28+k]*.8f+E[31+k]*.3f;if(E[72]>0){f dx=p[0]-E[69],dy=p[1]-E[70],dz=p[2]-E[71];f q=1/(1+dx*dx+dy*dy+dz*dz);for(int k=0;k<3;k++)lit[k]+=E[72+k]*q*.6f;}}
 for(int y=ya;y<=yb;y++){for(int x=xa;x<=xb;x++){f px=x+.5f,py=y+.5f;f u0=a0*px+b0*py+c0,u1=a1*px+b1*py+c1,u2=1-u0-u1;if(u0<0||u1<0||u2<0)continue;f q=u0*Q[0]+u1*Q[1]+u2*Q[2];size_t o=(size_t)y*PW+x;f zq=1/q;f zs=ZL[y*W+x];if(zq>zs)continue;f w=zq;f k0=u0*Q[0]*w,k1=u1*Q[1]*w,k2=u2*Q[2]*w;f U_=uv[0]*k0+uv[2]*k1+uv[4]*k2,V_=uv[1]*k0+uv[3]*k1+uv[5]*k2;f al=d->alpha;f t[4]={1,1,1,1};if(d->tex>=0){texs(d->tex,U_,V_,0,t);al*=t[3];}if(soft)al*=clampf((zs-zq)*1.6f,0,1)*clampf((zq-.25f)*1.5f,0,1);if(al<.002f)continue;f r=(c[0]*k0+c[3]*k1+c[6]*k2)*t[0]*d->col[0]*lit[0],g=(c[1]*k0+c[4]*k1+c[7]*k2)*t[1]*d->col[1]*lit[1],b=(c[2]*k0+c[5]*k1+c[8]*k2)*t[2]*d->col[2]*lit[2];int i=y*W+x;(void)o;if(ad){cR[i]+=r*al;cG[i]+=g*al;cB[i]+=b*al;}else{cR[i]+=(r-cR[i])*al;cG[i]+=(g-cG[i])*al;cB[i]+=(b-cB[i])*al;}}}}
static void blendGeo(Draw*d,Geo*g,const f*m,const f*tn){xform(g,m,0,0);Draw q=*d;if(tn){for(int k=0;k<3;k++)q.col[k]*=tn[k];q.alpha*=tn[3];if(q.alpha<=0.002f)return;}for(int t=0;t<g->ni;t+=3){f p[9],uv[6],c[9];for(int i=0;i<3;i++){u v=g->ix[t+i];p[i*3]=tvx[v];p[i*3+1]=tvy[v];p[i*3+2]=tvz[v];uv[i*2]=g->uv[v*2];uv[i*2+1]=g->uv[v*2+1];for(int k=0;k<3;k++)c[i*3+k]=g->c[v*3+k];}blendTri(&q,p,uv,c);}}
// ---- post helpers
typedef struct{int w,h;f*c[4];}Im;static Im im(int w,int h,int n){Im i={w,h,{0,0,0,0}};for(int k=0;k<n;k++)i.c[k]=xm((size_t)w*h);return i;}
static void blur1(f*s,f*d,int w,int h,int r,f sig){f k[33];f t=0;for(int i=0;i<=r;i++){k[i]=expf(-(f)i*i/(2*sig*sig));t+=i?2*k[i]:k[i];}for(int i=0;i<=r;i++)k[i]/=t;
 for(int y=0;y<h;y++){f*a=s+y*w,*o=d+y*w;SIMD for(int x=0;x<w;x++)o[x]=a[x]*k[0];for(int i=1;i<=r;i++){f q=k[i];SIMD for(int x=i;x<w-i;x++)o[x]+=(a[x-i]+a[x+i])*q;for(int x=0;x<i&&x<w;x++)o[x]+=(a[0]+a[x+i<w?x+i:w-1])*q*(x-i<0?1:1);for(int x=w-i>i?w-i:i;x<w;x++)o[x]+=(a[x-i]+a[w-1])*q;}}
 for(int y=0;y<h;y++){f*o=s+y*w,*a=d+y*w;SIMD for(int x=0;x<w;x++)o[x]=a[x]*k[0];for(int i=1;i<=r;i++){f*p=d+(y-i<0?0:y-i)*w,*q=d+(y+i>=h?h-1:y+i)*w;f c=k[i];SIMD for(int x=0;x<w;x++)o[x]+=(p[x]+q[x])*c;}}}
static inline f bil(const f*p,int w,int h,f x,f y){x=clampf(x-.5f,0,w-1.001f);y=clampf(y-.5f,0,h-1.001f);int a=(int)x,b=(int)y;x-=a;y-=b;const f*q=p+b*w+a;return (q[0]*(1-x)+q[1]*x)*(1-y)+(q[w]*(1-x)+q[w+1]*x)*y;}
static Im Q4,Q4b,D4,R6,B12,AO,AOt,tmp4;static uint8_t*out;
static int cmpB(const void*a,const void*b){f x=((Bl*)a)->cx,y=((Bl*)b)->cx;return x<y?1:x>y?-1:0;}
static void render(void){nv=nt=0;for(int s=0;s<4;s++){memset(zb[s],0,(size_t)PW*H*4);memset(ib[s],0,(size_t)PW*H*4);}memset(sm,0,(size_t)SM*SM*4);
 for(int i=0;i<3;i++){SD[i]=E[22+i];SC[i]=E[66+i];}SE=E[65];basis(SD,SR,SU);{f k=SM/(2*SE);f a=SC[0]*SR[0]+SC[1]*SR[1]+SC[2]*SR[2],b=SC[0]*SU[0]+SC[1]*SU[1]+SC[2]*SU[2];f da=floorf(a*k)/k-a,db=floorf(b*k)/k-b;for(int i=0;i<3;i++)SC[i]+=SR[i]*da+SU[i]*db;}
 KF[0]=E[77]-E[69];KF[1]=E[78]-E[70];KF[2]=E[79]-E[71];{f l=1/sqrtf(KF[0]*KF[0]+KF[1]*KF[1]+KF[2]*KF[2]+1e-9f);for(int i=0;i<3;i++)KF[i]*=l;}basis(KF,KR,KU);KT=E[82];int key=KT>0&&E[72]+E[73]+E[74]>0;if(key)memset(km,0,(size_t)KM*KM*4);NCL=(int)E[141];
 static Bl*BL;static int cB_;int nB=0;
 for(int di=0;di<nD;di++){Draw*d=&D[di];if(d->geom<0||d->geom>=nG||!G[d->geom].nv)continue;int bl=d->flags&(F_BLEND|F_ADD);int ni=d->inst>=0?IN[d->inst].n:1;Geo*g0=&G[d->geom];
  if(bl){if(nB+1>cB_){cB_=cB_*2+256;BL=realloc(BL,cB_*sizeof(Bl));}f x=d->m[3]-E[0],y=d->m[7]-E[1],z=d->m[11]-E[2];BL[nB].d=d;BL[nB].cx=(x*E[9]+y*E[10]+z*E[11]);nB++;continue;}
  for(int k=0;k<ni;k++){f mm[12];const f*m=d->m,*tn=0;Geo*g=g0;if(d->inst>=0){f*q=IN[d->inst].d+k*16;const f*a=d->m;int idn=a[0]==1&&a[5]==1&&a[10]==1&&a[3]==0&&a[7]==0&&a[11]==0&&a[1]==0&&a[2]==0;if(idn)memcpy(mm,q,48);else for(int r=0;r<3;r++)for(int c=0;c<4;c++)mm[r*4+c]=a[r*4]*q[c]+a[r*4+1]*q[4+c]+a[r*4+2]*q[8+c]+(c==3?a[r*4+3]:0);m=mm;tn=q+12;}
   f x=m[0]*g->cx+m[1]*g->cy+m[2]*g->cz+m[3],y=m[4]*g->cx+m[5]*g->cy+m[6]*g->cz+m[7],z=m[8]*g->cx+m[9]*g->cy+m[10]*g->cz+m[11];f s=sqrtf(fmaxf(m[0]*m[0]+m[4]*m[4]+m[8]*m[8],fmaxf(m[1]*m[1]+m[5]*m[5]+m[9]*m[9],m[2]*m[2]+m[6]*m[6]+m[10]*m[10])));f dx=x-E[0],dy=y-E[1],dz=z-E[2],ds=sqrtf(dx*dx+dy*dy+dz*dz);if(d->maxD>0&&ds>d->maxD)continue;if(d->alpha>1&&ds<d->alpha-1)continue;
   if((d->flags&F_CLEAR)&&NCL){f h;if(hidden(m[3],m[11],&h))continue;if(h<1){if(m!=mm){memcpy(mm,m,48);m=mm;}for(int r=0;r<12;r++)if((r&3)<3)mm[r]*=h;}}
   int v=vis(x,y,z,g->r*s*1.15f+.1f);if(d->lod>=0&&ds>d->lodD)g=&G[d->lod];
   if(d->flags&F_CAST){Geo*sg=g;shadowGeo(d,sg,m,0);if(key)shadowGeo(d,sg,m,1);}
   if(v)mainGeo(di,d,g,m,tn);}}
 // resolve
 size_t NP=(size_t)W*H;memset(cR,0,NP*4);memset(cG,0,NP*4);memset(cB,0,NP*4);static const f ox[4]={.125f,.375f,.625f,.875f},oy[4]={.625f,.125f,.875f,.375f};static Batch b;b.n=0;static f sX[W+16] AL,sY[W+16] AL,sZ[W+16] AL,s0[W+16] AL,s1[W+16] AL,s2[W+16] AL,sw[W+16];static int sp[W+16];
 for(int y=0;y<H;y++){int ns=0;for(int x=0;x<W;x++){size_t o=(size_t)y*PW+x;u i0=ib[0][o],i1=ib[1][o],i2=ib[2][o],i3=ib[3][o];int p=y*W+x;f zm=zb[0][o];if(zb[1][o]>zm)zm=zb[1][o];if(zb[2][o]>zm)zm=zb[2][o];if(zb[3][o]>zm)zm=zb[3][o];ZL[p]=zm>0?1/zm:1e6f;
   if(i0==i1&&i0==i2&&i0==i3){if(i0){b.px[b.n]=p;b.wt[b.n]=1;b.id[b.n]=i0;b.X[b.n]=x+.5f;b.Y[b.n]=y+.5f;b.n++;}else{sp[ns]=x;sw[ns++]=1;}}
   else{u I[4]={i0,i1,i2,i3};int same=I[0]&&I[1]&&I[2]&&I[3];if(same){int d0=T[I[0]-1].draw;same=T[I[1]-1].draw==d0&&T[I[2]-1].draw==d0&&T[I[3]-1].draw==d0&&D[d0].inst<0;if(same){f mn=fminf(fminf(zb[0][o],zb[1][o]),fminf(zb[2][o],zb[3][o]));same=mn>zm*.985f;if(same){int a=T[I[0]-1].v0,c;f dm=1;for(int s=1;s<4;s++){c=T[I[s]-1].v0;f l=(nx[a]*nx[a]+ny[a]*ny[a]+nz[a]*nz[a])*(nx[c]*nx[c]+ny[c]*ny[c]+nz[c]*nz[c]);f q=(nx[a]*nx[c]+ny[a]*ny[c]+nz[a]*nz[c])/sqrtf(l+1e-12f);if(q<dm)dm=q;}same=dm>.9f;}}}
    if(same){b.px[b.n]=p;b.wt[b.n]=1;b.id[b.n]=I[1];b.X[b.n]=x+ox[1];b.Y[b.n]=y+oy[1];b.n++;}
    else{int done=0;for(int s=0;s<4;s++){if(done>>s&1)continue;int c=0;f ax=0,ay=0;for(int t=s;t<4;t++)if(I[t]==I[s]){done|=1<<t;c++;ax+=ox[t];ay+=oy[t];}if(!I[s]){sp[ns]=x;sw[ns++]=c*.25f;}else{b.px[b.n]=p;b.wt[b.n]=c*.25f;b.id[b.n]=I[s];b.X[b.n]=x+ax/c;b.Y[b.n]=y+ay/c;b.n++;}}}}
   if(b.n>BN-8){shade(&b,cR,cG,cB);b.n=0;}}
  if(ns){SIMD for(int i=0;i<ns;i++){f a=((sp[i]+.5f)/W*2-1)*E[12],c=(1-(y+.5f)/H*2)*E[13];f x=E[9]+E[3]*a+E[6]*c,yy=E[10]+E[4]*a+E[7]*c,z=E[11]+E[5]*a+E[8]*c;f l=1/sqrtf(x*x+yy*yy+z*z);sX[i]=x*l;sY[i]=yy*l;sZ[i]=z*l;}skyB(ns,sX,sY,sZ,s0,s1,s2,1);
   for(int i=0;i<ns;i++){f m=0;if(E[63]>0){f my=E[1]>0?E[1]:0;m=(1-expf(-160*E[63]*expf(-my*E[64])))*expf(-fmaxf(sY[i],0)*14);}s0[i]+=(E[43]-s0[i])*m;s1[i]+=(E[44]-s1[i])*m;s2[i]+=(E[45]-s2[i])*m;int p=y*W+sp[i];cR[p]+=s0[i]*sw[i];cG[p]+=s1[i]*sw[i];cB[p]+=s2[i]*sw[i];}}}
 if(b.n)shade(&b,cR,cG,cB);
 // ambient occlusion at half size
 int hw=W/2,hh=H/2;f*ao=AO.c[0],*az=AO.c[1];if(E[122]>0){f RD=.6f;for(int y=0;y<hh;y++)for(int x=0;x<hw;x++)az[y*hw+x]=ZL[(y*2)*W+x*2];static f cs[16][8],sn[16][8];static int in;if(!in){in=1;for(int k=0;k<16;k++)for(int i=0;i<8;i++){f a=k/16.f*6.2831f+i*2.4f;cs[k][i]=cosf(a)*sqrtf((i+.6f)/8);sn[k][i]=sinf(a)*sqrtf((i+.6f)/8);}}
  for(int y=0;y<hh;y++){SIMD for(int x=0;x<hw;x++){f z=az[y*hw+x];int p=(y*2)*W+x*2;f NXv=NX[p]*E[3]+NY[p]*E[4]+NZ[p]*E[5],NYv=NX[p]*E[6]+NY[p]*E[7]+NZ[p]*E[8],NZv=NX[p]*E[9]+NY[p]*E[10]+NZ[p]*E[11];f u_=((x+.5f)/hw*2-1)*E[12],v_=(1-(y+.5f)/hh*2)*E[13];f px=u_*z,py=v_*z;f rad=RD/(z*E[13])*.5f*hh;rad=rad>90?90:rad;int kk=((x&3)<<2|(y&3))*5&15;f o=0;for(int i=0;i<8;i++){int xx=x+(int)(cs[kk][i]*rad),yy=y+(int)(sn[kk][i]*rad);xx=xx<0?0:xx>=hw?hw-1:xx;yy=yy<0?0:yy>=hh?hh-1:yy;f zz=az[yy*hw+xx];f qx=((xx+.5f)/hw*2-1)*E[12]*zz-px,qy=(1-(yy+.5f)/hh*2)*E[13]*zz-py,qz=zz-z;f l=sqrtf(qx*qx+qy*qy+qz*qz)+1e-4f;f c=(qx*NXv+qy*NYv+qz*NZv)/l-.12f;c=c>0?c:0;f w=clampf((RD*2.2f-l)/(RD*1.8f),0,1);o+=c*w;}f a=1-o*.27f;a=a<.12f?.12f:a;ao[y*hw+x]=z<120?a:1;}}
  f*t=AOt.c[0];for(int pss=0;pss<2;pss++){f*s=pss?t:ao,*d=pss?ao:t;for(int y=0;y<hh;y++)SIMD for(int x=0;x<hw;x++){f z=az[y*hw+x],a=s[y*hw+x],w=1;for(int i=-3;i<=3;i++){int xx=pss?x:x+i,yy=pss?y+i:y;xx=xx<0?0:xx>=hw?hw-1:xx;yy=yy<0?0:yy>=hh?hh-1:yy;f k=fabsf(az[yy*hw+xx]-z)<.05f*z+.04f?1.f:0.f;a+=s[yy*hw+xx]*k;w+=k;}d[y*hw+x]=a/w;}}
  f K=E[122];for(int y=0;y<H;y++){int yy=y/2;SIMD for(int x=0;x<W;x++){f z=ZL[y*W+x];int xx=x/2;f a=ao[yy*hw+xx];int x1=xx+1<hw?xx+1:xx,y1=yy+1<hh?yy+1:yy;f b_=ao[yy*hw+x1],c=ao[y1*hw+xx];f w1=fabsf(az[yy*hw+x1]-z)<.05f*z?(x&1)*.5f:0,w2=fabsf(az[y1*hw+xx]-z)<.05f*z?(y&1)*.5f:0;a=(a+b_*w1+c*w2)/(1+w1+w2);a=1+(a-1)*K;f o=1-a;cR[y*W+x]*=a+o*.10f;cG[y*W+x]*=a+o*.04f;cB[y*W+x]*=a;}}}
 if(E[200]>0){static f*em_,*iz_;if(!em_){em_=xm(NP);iz_=xm(NP);}SIMD for(size_t i=0;i<NP;i++)iz_[i]=1/ZL[i];f WD=E[201];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int p=y*W+x;f z0=iz_[p];f zc=z0;{int a=x>0?p-1:p,b_=x<W-1?p+1:p,c=y>0?p-W:p,d=y<H-1?p+W:p;zc=fmaxf(zc,fmaxf(fmaxf(iz_[a],iz_[b_]),fmaxf(iz_[c],iz_[d])));}
   f rr=clampf(WD*zc*E[208],.9f,WD);int ri_=(int)(rr+.5f);if(ri_<1)ri_=1;f m=0;static const int dx[4]={1,0,1,1},dy[4]={0,1,1,-1};
   for(int k=0;k<4;k++){int q=k>1?(int)(ri_*.72f+.5f):ri_;if(q<1)q=1;int xa=x+dx[k]*q,ya=y+dy[k]*q,xb=x-dx[k]*q,yb=y-dy[k]*q;if(xa<0||xb<0||ya<0||yb<0||xa>=W||xb>=W||ya>=H||yb>=H)continue;int a=ya*W+xa,b_=yb*W+xb;f za=iz_[a],zb_=iz_[b_];f mxz=fmaxf(z0,fmaxf(za,zb_));f d=fabsf(za+zb_-2*z0)/(mxz+1e-9f);if(mxz>1e-4f)m=fmaxf(m,sstep(.022f,.045f,d));
    if(k<2&&za>1e-4f&&zb_>1e-4f&&zc>.028f){int a1=y*W+x+dx[k]+dy[k]*W;if(a1<(int)NP){f dt=NX[p]*NX[a1]+NY[p]*NY[a1]+NZ[p]*NZ[a1];if(dt<.72f&&dt>-1.01f&&iz_[a1]>1e-4f)m=fmaxf(m,.8f*sstep(.72f,.45f,dt)*(zc>.05f?1:zc*20));}}}
   m*=sstep(E[213],E[213]*2.2f,zc);em_[p]=m;}
  for(int y=1;y<H-1;y++)SIMD for(int x=1;x<W-1;x++){int p=y*W+x;f m=(em_[p]*4+(em_[p-1]+em_[p+1]+em_[p-W]+em_[p+W])*2+em_[p-W-1]+em_[p-W+1]+em_[p+W-1]+em_[p+W+1])*.0625f;m=clampf(m*1.25f,0,1)*E[214];cR[p]+=(E[205]-cR[p])*m;cG[p]+=(E[206]-cG[p])*m;cB[p]+=(E[207]-cB[p])*m;}}
 // transparent, far to near
 qsort(BL,nB,sizeof(Bl),cmpB);for(int i=0;i<nB;i++){Draw*d=BL[i].d;Geo*g=&G[d->geom];if(d->inst>=0){int n=IN[d->inst].n;for(int k=0;k<n;k++){f*q=IN[d->inst].d+k*16;if(vis(q[3],q[7],q[11],g->r*fmaxf(fabsf(q[0])+fabsf(q[4])+fabsf(q[8]),fabsf(q[1])+fabsf(q[5])+fabsf(q[9]))+.2f))blendGeo(d,g,q,q+12);}}else blendGeo(d,g,d->m,0);}
 // quarter-size chain
 int w4=W/4,h4=H/4;f*src[3]={cR,cG,cB};for(int k=0;k<3;k++){f*s=src[k],*d=tmp4.c[k];for(int y=0;y<h4;y++)SIMD for(int x=0;x<w4;x++){f a=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)a+=s[(y*4+j)*W+x*4+i];a*=.0625f;d[y*w4+x]=a>8?8:a;}}
 {f th=.92f;SIMD for(int i=0;i<w4*h4;i++){f m=fmaxf(tmp4.c[0][i],fmaxf(tmp4.c[1][i],tmp4.c[2][i]));f k=clampf((m-th)/(th*1.3f),0,1);k=k*k*(3-2*k);Q4.c[0][i]=tmp4.c[0][i]*k;Q4.c[1][i]=tmp4.c[1][i]*k;Q4.c[2][i]=tmp4.c[2][i]*k;}}
 for(int k=0;k<3;k++){f*s=Q4.c[k],*d=B12.c[k];int w=B12.w,h=B12.h;for(int y=0;y<h;y++)for(int x=0;x<w;x++){f a=0;for(int j=0;j<3;j++)for(int i=0;i<3;i++)a+=s[(y*3+j)*w4+x*3+i];d[y*w+x]=a/9;}blur1(s,Q4b.c[k],w4,h4,7,3);blur1(d,Q4b.c[k],w,h,16,7);}
 int dof=E[121]>0;if(dof){f F=E[120],K=E[121];for(int y=0;y<h4;y++)for(int x=0;x<w4;x++){f r=0,g=0,b_=0,w=0;for(int j=0;j<4;j++)SIMD for(int i=0;i<4;i++){int p=(y*4+j)*W+x*4+i;f z=ZL[p];z=z>400?400:z;f c=clampf(fabsf(z-F)/z*K,0,1);f q=.004f+sstep(.1f,.7f,c);r+=fminf(cR[p],6)*q;g+=fminf(cG[p],6)*q;b_+=fminf(cB[p],6)*q;w+=q;}int o=y*w4+x;D4.c[0][o]=r;D4.c[1][o]=g;D4.c[2][o]=b_;D4.c[3][o]=w;}for(int k=0;k<4;k++)blur1(D4.c[k],Q4b.c[0],w4,h4,9,3.6f);}
 int ry_=0;f spx=0,spy=0;if(E[124]>0){f c=E[19]*E[9]+E[20]*E[10]+E[21]*E[11];if(c>.05f){ry_=1;spx=((E[19]*E[3]+E[20]*E[4]+E[21]*E[5])/c/E[12]*.5f+.5f)*R6.w;spy=(.5f-(E[19]*E[6]+E[20]*E[7]+E[21]*E[8])/c/E[13]*.5f)*R6.h;int w=R6.w,h=R6.h;static f*mk;if(!mk)mk=xm(w*h);for(int y=0;y<h;y++)for(int x=0;x<w;x++){int p=(y*6+3)*W+x*6+3;f l=(cR[p]+cG[p]+cB[p])/3;mk[y*w+x]=ZL[p]>5e5f?fminf(l,1.6f):0;}for(int y=0;y<h;y++)SIMD for(int x=0;x<w;x++){f dx=(spx-x)/30,dy=(spy-y)/30;f j=hs(x,y,3);f px=x+dx*j,py=y+dy*j,s=0,wt=1;for(int i=0;i<30;i++){int xi=(int)px,yi=(int)py;xi=xi<0?0:xi>=w?w-1:xi;yi=yi<0?0:yi>=h?h-1:yi;s+=mk[yi*w+xi]*wt;wt*=.955f;px+=dx;py+=dy;}R6.c[0][y*w+x]=s/30;}blur1(R6.c[0],Q4b.c[0],w,h,3,1.5f);}}
 // zoom / whip blur
 f zb_=E[133],bxx=E[134],byy=E[135];f*fR=cR,*fG=cG,*fB=cB;static f*aR,*aG,*aB;if(zb_>.001f||fabsf(bxx)+fabsf(byy)>.0005f){if(!aR){aR=xm(NP);aG=xm(NP);aB=xm(NP);}for(int y=0;y<H;y++)SIMD for(int x=0;x<W;x++){f dx=(x-W*.5f)*-zb_*.012f+bxx*W/12,dy=(y-H*.5f)*-zb_*.012f+byy*H/12;f r=0,g=0,b_=0;f j=hs(x,y,5)-.5f;for(int i=0;i<12;i++){f t=i+j-(zb_>.001f?0:5.5f);int xi=(int)(x+dx*t),yi=(int)(y+dy*t);xi=xi<0?0:xi>=W?W-1:xi;yi=yi<0?0:yi>=H?H-1:yi;int p=yi*W+xi;r+=cR[p];g+=cG[p];b_+=cB[p];}aR[y*W+x]=r/12;aG[y*W+x]=g/12;aB[y*W+x]=b_/12;}fR=aR;fG=aG;fB=aB;}
 f ex=E[111],sat=E[112],vig=E[119],fade=E[128],lid=E[129],grn=E[130],bl_=E[123];int seed=(int)E[131];f abr=E[132];int w12=B12.w,h12=B12.h;
 static f lin[3][W+16] AL;for(int y=0;y<H;y++){f v=(y+.5f)/H;f fy4=y/4.f+.125f,fy12=y/12.f;SIMD for(int x=0;x<W;x++){int p=y*W+x;f r=fR[p],g=fG[p],b_=fB[p];if(abr>0){int o=(int)((x-W*.5f)*abr*.012f);int a=x+o,c=x-o;a=a<0?0:a>=W?W-1:a;c=c<0?0:c>=W?W-1:c;r=fR[y*W+a];b_=fB[y*W+c];}
   if(dof){f z=ZL[p];z=z>400?400:z;f k=clampf(fabsf(z-E[120])/z*E[121],0,1);k=clampf((k-.12f)/.88f,0,1);k=k*k*(3-2*k);k=k>0?clampf(k*1.5f,0,1):0;f a=bil(D4.c[3],w4,h4,x/4.f,y/4.f);a=1/(a>1e-3f?a:1e-3f);r+=(bil(D4.c[0],w4,h4,x/4.f,y/4.f)*a-r)*k;g+=(bil(D4.c[1],w4,h4,x/4.f,y/4.f)*a-g)*k;b_+=(bil(D4.c[2],w4,h4,x/4.f,y/4.f)*a-b_)*k;}
   f k1=bl_*.55f,k2=bl_*.8f;r+=bil(Q4.c[0],w4,h4,x/4.f,fy4)*k1+bil(B12.c[0],w12,h12,x/12.f,fy12)*k2;g+=bil(Q4.c[1],w4,h4,x/4.f,fy4)*k1+bil(B12.c[1],w12,h12,x/12.f,fy12)*k2;b_+=bil(Q4.c[2],w4,h4,x/4.f,fy4)*k1+bil(B12.c[2],w12,h12,x/12.f,fy12)*k2;
   if(ry_){f q=bil(R6.c[0],R6.w,R6.h,x/6.f,y/6.f)*E[124];r+=q*E[125];g+=q*E[126];b_+=q*E[127];}lin[0][x]=r*ex;lin[1][x]=g*ex;lin[2][x]=b_*ex;}
  uint8_t*o=out+(size_t)y*W*3;static f o3[3][W+16] AL;for(int k=0;k<3;k++){f*l=lin[k],*q=o3[k];SIMD for(int x=0;x<W;x++){f c=l[x]>0?l[x]:0;c=E[200]>0?(c<1?c:1):(c*(2.51f*c+.03f))/(c*(2.43f*c+.59f)+.14f);c=c>1?1:c;c=powf(c,.45454f);q[x]=c*E[116+k]+E[113+k]*(1-c);}}
  SIMD for(int x=0;x<W;x++){f r=o3[0][x],g=o3[1][x],b_=o3[2][x];f l=r*.3f+g*.59f+b_*.11f;r=l+(r-l)*sat;g=l+(g-l)*sat;b_=l+(b_-l)*sat;r=clampf(r,0,1);g=clampf(g,0,1);b_=clampf(b_,0,1);r=lerpf(r,r*r*(3-2*r),.35f);g=lerpf(g,g*g*(3-2*g),.35f);b_=lerpf(b_,b_*b_*(3-2*b_),.35f);f qx=((x+.5f)/W-.5f)*1.05f,qy=(v-.5f)*.92f;f q=sqrtf(qx*qx+qy*qy);q=clampf((q-.3f)/.45f,0,1);q=q*q*(3-2*q)*vig;r+=(r*r*.55f-r)*q;g+=(g*g*.55f-g)*q;b_+=(b_*b_*.55f-b_)*q;f nn=(hs(x,y,seed)-.5f)*grn;r+=nn;g+=nn;b_+=nn;r+=(1-r)*E[136];g+=(1-g)*E[137];b_+=(1-b_)*E[138];
   f e=fabsf(v-.5f+.14f*((x+.5f)/W-.5f)*((x+.5f)/W-.5f))*2;f lk=lid>=1.1f?1:(lid<=.001f?0:1-sstep(lid-.08f,lid+.08f,e));f m=fade*lk*255;o3[0][x]=clampf(r*m,0,255);o3[1][x]=clampf(g*m,0,255);o3[2][x]=clampf(b_*m,0,255);}
  for(int x=0;x<W;x++){o[x*3]=(uint8_t)(o3[0][x]+.5f);o[x*3+1]=(uint8_t)(o3[1][x]+.5f);o[x*3+2]=(uint8_t)(o3[2][x]+.5f);}}}
static void rd(void*p,size_t n){uint8_t*q=p;while(n){size_t r=fread(q,1,n,stdin);if(!r)exit(0);q+=r;n-=r;}}
static int ri(void){int x;rd(&x,4);return x;}
int main(void){for(int i=0;i<256;i++)s2l[i]=i<11?i/255.f/12.92f:powf((i/255.f+.055f)/1.055f,2.4f);setvbuf(stdin,0,_IOFBF,1<<22);
 f**pp[]={&vx,&vy,&vz,&nx,&ny,&nz,&cr,&cg,&cb,&vu,&vv,&sx,&sy,&iw};for(int i=0;i<14;i++)*pp[i]=malloc((size_t)MV*4+256);T=malloc((size_t)MT*sizeof(Tri));tvx=xm(400000);tvy=xm(400000);tvz=xm(400000);for(int s=0;s<4;s++){zb[s]=xm((size_t)PW*H);ib[s]=(u*)xm((size_t)PW*H);}sm=xm((size_t)SM*SM);km=xm((size_t)KM*KM);size_t N=(size_t)W*H;cR=xm(N);cG=xm(N);cB=xm(N);NX=xm(N);NY=xm(N);NZ=xm(N);ZL=xm(N);Q4=im(W/4,H/4,3);Q4b=im(W/4,H/4,3);tmp4=im(W/4,H/4,3);D4=im(W/4,H/4,4);B12=im(W/12,H/12,3);R6=im(W/6,H/6,1);AO=im(W/2,H/2,2);AOt=im(W/2,H/2,1);out=malloc(N*3);FILE*of=0;int cD=0;
 for(;;){int op=ri();if(op==1){int id=ri();while(id>=nG){G=realloc(G,(nG+256)*sizeof(Geo));memset(G+nG,0,256*sizeof(Geo));nG+=256;}Geo*g=&G[id];int a=ri(),b=ri();if(g->nv!=a||g->ni!=b){free(g->p);free(g->n);free(g->c);free(g->uv);free(g->ix);g->p=malloc(a*12);g->n=malloc(a*12);g->c=malloc(a*12);g->uv=malloc(a*8);g->ix=malloc(b*4);}g->nv=a;g->ni=b;rd(g->p,a*12);rd(g->n,a*12);rd(g->c,a*12);rd(g->uv,a*8);rd(g->ix,b*4);f mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};for(int i=0;i<a*3;i++){f v=g->p[i];int k=i%3;if(v<mn[k])mn[k]=v;if(v>mx[k])mx[k]=v;}g->cx=(mn[0]+mx[0])/2;g->cy=(mn[1]+mx[1])/2;g->cz=(mn[2]+mx[2])/2;f r=0;for(int i=0;i<a;i++){f x=g->p[i*3]-g->cx,y=g->p[i*3+1]-g->cy,z=g->p[i*3+2]-g->cz;f d=x*x+y*y+z*z;if(d>r)r=d;}g->r=sqrtf(r);if(a>400000){tvx=realloc(tvx,a*4+256);tvy=realloc(tvy,a*4+256);tvz=realloc(tvz,a*4+256);}}
  else if(op==2){int id=ri();while(id>=nT){TX=realloc(TX,(nT+64)*sizeof(Tex));memset(TX+nT,0,64*sizeof(Tex));nT+=64;}Tex*t=&TX[id];int w=ri(),h=ri();if(t->w!=w||t->h!=h){for(int i=0;i<13;i++)free(t->mip[i]),t->mip[i]=0;t->w=w;t->h=h;int a=w,b=h;t->n=0;while(t->n<13){t->mw[t->n]=a;t->mh[t->n]=b;t->mip[t->n]=malloc(a*b*4);t->n++;if(a==1||b==1)break;a/=2;b/=2;}}rd(t->mip[0],w*h*4);for(int l=1;l<t->n;l++){int a=t->mw[l],b=t->mh[l],pw=t->mw[l-1];uint8_t*s=t->mip[l-1],*d=t->mip[l];for(int y=0;y<b;y++)for(int x=0;x<a;x++){uint8_t*q0=s+(y*2*pw+x*2)*4,*q1=q0+pw*4;int A=q0[3]+q0[7]+q1[3]+q1[7];uint8_t*o=d+(y*a+x)*4;for(int k=0;k<3;k++)o[k]=A?(q0[k]*q0[3]+q0[k+4]*q0[7]+q1[k]*q1[3]+q1[k+4]*q1[7])/A:(q0[k]+q0[k+4]+q1[k]+q1[k+4])/4;o[3]=A/4;}}}
  else if(op==3){int id=ri();while(id>=nIn){IN=realloc(IN,(nIn+64)*sizeof(Inst));memset(IN+nIn,0,64*sizeof(Inst));nIn+=64;}int n=ri();if(IN[id].n<n||!IN[id].d){free(IN[id].d);IN[id].d=malloc(n*64+64);}IN[id].n=n;rd(IN[id].d,(size_t)n*64);}
  else if(op==4){rd(E,sizeof E);nD=ri();if(nD>cD){cD=nD+1000;D=realloc(D,cD*sizeof(Draw));}rd(D,nD*sizeof(Draw));render();if(of){fwrite(out,1,N*3,of);}}
  else if(op==5){int n=ri();char c[4096];rd(c,n);c[n]=0;if(of)pclose(of);of=popen(c,"w");}
  else if(op==6){if(of)pclose(of);of=0;int n=ri();char c[1024];rd(c,n);c[n]=0;FILE*k=fopen(c,"w");if(k){fprintf(k,"%d %d\n",nt,nv);fclose(k);}}
  else if(op==7){int n=ri();char c[1024];rd(c,n);c[n]=0;FILE*k=fopen(c,"wb");fprintf(k,"P6\n%d %d\n255\n",W,H);fwrite(out,1,N*3,k);fclose(k);}
  else return 0;}}
