"""Rozszerzenie ewaluacji ćw. 3. Uruchom: python etap1/analiza.py (z dowolnego katalogu)."""
import csv, json, sys, statistics, math
from collections import Counter
from itertools import combinations
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sent_bench.metrics import summary, cohen_kappa, wilson, mcnemar
from sent_bench.dataset import SENTIMENTS, EMOTIONS, TAG_LABELS
from sent_bench.latex import _tabular, pct, num, esc
ETAP = Path(__file__).resolve().parent
D = ETAP / 'dane'
RAW = ETAP / 'wyniki'
OUT = ROOT / 'wyniki' / 'rozszerzone'
MODELS = ['bielik','gemini','tabularis','emotagger']
PEOPLE = ['igor','mateusz']
S = list(SENTIMENTS)
E = list(EMOTIONS)
NAMES = dict(zip(MODELS+PEOPLE,['Bielik','Gemini','TabularisAI','Emotagger','Igor','Mateusz']))
SMAP = {'positive':'positive','negative':'negative','neutral':'neutral','very positive':'positive','very negative':'negative','pozytywny':'positive','negatywny':'negative','neutralny':'neutral','mieszany':'undetermined','niejednoznaczny':'undetermined','niestwierdzono':'undetermined'}
EMAP = {'radość':'joy','smutek':'sadness','złość':'anger','strach':'fear','brak emocji':'none','neutral':'none','frustracja':'frustration','wdzięczność':'gratitude','miłość':'love','pogarda':'contempt','wstręt':'disgust','zaskoczenie':'surprise','zaufanie':'trust','ciekawość':'curiosity','inna / niejednoznaczna':'ambiguous'}
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def jsonl(p): return [json.loads(l) for l in p.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter=';'))
def index(rows,key):
    d={r[key]:r for r in rows}
    if len(d)!=len(rows): raise ValueError(f'Duplikaty: {key}')
    return d
def check(a,b,msg):
    if a!=b: raise ValueError(msg)
