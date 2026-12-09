"""Sequential CLARIN-PL benchmark; preserves browser results separately."""
import argparse
import json
import math
import time
from email.utils import parsedate_to_datetime
from requests.exceptions import HTTPError
from pathlib import Path
from time import perf_counter
from datetime import datetime, timezone
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent
S = ('positive', 'negative', 'neutral')
E = ('joy', 'trust', 'anticipation', 'surprise', 'fear', 'sadness', 'disgust', 'anger')

def parse_result(item, downloaded, seconds):
    if isinstance(downloaded, bytes):
        downloaded = downloaded.decode('utf-8-sig')
    raw = [json.loads(line) for line in downloaded.splitlines() if line.strip()]
    chunks = [chunk for record in raw for chunk in record['data']]
    if len(chunks) != 1:
        raise ValueError(f'Expected one chunk, got {len(chunks)}')
    chunk = chunks[0]
    scores = chunk['emotions']
    def extract(keys):
        result = {k: float(scores[k]) for k in keys}
        if any(not math.isfinite(v) or not 0 <= v <= 1 for v in result.values()):
            raise ValueError('Invalid score')
        return result
    s, e = extract(S), extract(E)
    returned = chunk['text']
    return dict(id=item['id'], text=item['text'], text_returned=returned,
                text_changed=returned.strip() != item['text'].strip(),
                sentiment=max(s,key=s.get), sentiment_native=max(s,key=s.get),
                emotion_native=max(e,key=e.get), sentiment_scores=s, emotion_scores=e,
                seconds=seconds, emotions_threshold_05=[k for k,v in e.items() if v>=0.5], raw=raw)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit',type=int)
    p.add_argument('--pause', type=float, default=3.0)
    a = p.parse_args()
    if a.pause < 0: p.error('--pause must be nonnegative')
    if a.limit is not None and a.limit < 1:
        p.error('--limit must be positive')
    dataset = json.loads((ROOT/'zbior_pelny.json').read_text(encoding='utf-8-sig'))
    items = dataset['items']
    out = ROOT/'wyniki'; out.mkdir(exist_ok=True)
    target = out/'emotagger_api.jsonl'
    meta = out/'emotagger_api.meta.json'
    existing = {}
    if target.exists():
        for line in target.read_text(encoding='utf-8').splitlines():
            r = json.loads(line); key = r['id']
            if key in existing or not any(i['id']==key and i['text']==r['text'] for i in items):
                raise ValueError('Duplicate or mismatched saved record')
            existing[key]=r
    from lpmn_client_biz import Connection, IOType, download, Task
    connection = Connection(config_file=str(ROOT/'config.yml'))
    if not meta.exists():
        meta.write_text(json.dumps(dict(dataset_id=dataset['id'], pipeline=['any2txt','emotagger'], mode='text (default)', library_version=version('lpmn-client-biz'), started=datetime.now(timezone.utc).isoformat(), timing='Task.run plus download; includes network and queue; excludes connection and parsing', warmup='none in this script; separate successful pilot already performed'), indent=2),encoding='utf-8')
    old_meta = json.loads(meta.read_text(encoding='utf-8'))
    if old_meta['library_version'] != version('lpmn-client-biz') or old_meta['pipeline'] != ['any2txt','emotagger']:
        raise ValueError('Library version or pipeline changed')
    todo = [item for item in items if item['id'] not in existing][:a.limit]
    for i,item in enumerate(todo,1):
        for attempt in range(6):
            task = Task(['any2txt','emotagger'],connection)
            start = perf_counter()
            try:
                output = task.run(item['text'],IOType.TEXT,verbose=True)
                downloaded = download(connection,output,IOType.TEXT)
                elapsed = perf_counter()-start
                break
            except HTTPError as exc:
                if exc.response is None or exc.response.status_code != 429 or attempt == 5:
                    raise
                header = exc.response.headers.get('Retry-After')
                delay = min(300, 30 * 2**attempt)
                if header:
                    try: delay = max(delay, float(header))
                    except ValueError:
                        try: delay = max(delay, (parsedate_to_datetime(header)-datetime.now(timezone.utc)).total_seconds())
                        except (ValueError, TypeError): pass
                print(f'HTTP 429: przerwa {delay:.0f} s',flush=True)
                time.sleep(delay)
        r = parse_result(item,downloaded,elapsed)
        with target.open('a',encoding='utf-8') as f:
            f.write(json.dumps(r,ensure_ascii=False)+'\n')
        print(f"{i}/{len(todo)}: {r['sentiment']} / {r['emotion_native']} / {elapsed:.3f} s",flush=True)
        if i < len(todo): time.sleep(a.pause)
    print(f'Saved: {target.name}')

if __name__=='__main__':
    main()
