"""Shows why the pooled results were withdrawn. Run from the project folder. Needs numpy."""
import csv,importlib.util,numpy as np
sp=importlib.util.spec_from_file_location('p','scripts/pilot_meta_analysis.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
R=list(csv.DictReader(open('data/extracted_studies_pilot.csv')))
def E(t): return {x['study_id']:m.approximate_d(x) for x in R if t in x['technique_taxonomy_id'].split(';') and m.approximate_d(x)[0] is not None and 'STAGE-2 EXCLUDE' not in x['rob_notes']}
g,l=E('gain-framing'),E('loss-framing'); print('gain',len(g),'loss',len(l),'identical shared',sum(g.get(k)==v for k,v in l.items()))
neg=[(x['study_id'],m.approximate_d(x)[0]) for x in R if (m.approximate_d(x)[0] or 0)<0]; print('negative effects in whole dataset',neg, 'of',sum(m.approximate_d(x)[0] is not None for x in R))
se=np.array([v[1] for v in l.values()]); rng=np.random.default_rng(1)
def pool(y):
    w=1/se**2; mu=(w*y).sum()/w.sum(); Q=(w*(y-mu)**2).sum(); t=max(0,(Q-len(y)+1)/(w.sum()-(w**2).sum()/w.sum())); w=1/(se**2+t); return (w*y).sum()/w.sum(),w.sum()**-.5
for name,f in(('direction kept',lambda y:y),('direction removed',abs)):
    z=np.array([pool(f(rng.normal(0,se))) for _ in range(20000)]); print(name,'mean',z[:,0].mean().round(3),'| says "works" when nothing does:',(z[:,0]-1.96*z[:,1]>0).mean().round(3))