def normalize(t): return ' '.join(t.split())
def writej(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def writecsv(p,rows):
    if not rows:return
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
def pred(r,task,variant):
    v=r[task]
    if task=='sentiment':return v
    if variant=='mapped' and v=='frustration':return 'anger'
    return v if v in E else ('other' if v is not None else None)
def run():
    ref=index(csvrows(ROOT/'wyniki/zbior_referencyjny.csv'),'id')
    full=index(readj(ETAP/'zbior_pelny.json')['items'],'id'); sub=index(readj(ETAP/'zbior_do_oceny.json')['items'],'id')
    link=index(readj(ETAP/'etykiety_referencyjne.json'),'id')
    check(set(full),set(link),'Niezgodne identyfikatory zbioru i mapowania')
    check(set(ref),{x['original_id'] for x in link.values()},'Niezgodny zbiór referencyjny')
    check(len(full),175,'Oczekiwano 175 tekstów');check(len(sub),50,'Oczekiwano 50 tekstów')
    for i,x in full.items():
        a=link[i];r=ref[a['original_id']]
        check((a['sentiment'],a['emotion']), (r['sentyment'],r['emocja']),f'Etykieta {i}')
        check(normalize(x['text']),normalize(r['tekst']),f'Tekst {i}')
    for i,x in sub.items():check(x['text'],full[i]['text'],f'Podzbiór {i}')
    records={}
    for m in MODELS:
        llm=m in ('bielik','gemini')
        f=ROOT/'wyniki'/m/'klasyfikacja.jsonl' if llm else RAW/('tabularis.jsonl' if m=='tabularis' else 'emotagger_api.jsonl')
        rr=index(jsonl(f),'id');check(set(rr),set(ref) if llm else set(full),f'Niekompletny {m}')
        records[m]={}
        for i,x in full.items():
            r=rr[link[i]['original_id'] if llm else i]
            if not llm:check(x['text'],r['text'],f'Tekst {m} {i}')
            s=r.get('sentiment_native',r.get('sentiment'));e=r.get('emotion_native',r.get('emotion'))
            records[m][i]={'sentiment':SMAP[s] if s is not None else None,'emotion':EMAP.get(e,e),'sentiment_native':s,'emotion_native':e,'seconds':r.get('seconds'),'text_changed':r.get('text_changed')}
    for m in PEOPLE:
        paths=list(D.glob('oceny-cw3-'+m.capitalize()+'-*.csv'));check(len(paths),1,f'Plik {m}')
        rr=index(csvrows(paths[0]),'tekst_id');check(set(rr),set(sub),f'Niekompletny {m}')
        records[m]={}
        for i,r in rr.items():
            check(r['status'],'kompletna',f'Brak oceny {m} {i}');check(normalize(r['tekst']),normalize(sub[i]['text']),f'Tekst {m} {i}')
            records[m][i]={'sentiment':SMAP[r['sentyment']],'emotion':EMAP.get(r['emocja'],r['emocja']),'sentiment_native':r['sentyment'],'emotion_native':r['emocja'],'seconds':None,'text_changed':None}
    OUT.mkdir(parents=True,exist_ok=True);tex=OUT/'latex';tex.mkdir(exist_ok=True)
    results={}; metrics_rows=[]; class_rows=[]; pairs=[]; tags=[]; timing=[]; native=[]; examples=[]; irony=[]; cm=[]; shared=[]
    # Fourth sentiment and other emotion are prediction-only buckets, not reference classes.
    for scope,ids,actors in [('175',list(full),MODELS),('50',list(sub),MODELS+PEOPLE)]:
        results[scope]={}
        for m in actors:
            rr=records[m];results[scope][m]={}
            times=[rr[i]['seconds'] for i in ids if rr[i]['seconds'] is not None]
            if times:
                import numpy as np
                timing.append(dict(scope=scope,system=m,n=len(times),mean_s=statistics.mean(times),median_s=statistics.median(times),p90_s=float(np.percentile(times,90)),min_s=min(times),max_s=max(times),total_s=sum(times)))
            for task,labels,extra in [('sentiment',S,'undetermined'),('emotion',E,'other')]:
                y=[link[i][task] for i in ids]
                for label,n in Counter(rr[i][task+'_native'] for i in ids).items():native.append(dict(scope=scope,system=m,task=task,label=label,n=n))
                for variant in (['strict','mapped'] if task=='emotion' else ['mapped']):
                    p=[pred(rr[i],task,variant) for i in ids]; all_labels=labels+[extra]
                    q=summary(y,p,all_labels);q['labels']=all_labels;q['columns']=all_labels+['brak'];q['accuracy_ci']=wilson(sum(a==b for a,b in zip(y,p)),len(y));q['outside_reference']=sum(x==extra for x in p)
                    results[scope][m][task+'_'+variant]=q
                    metrics_rows.append(dict(scope=scope,system=m,task=task,variant=variant,n=len(ids),**{k:q[k] for k in ['accuracy','macro_precision','macro_recall','macro_f1','weighted_f1','kappa','outside_reference','missing']}))
                    for c,v in q['per_class'].items():class_rows.append(dict(scope=scope,system=m,task=task,variant=variant,label=c,**v))
                    for j,a in enumerate(all_labels):
                        for k,b in enumerate(q['columns']):cm.append(dict(scope=scope,system=m,task=task,variant=variant,reference=a,prediction=b,n=q['confusion'][j][k]))
                    for tag in TAG_LABELS:
                        ix=[j for j,i in enumerate(ids) if ref[link[i]['original_id']][tag]=='1'];n=len(ix);hits=sum(y[j]==p[j] for j in ix)
                        tags.append(dict(scope=scope,system=m,task=task,variant=variant,tag=tag,n=n,correct=hits,accuracy=hits/n if n else None))
                    if task=='emotion':
                        # Auxiliary comparison on shared reference emotions; no forced re-ranking.
                        ix=[j for j,a in enumerate(y) if a in {'joy','sadness','anger','fear'}]; yy=[y[j] for j in ix];pp=[p[j] for j in ix];z=summary(yy,pp,all_labels)
                        results[scope][m]['emotion_shared_'+variant]=z
                        shared.append(dict(scope=scope,system=m,variant=variant,n=len(yy),**{k:z[k] for k in ['accuracy','macro_precision','macro_recall','macro_f1','kappa']}))
            ii=[i for i in ids if link[i]['emotion']=='irony']
            irony.append(dict(scope=scope,system=m,n=len(ii),emotion_correct=sum(rr[i]['emotion']=='irony' for i in ii),sentiment_correct=sum(rr[i]['sentiment']==link[i]['sentiment'] for i in ii),predicted_emotions=dict(Counter(rr[i]['emotion'] for i in ii))))
        for a,b in combinations(actors,2):
            for task in ('sentiment','emotion'):
                for variant in ('native','strict','mapped') if task=='emotion' else ('native','mapped'):
                    # Native uses canonical language aliases but keeps distinct categories, including human mixed vs ambiguous.
                    def val(m,i):
                        r=records[m][i]
                        if variant=='native':
                            if task=='emotion':return r['emotion']
                            return {'pozytywny':'positive','negatywny':'negative','neutralny':'neutral'}.get(r['sentiment_native'],r['sentiment_native'])
                        return pred(r,task,variant)
                    aa=[val(a,i) for i in ids];bb=[val(b,i) for i in ids]; yy=[link[i][task] for i in ids]
                    pairs.append(dict(scope=scope,a=a,b=b,task=task,variant=variant,n=len(ids),agreement=sum(x==y for x,y in zip(aa,bb))/len(ids),kappa=cohen_kappa(aa,bb),**mcnemar([x==y for x,y in zip(aa,yy)],[x==y for x,y in zip(bb,yy)])))
    for i,x in full.items():
        row=dict(id=i,original_id=link[i]['original_id'],text=x['text'],reference_sentiment=link[i]['sentiment'],reference_emotion=link[i]['emotion'],subset50=i in sub)
        for m in MODELS+PEOPLE:
            r=records[m].get(i)
            for k in ['sentiment_native','emotion_native','sentiment','emotion','seconds','text_changed']:row[m+'_'+k]=r.get(k) if r else None
            row[m+'_emotion_mapped']=pred(r,'emotion','mapped') if r else None
        examples.append(row)
    for name,rows in [('metryki',metrics_rows),('klasy',class_rows),('macierze',cm),('zgodnosc',pairs),('cechy',tags),('czas',timing),('etykiety_natywne',native),('porownanie',examples),('emocje_wspolne',shared),('ironia',[{**r,'predicted_emotions':json.dumps(r['predicted_emotions'],ensure_ascii=False)} for r in irony])]:writecsv(OUT/(name+'.csv'),rows)
    writej(OUT/'podsumowanie.json',dict(results=results,agreement=pairs,timing=timing,irony=irony))
    # Separate macros avoid overwriting the original two-model report; compatible PGFPlots numeric values.
    macros=['% Generated by etap1/analiza.py',r'\providecommand{\nowywynik}[3]{\csname nowy/#1/#2/#3\endcsname}']
    for scope,systems in results.items():
        for m,rr in systems.items():
            for task,q in rr.items():
                for key in ('accuracy','macro_f1','macro_precision','macro_recall','kappa'):
                    v=q[key]
                    if v is not None:macros.append(rf'\expandafter\def\csname nowy/{scope}/{m}/{task}_{key}\endcsname{{{v*(1 if key=="kappa" else 100):.4f}}}')
                for c,z in q['per_class'].items():
                    for key in ('precision','recall','f1'):
                        v=z[key]
                        if v is not None:macros.append(rf'\expandafter\def\csname nowy/{scope}/{m}/{task}_{c}_{key}\endcsname{{{100*v:.4f}}}')
            for t in timing:
                if t['scope']==scope and t['system']==m:
                    for key in ('mean_s','median_s','p90_s'):macros.append(rf'\expandafter\def\csname nowy/{scope}/{m}/{key}\endcsname{{{t[key]:.6f}}}')
        actors=list(systems)
        rows=[]
        for task,title in [('sentiment_mapped','Sentyment'),('emotion_strict','Emocje ścisłe'),('emotion_mapped','Emocje mapowane')]:
            for k,l in [('accuracy','Accuracy'),('macro_precision','Precision'),('macro_recall','Recall'),('macro_f1','F1')]:rows.append([title+' / '+l]+[pct(systems[m][task][k]) for m in actors])
        (tex/f'tab_wyniki_{scope}.tex').write_text(_tabular('l'+'r'*len(actors),['Miara']+[NAMES[m] for m in actors],rows),encoding='utf-8')
    # Makra cech tekstu, ironii i zgodności: wartości bez znaku %, do wykresów PGFPlots.
    for t in tags:
        if t['accuracy'] is not None:
            macros.append(rf"\expandafter\def\csname nowy/{t['scope']}/{t['system']}/tag_{t['tag']}_{t['task']}_{t['variant']}\endcsname{{{100*t['accuracy']:.4f}}}")
    for t in irony:
        for k in ('n','emotion_correct','sentiment_correct'):
            macros.append(rf"\expandafter\def\csname nowy/{t['scope']}/{t['system']}/irony_{k}\endcsname{{{t[k]}}}")
    for t in pairs:
        for k in ('agreement','kappa'):
            v=t[k]
            if v is not None:
                for a,b in [(t['a'],t['b']),(t['b'],t['a'])]:
                    macros.append(rf"\expandafter\def\csname nowy/{t['scope']}/{a}/{b}_{t['task']}_{t['variant']}_{k}\endcsname{{{v*(100 if k=='agreement' else 1):.4f}}}")
    pl={'positive':'poz.','negative':'neg.','neutral':'neutr.','undetermined':'niestw.','joy':'radość','sadness':'smutek','anger':'złość','fear':'strach','irony':'ironia','none':'brak emocji','other':'inna','brak':'b. odp.'}
    for scope,systems in results.items():
        actors=list(systems)
        for m,rr in systems.items():
            for task in ('sentiment_mapped','emotion_strict','emotion_mapped'):
                q=rr[task]; cols=q['columns']; labels=q['labels']
                rows=[]
                for j,a in enumerate(labels):
                    if q['per_class'][a]['support']:
                        rows.append([pl[a]]+q['confusion'][j]+[sum(q['confusion'][j])])
                (tex/f'tab_cm_{scope}_{m}_{task}.tex').write_text(_tabular('l'+'r'*(len(cols)+1),[r'ref. $\downarrow$']+[pl[b] for b in cols]+['razem'],rows),encoding='utf-8')
        for task in ('sentiment_mapped','emotion_strict','emotion_mapped'):
            q0=systems[actors[0]][task]
            for metric in ('precision','recall','f1'):
                rows=[[pl[c],q0['per_class'][c]['support']]+[pct(systems[m][task]['per_class'][c][metric]) for m in actors] for c in q0['labels'] if q0['per_class'][c]['support']]
                (tex/f'tab_{scope}_{task}_{metric}.tex').write_text(_tabular('lr'+'r'*len(actors),['Klasa','$n$']+[NAMES[m] for m in actors],rows),encoding='utf-8')
        for task,variant in [('sentiment','mapped'),('emotion','native'),('emotion','mapped')]:
            pp={(p['a'],p['b']):p['agreement'] for p in pairs if p['scope']==scope and p['task']==task and p['variant']==variant}
            rows=[[NAMES[a]]+[pct(1 if a==b else pp.get((a,b),pp.get((b,a)))) for b in actors] for a in actors]
            (tex/f'tab_zgodnosc_{scope}_{task}_{variant}.tex').write_text(_tabular('l'+'r'*len(actors),['']+[NAMES[m] for m in actors],rows),encoding='utf-8')
    (tex/'makra_rozszerzone.tex').write_text('\n'.join(macros)+'\n',encoding='utf-8')
    for row in metrics_rows:print(row['scope'],row['system'],row['task'],row['variant'],f"ACC={row['accuracy']:.3f} F1={row['macro_f1']:.3f}")
if __name__=='__main__':run()
