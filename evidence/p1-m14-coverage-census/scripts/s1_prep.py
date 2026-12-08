import pandas as pd, numpy as np, re
from datetime import datetime
raw='/home/claude/m14/raw/'
prov={'EarthScope_IRIS':'stations_EarthScope_IRIS.txt','SCEDC':'stations_SCEDC.txt','NCEDC':'stations_NCEDC.txt','ORFEUS_EIDA':'stations_ORFEUS_EIDA.txt','GeoNet':'stations_GeoNet.txt','AusPass':'stations_AusPass.txt','RaspberryShake':'stations_RaspberryShake.txt'}
S=[]
for p,f in prov.items():
    for l in open(raw+f,encoding='utf8',errors='replace'):
        if l.startswith('#') or not l.strip(): continue
        a=[x.strip() for x in l.rstrip('\n').split('|')]
        if len(a)<8: continue
        try: S.append((p,a[0],a[1],float(a[2]),float(a[3]),a[6],a[7]))
        except: pass
st=pd.DataFrame(S,columns=['prov','net','sta','lat','lon','t0','t1'])
st['T0']=pd.to_datetime(st.t0.replace('',np.nan),errors='coerce',format='ISO8601').fillna(pd.Timestamp('1900-01-01')); st['T1']=pd.to_datetime(st.t1.replace('',np.nan),errors='coerce',format='ISO8601').fillna(pd.Timestamp('2100-01-01'))
st=st.dropna(subset=['lat','lon']); st=st[st.lat.between(-90,90)]
print(st.groupby('prov').size())
st.to_pickle(raw+'st.pkl')
txt=open(raw+'gcat_satcat.tsv',encoding='utf8',errors='replace').read().splitlines()
hdr=txt[0].lstrip('#').split('\t')
rows=[l.split('\t') for l in txt[2:] if l and not l.startswith('#')]
df=pd.DataFrame([r+['']*(len(hdr)-len(r)) for r in rows],columns=hdr).apply(lambda c:c.str.strip())
def num(s):
    try: return float(re.sub(r'[^\d.]','',s)) if s not in('','-') else np.nan
    except: return np.nan
for c in ['Mass','DryMass','TotMass']: df[c+'_n']=df[c].map(num)
def pdate(s):
    s=s.replace('?','').strip()
    for fmt in ('%Y %b %d %H%M:%S','%Y %b %d %H%M','%Y %b %d','%Y %b'):
        try: return datetime.strptime(s,fmt), fmt
        except: pass
    return None,None
def pdest(s):
    m=re.match(r'^([\d.]+)([EW])\s+([\d.]+)([NS])(\?*)$',s)
    if not m: return (np.nan,np.nan,'')
    return float(m[1])*(1 if m[2]=='E' else -1), float(m[3])*(1 if m[4]=='N' else -1), m[5]
d=df[df.DDate.str[:4].between('2018','2026')&df.Status.isin(['R','R?','AR','D'])].copy()
d[['dt','fmt']]=d.DDate.apply(lambda s: pd.Series(pdate(s)))
d[['lon','lat','destq']]=d.Dest.apply(lambda s: pd.Series(pdest(s)))
d['m_primary']=d.DryMass_n.fillna(d.Mass_n); d['m_max']=d[['Mass_n','DryMass_n']].max(axis=1)
d=d[(d.dt>=datetime(2018,1,1))&(d.dt<datetime(2026,12,1))]
c=d[d.m_max>=1000].copy()
print(len(d),len(c),'with dest',c.lat.notna().sum(),'primary>=1000',(c.m_primary>=1000).sum())
print(c.Status.value_counts().to_dict())
c.to_pickle(raw+'cand.pkl')
