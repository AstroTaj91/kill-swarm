import pandas as pd, numpy as np
raw='/home/claude/m14/raw/'
st=pd.read_pickle(raw+'st.pkl'); c=pd.read_pickle(raw+'cand.pkl')
st=st[st.net!='SY'].copy()  # SY = synthetic-seismogram network, not real stations
R=6371.0088
def hav(lat1,lon1,lat2,lon2):
    p1,p2=np.radians(lat1),np.radians(lat2); dl=np.radians(lon2-lon1)
    a=np.sin((p2-p1)/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
    return 2*R*np.arcsin(np.sqrt(a))
def count(lat,lon,t0,t1=None,rad_km=4.497*np.pi/180*R):
    """unique net.sta operating at t0 (and at t1 if given: station must operate at both) within rad_km; returns total and per-provider"""
    t1=t1 or t0
    d=hav(lat,lon,st.lat.values,st.lon.values)
    m=(d<=rad_km)&(st.T0.values<=np.datetime64(t0))&(st.T1.values>=np.datetime64(t1))
    s=st[m].drop_duplicates(['net','sta'])
    return len(s), s.groupby('prov').size().to_dict(), s
out=[]
for i,r in c.iterrows():
    if np.isnan(r.lat): continue
    dateonly = r.fmt in ('%Y %b %d','%Y %b')
    t0=pd.Timestamp(r['dt']); t1=t0+pd.Timedelta(hours=23,minutes=59) if dateonly else t0
    n,pp,_=count(r.lat,r.lon,t0,t1)
    n7,_,_=count(r.lat,r.lon,t0,t1,rad_km=700)
    out.append(dict(Satcat=r.Satcat,Name=r.Name,Piece=r.Piece,DDate=r.DDate,Status=r.Status,Dest=r.Dest,lat=r.lat,lon=r.lon,m_primary=r.m_primary,m_max=r.m_max,n500=n,n700=n7,prov=pp))
o=pd.DataFrame(out).sort_values('n500',ascending=False)
o.to_csv(raw+'screen_gcat_dest.csv',index=False)
pd.set_option('display.width',250,'display.max_colwidth',60)
print(len(o),(o.n500>=20).sum(),(o.n700>=20).sum())
print(o.head(30).to_string())
