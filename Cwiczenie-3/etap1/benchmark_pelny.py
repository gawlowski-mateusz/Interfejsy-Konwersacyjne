"""Etap 1: niezależny benchmark dedykowanych klasyfikatorów, bez etykiet na wejściu."""
import argparse, json, math, time, zipfile, platform
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
SENT = {'positive','negative','neutral'}
EMO = {'joy','trust','anticipation','surprise','fear','sadness','disgust','anger'}
TAB_EMO = {'anger','contempt','disgust','fear','frustration','gratitude','joy','love','neutral','sadness','surprise'}
TAB_SENT = {'very negative','negative','neutral','positive','very positive'}

def norm(x): return str(x).strip().lower().replace('_',' ')
def scores(raw, expected):
    out = {norm(k): float(v) for k,v in raw.items()}
    if set(out) != expected or any(not math.isfinite(v) or not 0 <= v <= 1 for v in out.values()):
        raise ValueError(f'Niepoprawne etykiety lub wartości: {out}')
    return out

def record(item, s, e, seconds=None, raw=None):
    best = max(s, key=s.get)
    return {'id':item['id'],'text':item['text'],'sentiment':best.replace('very ',''),
            'sentiment_native':best,'emotion_native':max(e,key=e.get),
            'sentiment_scores':s,'emotion_scores':e,'seconds':seconds,'raw':raw}

def tabularis(items, out, limit):
    import torch, transformers
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    models = []
    start = time.perf_counter()
    for name, expected, length in [('multilingual-sentiment-analysis',TAB_SENT,512),('multilingual-emotion-classification',TAB_EMO,192)]:
        repo = 'tabularisai/'+name
        revision = {'multilingual-sentiment-analysis':'eea032081f8d247b4303ef3565e7cec1b6f201c9','multilingual-emotion-classification':'b70346f3d6015955e4ae7fdd345358f0811190a7'}[name]
        tok = AutoTokenizer.from_pretrained(repo, revision=revision)
        model = AutoModelForSequenceClassification.from_pretrained(repo, revision=revision).to(device).eval()
        labels = {int(k):norm(v) for k,v in model.config.id2label.items()}
        if set(labels.values()) != expected: raise ValueError(f'{repo}: nieznane etykiety {labels}')
        models.append((repo,tok,model,labels,length))
    load_s = time.perf_counter()-start
    def predict(text):
        result=[]
        with torch.inference_mode():
            for i,(_,tok,model,labels,length) in enumerate(models):
                inputs=tok(text,return_tensors='pt',truncation=True,max_length=length).to(device)
                logits=model(**inputs).logits[0]
                vals=(torch.softmax(logits,dim=-1) if i==0 else torch.sigmoid(logits)).cpu().tolist()
                result.append(scores({labels[j]:v for j,v in enumerate(vals)}, TAB_SENT if i==0 else TAB_EMO))
        return result
    start=time.perf_counter(); predict('Dzień dobry, chciałbym zapytać o status zamówienia.'); warm=time.perf_counter()-start
    meta={'device':device,'platform':platform.platform(),'torch':torch.__version__,'transformers':transformers.__version__, 'load_s':load_s,'warmup_s':warm,'models':[{'id':r,'revision':getattr(m.config,'_commit_hash',None),'max_length':l} for r,t,m,d,l in models], 'started':datetime.now(timezone.utc).isoformat()}
    path=out/'tabularis.jsonl'; mp=out/'tabularis.meta.json'
    if path.exists() and not mp.exists(): raise ValueError('Brak metadanych wcześniejszego przebiegu')
    if mp.exists():
        old=json.loads(mp.read_text(encoding='utf-8'))
        for k in ('device','platform','torch','transformers','models'):
            if old[k]!=meta[k]: raise ValueError('Zmienione środowisko lub wersja modelu; użyj nowego --out')
    else: mp.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    done={r['id']:r['text'] for r in read_jsonl(path)} if path.exists() else {}
    if any(x['id'] in done and done[x['id']]!=x['text'] for x in items): raise ValueError('Zmieniony tekst w zbiorze')
    todo=[x for x in items if x['id'] not in done][:limit]
    with path.open('a',encoding='utf-8') as f:
        for i,item in enumerate(todo,1):
            start=time.perf_counter(); s,e=predict(item['text']); elapsed=time.perf_counter()-start
            r=record(item,s,e,elapsed); r['emotions_threshold_05']=[k for k,v in e.items() if v>=.5]
            f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush()
            print(f'{i}/{len(todo)} {item["id"]}: {r["sentiment_native"]}/{r["emotion_native"]} {elapsed:.3f}s',flush=True)

def read_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8-sig').splitlines() if x.strip()]

def export_zip(items,out):
    with zipfile.ZipFile(out/'emotagger_wejscie.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in items: z.writestr(x['id']+'.txt',x['text'])

def import_emo(items,out,source):
    import openpyxl
    wb=openpyxl.load_workbook(source,read_only=True,data_only=True)
    rows=[]
    for ws in wb:
        it=iter(ws.values); header=next(it,()); keys=[norm(k) for k in header]
        if not {'filename','text'} | SENT | EMO <= set(keys): continue
        rows.extend(dict(zip(keys,r)) for r in it if any(v is not None for v in r))
    lookup={x['id']:x for x in items}; records={}
    for r in rows:
        ident=Path(str(r['filename']).replace('\\','/')).stem
        if ident not in lookup: raise ValueError(f'Nieznany plik: {ident}')
        if ident in records: raise ValueError(f'Wielokrotne fragmenty: {ident}; wymagany tryb text')
        item=lookup[ident]
        if str(r['text']).strip().replace('\r\n','\n') != item['text'].strip().replace('\r\n','\n'): raise ValueError(f'Niezgodna treść: {ident}')
        records[ident]=record(item,scores({k:r[k] for k in SENT},SENT),scores({k:r[k] for k in EMO},EMO),raw=r)
    if set(records)!=set(lookup): raise ValueError(f'Brak wyników: {sorted(set(lookup)-set(records))}')
    (out/'emotagger.jsonl').write_text(''.join(json.dumps(records[x['id']],ensure_ascii=False,default=str)+'\n' for x in items),encoding='utf-8')
    print(f'Zaimportowano {len(records)} wyników; brak indywidualnych czasów API.')

def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['tabularis','export-emotagger','import-emotagger']); p.add_argument('--dataset',type=Path,default=ROOT/'zbior_pelny.json'); p.add_argument('--out',type=Path,default=ROOT/'wyniki'); p.add_argument('--limit',type=int); p.add_argument('--xlsx',type=Path); a=p.parse_args()
    items=json.loads(a.dataset.read_text(encoding='utf-8-sig'))['items']; assert len({x['id'] for x in items})==len(items)
    if a.limit is not None and a.limit<1: p.error('--limit musi być dodatni')
    a.out.mkdir(parents=True,exist_ok=True)
    if a.action=='tabularis': tabularis(items,a.out,a.limit)
    elif a.action=='export-emotagger': export_zip(items[:a.limit],a.out)
    else:
        if not a.xlsx: p.error('Podaj --xlsx')
        import_emo(items[:a.limit],a.out,a.xlsx)
if __name__=='__main__': main()
