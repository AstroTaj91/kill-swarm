import pandas as pd, numpy as np, json, re
raw='/home/claude/m14/raw/'
c=pd.read_pickle(raw+'cand.pkl'); scr=pd.read_csv(raw+'screen_gcat_dest.csv',dtype={'Satcat':str})
A=json.load(open(raw+'tierA_counts.json'))
Aby={a['ssn']:a for a in A}
# min mass across GCAT fields (Mass, DryMass, TotMass where nonzero); Aerospace pages carry no mass; DISCOSweb 401
txt=open(raw+'gcat_satcat.tsv',encoding='utf8',errors='replace').read().splitlines()
hdr=txt[0].lstrip('#').split('\t'); rows=[l.split('\t') for l in txt[2:] if l and not l.startswith('#')]
g=pd.DataFrame([r+['']*(len(hdr)-len(r)) for r in rows],columns=hdr).apply(lambda s:s.str.strip()).set_index('Satcat')
def num(s):
    try: return float(re.sub(r'[^\d.]','',s)) if s not in('','-') else np.nan
    except: return np.nan
def minmass(ssn):
    r=g.loc[ssn]; v=[num(r.Mass),num(r.DryMass)]; v=[x for x in v if x==x and x>0]; return min(v) if v else np.nan
nmap=scr.set_index('Satcat')[['n500','prov']].to_dict('index')
out=[]
for _,r in c.iterrows():
    ssn=r.Satcat; name=r.Name; notes=[]
    if 'Dragon Trunk' in name: notes.append('Dragon trunk: unpowered after jettison, "uncontrolled" ambiguous')
    row=dict(object=name,cospar=r.Piece,norad=ssn,mass_kg=r.m_primary,mass_source='GCAT (DryMass, else Mass); DISCOSweb 401 no token; Aerospace pages give no mass',min_mass_kg=minmass(ssn),reentry_utc=r.DDate+' (GCAT)',status_gcat=r.Status)
    if ssn in Aby:
        a=Aby[ssn]; row.update(reentry_utc=a['t']+' (Aerospace observed/predicted centre)',location_lat=a['lat'],location_lon=a['lon'],location_source=a['src'],location_uncertainty=a['unc'],n_stations_500km=a['n'],providers_counted=json.dumps(a['pp']))
        ok=(r.m_primary>=1000) and a['n']>=20
        row['qualifies']='YES_strict' if ok else 'NO'
        notes.append(a['notes'])
    elif ssn in nmap and not np.isnan(r.lat):
        n=nmap[ssn]['n500']
        row.update(location_lat=r.lat,location_lon=r.lon,location_source='GCAT Dest (NOT an official source; provenance undocumented; unverified vs Space-Track TIP)',location_uncertainty='whole-degree; "?" flag=%s'%('yes' if r.destq else 'no'),n_stations_500km=n,providers_counted=nmap[ssn]['prov'])
        if r.m_primary<1000: row['qualifies']='NO_mass_strict(reentry/dry mass<1000; max GCAT mass=%d)'%r.m_max
        elif n>=20: row['qualifies']='TIER_B_ONLY (stations>=20 at GCAT Dest; official location not retrieved)'
        else: row['qualifies']='NO_stations_at_GCAT_Dest'
    else:
        row.update(location_source='none found (GCAT Dest "-")',qualifies='NO_LOCATION_NOT_OBTAINED')
    row['notes']='; '.join(x for x in notes if x)
    out.append(row)
df=pd.DataFrame(out)
# Aerospace CSV events not in candidate list (mass<1000 or non-R) + non-qualifiers keep their station counts
ae=pd.read_csv(raw+'screen_aerospace_csv.csv',dtype={'ssn':str})
ext=[]
for _,r in ae.iterrows():
    if r.ssn in set(df.norad) and r.kind=='sighting' and r.ssn in Aby: continue
    if r.ssn in set(df.norad) and r.ssn in Aby: continue
    if r.ssn in set(df.norad) and r.kind=='recovery': continue
    mass=r.gcat_dry if str(r.gcat_dry) not in('nan','') else r.gcat_mass
    try: mass=float(mass)
    except: mass=np.nan
    if r.ssn in set(df.norad):
        i=df.index[df.norad==r.ssn][0]
        df.loc[i,['location_lat','location_lon','location_source','n_stations_500km','providers_counted','qualifies']]=[r.lat,r.lon,'Aerospace CSV '+r.kind,r.n500,r.prov,'NO_stations(<20)' if r.n500<20 else 'CHECK']
        df.loc[i,'reentry_utc']=str(r.t)+' (Aerospace observed)'
    else:
        ext.append(dict(object=r['name'],cospar='',norad=r.ssn,mass_kg=mass,mass_source='GCAT',min_mass_kg=mass,reentry_utc=str(r.t)+' (Aerospace observed)',location_lat=r.lat,location_lon=r.lon,location_source='Aerospace CSV '+r.kind,location_uncertainty='',n_stations_500km=r.n500,providers_counted=r.prov,qualifies='NO_mass(<1000)',notes=''))
