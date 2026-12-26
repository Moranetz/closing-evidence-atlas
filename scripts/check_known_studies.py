"""Checks whether the search found 32 studies known to exist.
usage: python3 scripts/check_known_studies.py search/screening_stage1.csv"""
import csv,re,sys
csv.field_size_limit(10**9)
C='curriculum'; L='landmark'
K=[(C,'fitd',1999,'The foot-in-the-door compliance procedure'),(C,'ditf',1998,'door-in-the-face influence strategy'),(C,'ditf',2012,'door-in-the-face persuasive message strategy'),(C,'fitd',2005,'Foot-in-the-door and door-in-the-face: a comparative'),(C,'compliance',2013,'but you are free'),(C,'lowball',1981,'low-ball compliance technique'),(C,'precise-anchor',2013,'Precise offers are potent anchors'),(C,'range',2015,'Tandem anchoring'),(C,'extreme-anchor',2001,'First offers as anchors'),(C,'labeling',2007,'Putting feelings into words'),(C,'commitment',2018,'motivational interviewing process'),(C,'persuasion',2016,'Winning arguments: Interaction dynamics'),(C,'commitment',1959,'effect of severity of initiation'),
(L,'fitd',1966,'Compliance without pressure'),(L,'ditf',1975,'Reciprocal concessions procedure'),(L,'lowball',1978,'Low-ball procedure for producing compliance'),(L,'tna',1986,'Increasing compliance by improving the deal'),(L,'disrupt-then-reframe',1999,'disrupt-then-reframe technique'),(L,'reciprocity',1971,'Effects of a favor and liking on compliance'),(L,'reciprocity',2002,'Sweetening the till'),(L,'social-proof',2008,'A room with a viewpoint'),(L,'scarcity',1975,'Effects of supply and demand on ratings of object value'),(L,'precise-anchor',2008,'Precision of the anchor'),(L,'authority',1963,'Behavioral study of obedience'),(L,'authority',1974,'social power of a uniform'),(L,'gain/loss',1987,'effect of message framing on breast self-examination'),(L,'gain/loss',1981,'framing of decisions and the psychology of choice'),(L,'gain/loss',1998,'All frames are not created equal'),(L,'gain/loss',1990,'influence of message framing and issue involvement'),(L,'regulatory-fit',2004,'Bringing the frame into focus'),(L,'regulatory-fit',2004,'Regulatory fit and persuasion'),(L,'even-a-penny',1976,'Increasing compliance by legitimizing paltry contributions')]
n=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "search/screening_stage1.csv",errors='ignore'))); T=[(n(x['title']),x) for x in R]
tot={C:[0,0,0],L:[0,0,0]}
for g,t,y,k in K:
    h=[x for s,x in T if n(k) in s and x['year'][:4].isdigit() and abs(int(x['year'][:4])-y)<=2]
    tot[g][0]+=1; tot[g][1]+=bool(h); inc=any(x['decision']=='include' for x in h); tot[g][2]+=inc
    print(f"{g:10} {t:20} {y} {k[:48]:48}",'MISSING' if not h else [(x['provenance_techniques'][:24],x['decision'] or 'UNREAD') for x in h][:2])
print('total, in records, included:',tot)
