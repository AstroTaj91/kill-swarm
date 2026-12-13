
"""Analytic crossing counter for circular orbits vs a rotating radial tether (T0/T1 method proof).
Tether: radial line on the equator, rotating with Earth, inertial angle thetaT(t)=L0+WE*t, from RE to RTIP km.
Corridor: cylinder of radius d km around the line. An event = one entry into the corridor, t in (0,T].
Independent of the stepping counter: uses closed-form node times, not time stepping.
"""
import numpy as np
MU=398600.4418; WE=7.2921159e-5; RE=6378.137; RTIP=100000.0

def count_inclined(a,inc,Om,u0,T,d,L0):
    """circular, inclined (sin i != 0). Returns integer count per object."""
    n=np.sqrt(MU/a**3)
    kmin=np.ceil(u0/np.pi).astype(int)          # first k with t_k>0  (t_k=(k*pi-u0)/n)
    kmin=np.where(kmin*np.pi-u0<=0,kmin+1,kmin)
    kmax=np.floor((n*T+u0)/np.pi).astype(int)
    cnt=np.zeros(a.size,dtype=np.int64)
    sO,cO,si,ci=np.sin(Om),np.cos(Om),np.sin(inc),np.cos(inc)
    for k in range(int(kmin.min()),int(kmax.max())+1):
        m=(k>=kmin)&(k<=kmax)
        if not m.any(): continue
        tk=(k*np.pi-u0[m])/n[m]
        thT=L0+WE*tk
        sg=(-1.0)**k
        Dl=(Om[m]+k*np.pi)-thT                  # node angle minus tether angle
        Dl=(Dl+np.pi)%(2*np.pi)-np.pi
        aa=a[m]
        ell=aa*np.sin(Dl)
        near=np.cos(Dl)>0
        vx=aa*sg*sO[m]*(WE-n[m]*ci[m]); vy=aa*sg*cO[m]*(n[m]*ci[m]-WE); vz=aa*sg*n[m]*si[m]
        vlat=vx*(-np.sin(thT))+vy*np.cos(thT)
        dmin=np.abs(ell*vz)/np.sqrt(vlat**2+vz**2)
        rad=aa*np.cos(Dl)
        hit=near&(dmin<d)&(rad>RE)&(rad<RTIP)
        idx=np.nonzero(m)[0]
        cnt[idx[hit]]+=1
    return cnt

def count_equatorial(a,s,theta0,T,d,L0):
    """circular equatorial; s=+1 prograde, -1 retrograde; theta0 = angle at t=0."""
    n=np.sqrt(MU/a**3)
    Om_rel=s*n-WE
    phi0=theta0-L0
    delta=np.arcsin(d/a)
    phie=-np.sign(Om_rel)*delta
    x0=phi0-phie; x1=x0+Om_rel*T
    c=np.where(Om_rel>0,np.floor(x1/(2*np.pi))-np.floor(x0/(2*np.pi)),
                         np.floor(x0/(2*np.pi))-np.floor(x1/(2*np.pi)))
    return c.astype(np.int64)