df=pd.concat([df,pd.DataFrame(ext)],ignore_index=True)
# unscreened-for-location named cases
ex=[dict(object='Falcon 9 R/B Poland (Feb 2025)',cospar='2025-022Y',norad='62878',mass_kg=4000,mass_source='GCAT',min_mass_kg=4000,reentry_utc='2025-02-19T03:45 (Aerospace sighting time)',location_lat=52.4,location_lon=16.9,location_source='Aerospace page /reentries/62878: sightings map; "western Poland" only in linked source URL (approx. geocode, weak)',location_uncertainty='coarse',n_stations_500km=226,providers_counted="{'EarthScope_IRIS':71,'ORFEUS_EIDA':21,'RaspberryShake':134}",qualifies='NOT_COUNTED (official location not stated as text; sensitivity only)',notes='GCAT Dest 5W 52N (358 stations) differs by ~1500 km from Poland sighting: location sensitivity'),
    dict(object='Shenzhou-15 orbital module (Apr 2024)',cospar='2022-xxx',norad='56873',mass_kg=1500,mass_source='GCAT',min_mass_kg=1500,reentry_utc='2024-04-02T08:33 (Aerospace prediction +/-4 h)',location_lat=34.0,location_lon=-118.0,location_source='NOT official: southern California from press/Science paper cited on card; Aerospace page has only a map',location_uncertainty='n/a',n_stations_500km=5312,providers_counted="{'EarthScope_IRIS':1597,'NCEDC':95,'RaspberryShake':160,'SCEDC':3460}",qualifies='NOT_COUNTED (no official location retrieved; GCAT Dest 148W 17N has 0 stations)',notes='Sensitivity only. Would count if a Space-Track/Aerospace location over California is obtained'),
    dict(object='Starship Flight 7 / 8 (2025) and other Starship tests',cospar='n/a',norad='n/a',mass_kg='',mass_source='',min_mass_kg='',reentry_utc='',location_lat='',location_lon='',location_source='NOT SCREENED: not in GCAT satcat; no official location pulled',location_uncertainty='',n_stations_500km='',providers_counted='',qualifies='NOT_SCREENED',notes='see REPORT blind spots'),
    dict(object='Long March 5B cores 2020-2022',cospar='various',norad='45573,48275,53240,54?',mass_kg='',mass_source='',min_mass_kg='',reentry_utc='',location_lat='',location_lon='',location_source='Aerospace CSV for 2022-07-30 only (Malaysia, 3 stations); 2020/2021/2022-11 not verified',location_uncertainty='',n_stations_500km='',providers_counted='',qualifies='PARTIAL (2022-07-30 NO_stations; others not individually verified)',notes='2020 Cote dIvoire / 2021 Indian Ocean / 2022-11 events lie in GCAT screen; see REPORT')]
df=pd.concat([df,pd.DataFrame(ex)],ignore_index=True)
cols=['object','cospar','mass_kg','mass_source','min_mass_kg','reentry_utc','location_lat','location_lon','location_source','location_uncertainty','n_stations_500km','providers_counted','qualifies','notes','norad','status_gcat']
df[cols].to_csv('/home/claude/m14/coverage_census.csv',index=False)
print(len(df)); print(df.qualifies.str.split(' ').str[0].value_counts())
print(df[df.qualifies=='YES_strict'][['object','norad','mass_kg','n_stations_500km']])
tb=df[df.qualifies.str.startswith('TIER_B')]; print('tierB',len(tb)); print(tb.reentry_utc.str[:4].value_counts().sort_index().to_dict())
