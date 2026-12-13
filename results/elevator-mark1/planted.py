
import numpy as np
MU=398600.4418; WE=7.2921159e-5; AGEO=(MU/WE**2)**(1/3)
def make(seed, spec):
    """spec: list of (name, n_incl, n_equ, a_lo, a_hi). Returns dict of arrays + shell labels."""
    rng=np.random.default_rng(seed)
    out={k:[] for k in ('shell','a','inc','Om','u0','equ','s')}
    for name,ni,ne,lo,hi in spec:
        a=rng.uniform(lo,hi,ni); inc=np.arccos(rng.uniform(-0.94,0.94,ni))
        Om=rng.uniform(0,2*np.pi,ni); u0=rng.uniform(0,2*np.pi,ni)
        for k,v in zip(('a','inc','Om','u0'),(a,inc,Om,u0)): out[k].append(v)
        out['equ'].append(np.zeros(ni,bool)); out['s'].append(np.zeros(ni)); out['shell']+= [name]*ni
        a=rng.uniform(lo,hi,ne); s=np.where(rng.random(ne)<0.5,1.0,-1.0)
        out['a'].append(a); out['inc'].append(np.where(s>0,0.0,np.pi)); out['Om'].append(np.zeros(ne))
        out['u0'].append(rng.uniform(0,2*np.pi,ne)); out['equ'].append(np.ones(ne,bool)); out['s'].append(s); out['shell']+=[name]*ne
    return {k:(np.concatenate(v) if k!='shell' else np.array(v)) for k,v in out.items()}
