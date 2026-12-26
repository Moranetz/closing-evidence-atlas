"""December 2026 second search on OpenAlex, in researchers' own words. Writes a JSON file in the current folder."""
import json,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor as T
X='(experiment OR randomized OR "field study" OR "field experiment")'
Q={
'mirroring':[f'(mimicry OR mimicking OR "verbal mimicry") AND (customer OR salesperson OR tip OR negotiation OR consumer) AND {X}'],
'alternative-choice':['("closing technique" OR "closing techniques") AND (sales OR salesperson OR prospect)',f'("single-option aversion" OR "illusion of choice" OR "either-or") AND (purchase OR compliance OR consumer) AND {X}'],
'summary-close':[f'("benefit summary" OR "summary of benefits" OR "message repetition") AND (salesperson OR selling OR persuasion) AND {X}'],
'trial-close':[f'("mere measurement" OR "question-behavior effect" OR "intention question") AND (purchase OR sales OR consumer) AND {X}'],
'ben-franklin':[f'("pros and cons" OR "decisional balance" OR "balance sheet") AND (persuasion OR purchase OR compliance OR commitment) AND {X}'],
'puppy-dog':[f'("free trial" OR "trial period" OR "money-back guarantee" OR "return policy") AND (purchase OR conversion OR adoption) AND (randomized OR "field experiment")',f'("mere touch" OR "touching" OR "psychological ownership") AND (purchase OR valuation OR "willingness to pay") AND {X}'],
'sharp-angle':[f'("conditional offer" OR "contingent concession" OR "conditional concession" OR "implementation intention") AND (negotiation OR sales OR purchase) AND {X}'],
'mutual-close-plan':[f'("implementation intentions" OR "joint planning" OR "action plan") AND (buyer OR purchase OR sales) AND {X}'],
'multi-threading':['("buying center" OR "multiple contacts" OR "relationship multiplexity" OR "contact density") AND (salesperson OR "key account" OR B2B) AND (performance OR "sales growth" OR experiment)'],
'isolate-and-conquer':[f'("objection handling" OR "sales objections" OR "customer objections") AND (salesperson OR selling OR customer)'],
'reverse-objection':[f'("two-sided message" OR "two-sided advertising" OR refutational OR "forewarning of objections") AND (sales OR consumer OR purchase OR persuasion) AND {X}'],
'accusation-audit':[f'("stealing thunder" OR "acknowledging resistance" OR "self-disclosure of negative information" OR "blemishing effect") AND (persuasion OR consumer OR compliance OR purchase)'],
'spin':['("SPIN selling" OR "implication questions" OR "need-payoff") AND (sales OR selling)',f'("asking questions" OR "question asking" OR "open-ended questions") AND (salesperson OR "sales calls" OR selling) AND (performance OR experiment)'],
'bracketing':[f'("range offers" OR "bolstering range" OR "tandem anchoring" OR "offer ranges" OR "range offer") AND (negotiation OR bargaining)','("midpoint" OR "split the difference") AND (negotiation OR bargaining) AND (offer OR counteroffer) AND '+X]}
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
    return k,i,r['meta']['count'],out
res=[]
with T(2) as p:
    for k,i,c,o in p.map(g,[(k,i,q) for k,v in Q.items() for i,q in enumerate(v)]): print(k,i,'total',c,'kept',len(o)); res+= [dict(x,tech=k) for x in o]
json.dump(res,open('r.json','w'))
have={(x['doi'] or '').lower()[16:] for x in res}
for d in ['10.1016/j.jretconser.2010.11.006','10.1016/s0022-1031(03)00014-3','10.1016/j.jesp.2007.02.003','10.1086/522322','10.1086/671343','10.1016/0019-8501(96)00037-5','10.3389/fpsyg.2025.1568868']: print(d,d in have)
