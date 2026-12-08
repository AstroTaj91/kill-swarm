import pandas as pd, numpy as np, re, os, requests, json
exec(open('/home/claude/m14/scripts/s2_screen.py').read().split("out=[]")[0])  # st, c, hav, count
raw='/home/claude/m14/raw/'
os.makedirs(raw+'waveforms',exist_ok=True)

# ---- Tier A (official location text/coords from Aerospace) -- manual table, sources logged in REPORT
A=[
 dict(ssn='47782',obj='Falcon 9 R/B (Falcon 9-108 Stage 2)',cospar='2021-017BN',t='2021-03-26T04:00:00',lat=46.144935,lon=-121.765481,src='Aerospace CSV Reentry_History_Spreadsheet_08-25-23 (sighting; recovery 47.21,-119.47 Grant Co. WA)',unc='observed time given to the minute; Aerospace predicted window +/-2 h; sighting coordinate',notes='Washington State Mar 2021 case'),
 dict(ssn='44799',obj='SL-4 R/B (Soyuz-2-1v Blok-I)',cospar='2019-079C',t='2020-07-18T07:01:00',lat=29.433643,lon=-98.517252,src='Aerospace CSV (sighting lat/lon, location text blank)',unc='observed time to the minute',notes='GCAT Dest 101W 27N (differs ~330 km from Aerospace point)'),
 dict(ssn='42071',obj='Falcon 9 R/B (Falcon 9-031 Stage 2)',cospar='2017-014B',t='2022-02-06T07:30:00',lat=22.89053,lon=-109.9167,src='Aerospace CSV (sighting: Cabo San Lucas Mexico)',unc='observed time to the minute; Aerospace prediction +/-4 h',notes=''),
 dict(ssn='48342',obj='Dragon Resilience trunk debris',cospar='2020-084B',t='2022-07-08T21:05:00',lat=-36.5,lon=148.8,src='Aerospace CSV (sighting + recovery NSW Australia)',unc='observed time to the minute',notes='Dragon trunk: unpowered after jettison; "uncontrolled" is ambiguous (see REPORT); counted in strict-with-trunk tally'),
 dict(ssn='55840',obj='Dragon Endurance 2 trunk debris',cospar='2022-124B',t='2023-04-27T08:52:00',lat=38.3,lon=-107.2,src='Aerospace CSV (sighting Southwestern CO)',unc='observed time to the minute',notes='Dragon trunk; same ambiguity'),
 dict(ssn='59227',obj='Dragon Endurance 3 trunk debris',cospar='2024-042B?',t='2024-05-21T20:37:00',lat=35.532,lon=-82.837,src='Aerospace page /reentries/59227 text: debris recovery "Canton, North Carolina" (coordinates = my geocode of the town)',unc='Aerospace predicted time +/-1 h; place-name geocode (~10 km)',notes='Dragon trunk; same ambiguity. Time is Aerospace prediction centre, GCAT 20:16'),
 dict(ssn='58953',obj='Axiom-3 trunk debris',cospar='2024-014B',t='2024-02-26T11:01:00',lat=51.17,lon=-103.48,src='Aerospace page /reentries/58953 text: debris recovery "Ituna, Saskatchewan Canada" (coordinates = my geocode)',unc='Aerospace predicted time +/-1 h; place-name geocode',notes='Dragon trunk; same ambiguity. GCAT time 11:17'),
]
rows=[]
for a in A:
    n,pp,_=count(a['lat'],a['lon'],pd.Timestamp(a['t']))
    a['n']=n; a['pp']=pp
print(pd.DataFrame(A)[['ssn','obj','n','pp']].to_string())
json.dump(A,open(raw+'tierA_counts.json','w'),default=str,indent=1)

# Poland Falcon 9 (weak official location) and SZ-15 OM (location from literature, not official) -- sensitivity only
extra=[('62878','F9 Poland (Aerospace page: sightings ~03:45 UTC; "western Poland" only via source URL)','2025-02-19T03:45:00',52.4,16.9),
       ('62878','F9 at GCAT Dest 5W 52N, 04:43 UTC','2025-02-19T04:43:00',52.0,-5.0),
       ('56873','Shenzhou-15 OM, SoCal point (34.0,-118.0) from literature, not official','2024-04-02T08:33:00',34.0,-118.0),
       ('56873','Shenzhou-15 OM at GCAT Dest 148W 17N','2024-04-02T08:36:00',17.0,-148.0)]
ex=[]
for s,l,t,la,lo in extra:
    n,pp,_=count(la,lo,pd.Timestamp(t)); ex.append(dict(ssn=s,label=l,n=n,pp=pp));
print(pd.DataFrame(ex).to_string()); json.dump(ex,open(raw+'extra_counts.json','w'),default=str,indent=1)

# ---- R3 waveforms: nearest open IRIS stations
def pick(lat,lon,t,k=14):
    t=pd.Timestamp(t); s=st[(st.prov=='EarthScope_IRIS')&(st.T0<=t)&(st.T1>=t)].drop_duplicates(['net','sta']).copy()
    s['d']=hav(lat,lon,s.lat.values,s.lon.values); return s.sort_values('d').head(k)
R3=[]
for a in A[:5]:
    t=pd.Timestamp(a['t']); s0=(t-pd.Timedelta(minutes=1)).strftime('%Y-%m-%dT%H:%M:%S'); s1=(t+pd.Timedelta(minutes=4)).strftime('%Y-%m-%dT%H:%M:%S')
    got=0
    for _,r in pick(a['lat'],a['lon'],t).iterrows():
        if got>=3 and len(R3)>=0 and sum(1 for x in R3 if x['ssn']==a['ssn'])>=12: break
        u=f"https://service.iris.edu/fdsnws/dataselect/1/query?net={r.net}&sta={r.sta}&loc=*&cha=?HZ&start={s0}&end={s1}&nodata=204"
        try:
            resp=requests.get(u,timeout=90)
            ok = resp.status_code==200 and len(resp.content)>512
            R3.append(dict(ssn=a['ssn'],obj=a['obj'],net=r.net,sta=r.sta,dist_km=round(r.d),status=resp.status_code,bytes=len(resp.content),miniseed=resp.content[6:7] in (b'D',b'R',b'Q',b'M') if ok else False,url=u))
            if ok:
                open(raw+f"waveforms/{a['ssn']}_{r.net}_{r.sta}.mseed",'wb').write(resp.content); got+=1
        except Exception as e:
            R3.append(dict(ssn=a['ssn'],obj=a['obj'],net=r.net,sta=r.sta,dist_km=round(r.d),status='ERR',bytes=0,miniseed=False,url=u+' '+str(e)[:80]))
r3=pd.DataFrame(R3); r3.to_csv(raw+'R3_waveform_requests.csv',index=False); print(r3.drop(columns='url').to_string())
