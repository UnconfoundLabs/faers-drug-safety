import json,urllib.request,urllib.parse,collections,time,sys
W='receivedate:[20240701 TO 20241231]'
def get(search,limit=1000,skip=0,count=None):
    p={'search':search}
    if count: p['count']=count
    else: p['limit']=limit; p['skip']=skip
    u='https://api.fda.gov/drug/event.json?'+urllib.parse.urlencode(p)
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: err=e; time.sleep(2)
    return {'error':str(err)}
def pull(sub,L=250):
    out=[];skip=0
    while True:
        r=get(f'{W} AND patient.drug.drugcharacterization:1 AND patient.drug.activesubstance.activesubstancename:"{sub}"',L,skip)
        res=r.get('results',[]); out+=res
        if "error" in r: print("ERR",r["error"]); break
        if len(res)<L: break
        skip+=L; time.sleep(0.5)
    return out
for sub in ['CLONIDINE','METHAMPHETAMINE','GUANFACINE']:
    reps=pull(sub); ind=collections.Counter(); n=0
    for r in reps:
        hit=None
        for d in r['patient'].get('drug',[]):
            names=[a.upper() for a in ([d.get('activesubstance',{}).get('activesubstancename','')])]
            if any(sub in x for x in names) and d.get('drugcharacterization')=='1':
                hit=(d.get('drugindication') or 'MISSING'); break
        if hit: n+=1; ind[hit]+=1
    adhd=sum(v for k,v in ind.items() if 'ttention' in k or 'ADHD' in k.upper())
    print(f'\n{sub}: {n} reports with it as a suspect drug; ADHD-indication {adhd} ({adhd/max(n,1)*100:.0f}%)')
    for k,v in ind.most_common(8): print('   ',k,v)
# who are the suspects behind odd ADHD-cohort terms
for pt in ['locked-in syndrome','withdrawal hypertension','brain stem haemorrhage','congenital syphilis','amphetamines positive']:
    r=get(f'{W} AND patient.reaction.reactionmeddrapt:"{pt}" AND patient.drug.activesubstance.activesubstancename:(CLONIDINE OR METHAMPHETAMINE OR AMPHETAMINE OR METHYLPHENIDATE OR GUANFACINE OR ATOMOXETINE OR LISDEXAMFETAMINE OR DEXTROAMPHETAMINE)',100)
    c=collections.Counter()
    for x in r.get('results',[]):
        s={d.get('activesubstance',{}).get('activesubstancename','?') for d in x['patient']['drug'] if d.get('drugcharacterization')=='1'}
        for k in s:
            if any(t in k for t in ['CLONIDINE','AMPHETAMINE','METHYLPHENIDATE','GUANFACINE','ATOMOXETINE','LISDEX']): c[k]+=1
    print(pt, len(r.get('results',[])), dict(c))
# valve: reports vs distinct literature refs / senders
r=get(f'{W} AND patient.reaction.reactionmeddrapt:"cardiac valve disease" AND patient.drug.activesubstance.activesubstancename:"METHYLPHENIDATE"',100)
res=r.get('results',[]); print('\nvalve reports',len(res))
print(' senders',collections.Counter((x.get('companynumb') or '?').split('-')[1] if '-' in (x.get('companynumb') or '') else x.get('companynumb') for x in res).most_common(8))
print(' lit refs',collections.Counter((x.get('primarysource') or {}).get('literaturereference','none')[:60] for x in res).most_common(4))
keys=collections.Counter((x['patient'].get('patientsex'),x['patient'].get('patientonsetage'),x['patient'].get('patientonsetageunit')) for x in res)
print(' distinct sex/age combos',len(keys),' reports with age',sum(1 for x in res if x['patient'].get('patientonsetage')))
print(' top combos',keys.most_common(8))
print(' dup flags',collections.Counter(x.get('duplicate') for x in res))
