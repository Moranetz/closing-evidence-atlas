"""December 2026 second search on OpenAlex, in researchers' own words. Writes a JSON file in the current folder."""
import json,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor as T
X='(experiment OR randomized OR "field study" OR "field experiment")'
Q={
'mirroring':['(mimicry OR mimicking OR chameleon) AND (consumption OR salesperson OR sales OR tips OR negotiation OR retail)'],
'alternative-choice':['"single-option aversion" OR "single option aversion"'],
'trial-close':['("mere measurement" OR "question-behavior effect" OR "self-prophecy") AND (purchase OR sales OR consumer)'],
'puppy-dog':['"free trial" AND (experiment OR randomized) AND (conversion OR subscription OR retention OR purchase)','("return policy" OR "money-back guarantee") AND (experiment OR "meta-analysis") AND purchase'],
'ben-franklin':['("decisional balance" OR "pros and cons") AND (commitment OR purchase OR salesperson OR "decision making") AND (randomized OR experiment) AND (list OR listing OR sheet)'],
}
def g(a):
    k,i,q=a
    u='https://api.openalex.org/works?per-page=60&sort=cited_by_count:desc&select=id,title,publication_year,doi,cited_by_count,type,abstract_inverted_index&filter=title_and_abstract.search:'+urllib.parse.quote(q)
    for n in range(3):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'citation-check/1.0'}),timeout=30)); break
        except Exception as e: r={'results':[],'meta':{'count':str(e)}}; time.sleep(3)
    out=[]
    for x in r['results']:
        inv=x.pop('abstract_inverted_index') or {}
        x['abs']=' '.join(w for _,w in sorted((p,w) for w,v in inv.items() for p in v)); out.append(x)
    time.sleep(1); return k,i,r['meta']['count'],out
res=[]
with T(1) as p:
    for k,i,c,o in p.map(g,[(k,i,q) for k,v in Q.items() for i,q in enumerate(v)]): print(k,i,'total',c,'kept',len(o)); res+= [dict(x,tech=k) for x in o]
json.dump(res,open('r2.json','w'))
have={(x['doi'] or '').lower()[16:] for x in res}
for d in ['10.1016/j.jretconser.2010.11.006','10.1016/s0022-1031(03)00014-3','10.1016/j.jesp.2007.02.003','10.1086/522322','10.1086/671343','10.1016/0019-8501(96)00037-5','10.3389/fpsyg.2025.1568868']: print(d,d in have)
