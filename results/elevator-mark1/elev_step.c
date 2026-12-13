
#define _GNU_SOURCE
// elev_step.c : brute-force (time-stepping) corridor-entry counter for a rotating radial tether.
// usage: elev_step elements.bin N T_s d_km L0_rad dtheta RE RTIP out.bin
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
#define MU 398600.4418
#define WE 7.2921159e-5
static inline double dot3(const double*a,const double*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline double clamp01(double x){return x<0?0:(x>1?1:x);}
static double seg_seg_dist2(const double*p1,const double*q1,const double*p2,const double*q2){
  double d1[3]={q1[0]-p1[0],q1[1]-p1[1],q1[2]-p1[2]};
  double d2[3]={q2[0]-p2[0],q2[1]-p2[1],q2[2]-p2[2]};
  double r[3]={p1[0]-p2[0],p1[1]-p2[1],p1[2]-p2[2]};
  double a=dot3(d1,d1), e=dot3(d2,d2), f=dot3(d2,r), s,t;
  if(a<=1e-12 && e<=1e-12) return dot3(r,r);
  if(a<=1e-12){ s=0; t=clamp01(f/e);} else {
    double c=dot3(d1,r);
    if(e<=1e-12){ t=0; s=clamp01(-c/a);} else {
      double b=dot3(d1,d2), den=a*e-b*b;
      s = den!=0 ? clamp01((b*f-c*e)/den) : 0;
      t=(b*s+f)/e;
      if(t<0){t=0; s=clamp01(-c/a);} else if(t>1){t=1; s=clamp01((b-c)/a);} } }
  double c1[3],c2[3],dd[3];
  for(int k=0;k<3;k++){c1[k]=p1[k]+d1[k]*s; c2[k]=p2[k]+d2[k]*t; dd[k]=c1[k]-c2[k];}
  return dot3(dd,dd);
}
int main(int argc,char**argv){
  if(argc<10){fprintf(stderr,"args\n");return 1;}
  int N=atoi(argv[2]); double T=atof(argv[3]), d=atof(argv[4]), L0=atof(argv[5]), dth=atof(argv[6]);
  double RE=atof(argv[7]), RT=atof(argv[8]); double d2=d*d;
  double*el=malloc(sizeof(double)*6*N); FILE*f=fopen(argv[1],"rb"); if(fread(el,sizeof(double),6*N,f)!=(size_t)(6*N)){fprintf(stderr,"read\n");return 2;} fclose(f);
  int*cnt=calloc(N,sizeof(int)); double t0=omp_get_wtime(); double tot_steps=0;
  #pragma omp parallel for schedule(dynamic,32) reduction(+:tot_steps)
  for(int i=0;i<N;i++){
    double a=el[6*i],e=el[6*i+1],inc=el[6*i+2],Om=el[6*i+3],w=el[6*i+4],M0=el[6*i+5];
    double n=sqrt(MU/(a*a*a)); double np_=n*sqrt((1+e)/((1-e)*(1-e)*(1-e)));
    long ns=(long)ceil(T*(np_+WE)/dth); double dt=T/ns;
    double cO=cos(Om),sO=sin(Om),cw=cos(w),sw=sin(w),ci=cos(inc),si=sin(inc);
    double Px=cO*cw-sO*sw*ci, Py=-cO*sw-sO*cw*ci, Qx=sO*cw+cO*sw*ci, Qy=-sO*sw+cO*cw*ci, Rx=sw*si, Ry=cw*si;
    double sq=sqrt(1-e*e);
    double A[3]={RE,0,0},B[3]={RT,0,0};
    double p0[3],p1[3]; int inside0=0,c=0;
    for(long j=0;j<=ns;j++){
      double t=j*dt, M=M0+n*t, E=M;
      if(e>1e-12){ E=M+e*sin(M); for(int it=0;it<12;it++){double dE=(E-e*sin(E)-M)/(1-e*cos(E)); E-=dE; if(fabs(dE)<1e-13)break;} }
      double ce,se; sincos(E,&se,&ce);
      double xp=a*(ce-e), yp=a*sq*se;
      double X=Px*xp+Py*yp, Y=Qx*xp+Qy*yp, Z=Rx*xp+Ry*yp;
      double th=L0+WE*t, cth,sth; sincos(th,&sth,&cth);
      p1[0]=cth*X+sth*Y; p1[1]=-sth*X+cth*Y; p1[2]=Z;
      double dx = p1[0]<RE ? RE-p1[0] : (p1[0]>RT ? p1[0]-RT : 0);
      int inside1 = (dx*dx+p1[1]*p1[1]+p1[2]*p1[2]) < d2;
      if(j==0){ inside0=inside1; p0[0]=p1[0];p0[1]=p1[1];p0[2]=p1[2]; continue; }
      if(!inside0){
        // cheap reject on bounding box in y,z and x
        double ymin=fmin(p0[1],p1[1]),ymax=fmax(p0[1],p1[1]),zmin=fmin(p0[2],p1[2]),zmax=fmax(p0[2],p1[2]);
        double xmin=fmin(p0[0],p1[0]),xmax=fmax(p0[0],p1[0]);
        if(!(ymin>d||ymax<-d||zmin>d||zmax<-d||xmax<RE-d||xmin>RT+d)){
          if(seg_seg_dist2(p0,p1,A,B)<d2) c++;
        }
      }
      inside0=inside1; p0[0]=p1[0];p0[1]=p1[1];p0[2]=p1[2];
    }
    cnt[i]=c; tot_steps+=ns;
  }
  double t1=omp_get_wtime();
  f=fopen(argv[9],"wb"); fwrite(cnt,sizeof(int),N,f); fclose(f);
  printf("N=%d steps=%.3e wall=%.1fs\n",N,tot_steps,t1-t0);
  return 0;
}
