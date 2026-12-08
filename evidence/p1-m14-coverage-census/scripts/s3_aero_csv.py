import pandas as pd, numpy as np
exec(open('/home/claude/m14/scripts/s2_screen.py').read().split("out=[]")[0])  # loads st, c, count()
raw='/home/claude/m14/raw/'
ae=pd.read_csv(raw+'aerospace_hist.csv')
ae=ae[ae['Sighting Latitude'].notna()|ae['Recovery Latitude'].notna()].copy()
ae['t']=pd.to_datetime(ae['Observed Reentry Date (UTC)'].str.replace('Z',''))
# full gcat for masses
txt=open(raw+'gcat_satcat.tsv',encoding='utf8',errors='replace').read().splitlines()
hdr=txt[0].lstrip('#').split('\t'); rows=[l.split('\t') for l in txt[2:] if l and not l.startswith('#')]
g=pd.DataFrame([r+['']*(len(hdr)-len(r)) for r in rows],columns=hdr).apply(lambda c:c.str.strip())
import re
def num(s):
    try: return float(re.sub(r'[^\d.]','',s)) if s not in('','-') else np.nan
    except: return np.nan
g['Mass_n']=g.Mass.map(num); g['Dry_n']=g.DryMass.map(num)
g=g.set_index('Satcat')
res=[]
for _,r in ae.iterrows():
    ssn=str(int(r.SSN)).zfill(5)
    m=g.loc[ssn] if ssn in g.index else None
    for kind,la,lo in (('sighting',r['Sighting Latitude'],r['Sighting Longitude']),('recovery',r['Recovery Latitude'],r['Recovery Longitude'])):
        if pd.isna(la): continue
        lo=lo-360 if lo>180 else lo
        n,pp,_=count(la,lo,r.t)
        res.append(dict(name=r['Object Name'],ssn=ssn,t=r.t,kind=kind,lat=la,lon=lo,gcat_name=None if m is None else m.Name,gcat_mass=None if m is None else m.Mass,gcat_dry=None if m is None else m.DryMass,gcat_tot=None if m is None else m.TotMass,gcat_status=None if m is None else m.Status,n500=n,prov=pp))
o=pd.DataFrame(res); o.to_csv(raw+'screen_aerospace_csv.csv',index=False)
pd.set_option('display.width',300,'display.max_columns',30,'display.max_colwidth',28)
print(o.to_string())
