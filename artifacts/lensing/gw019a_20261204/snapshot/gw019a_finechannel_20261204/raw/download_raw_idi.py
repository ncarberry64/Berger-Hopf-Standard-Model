"""Public GW019A FITS-IDI retrieval, bounded two streams, resumable, verified.

Original archive from the earlier diagnostic is read-only and is not needed.
File names become final only after published MD5 and expected byte checks pass.
"""
from pathlib import Path
from datetime import datetime, timezone
import concurrent.futures,hashlib,json,threading,time,requests,sys
HERE=Path(__file__).resolve().parent
BASE='https://archive.jive.nl/exp/GW019A_080607/fits/'
INDEX='https://archive.jive.nl/scripts/showfits.php?exp=GW019A_080607'
EXPECTED={i:1937816640 for i in range(1,19)}
EXPECTED.update({5:158679360,13:1523280960,18:65790720})
LOCK=threading.Lock()
def utc():return datetime.now(timezone.utc).isoformat()
def log(event):
    event={'utc':utc(),**event}
    with LOCK:
        with (HERE/'DOWNLOAD_LOG.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(event)+'\n')
        print(json.dumps(event),flush=True)
def writejson(path,data):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');tmp.replace(path)
def hashes(path):
    md5=hashlib.md5();sha=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):md5.update(b);sha.update(b)
    return md5.hexdigest(),sha.hexdigest()
def retrieve(i,published):
    name=f'gw019a_1_1.IDI{i}';url=BASE+name;final=HERE/name;part=HERE/(name+'.part')
    receipt=HERE/(name+'.receipt.json');progress=HERE/(name+'.progress.json')
    want=EXPECTED[i];records=[];start=time.time()
    if final.exists():
        md5,sha=hashes(final)
        if final.stat().st_size==want and md5==published[name]:
            log({'event':'already_verified','file':name,'bytes':want,'sha256':sha})
            return json.loads(receipt.read_text()) if receipt.exists() else {'file':name,'bytes':want,'md5':md5,'sha256':sha,'published_md5_match':True}
        raise RuntimeError(f'Existing final file fails published checksum: {name}')
    session=requests.Session()
    for attempt in range(1,7):
        offset=part.stat().st_size if part.exists() else 0
        try:
            if offset>want:raise RuntimeError(f'Partial exceeds expected size: {name}')
            if offset<want:
                headers={'Accept-Encoding':'identity','User-Agent':'BHSM-research-public-archive-retrieval/1.0'}
                if offset:headers['Range']=f'bytes={offset}-'
                with session.get(url,headers=headers,stream=True,timeout=(30,60)) as r:
                    r.raise_for_status()
                    if offset and r.status_code==206:
                        if not r.headers.get('Content-Range','').startswith(f'bytes {offset}-'):raise RuntimeError('Range response starts at wrong offset')
                        mode='ab'
                    elif r.status_code==200:
                        if offset:log({'event':'range_ignored_restart','file':name,'partial_bytes':offset})
                        offset=0;mode='wb'
                    else:raise RuntimeError(f'Unexpected status {r.status_code}')
                    record={'attempt':attempt,'requested_offset':offset,'status':r.status_code,'final_url':r.url,'headers':dict(r.headers),'utc':utc()}
                    records.append(record);writejson(HERE/(name+'.http.json'),records)
                    log({'event':'stream_started','file':name,'offset':offset,'expected_bytes':want,'http_status':r.status_code})
                    written=offset;last=time.time()
                    with part.open(mode) as f:
                        for chunk in r.iter_content(chunk_size=2*1024*1024):
                            if not chunk:continue
                            f.write(chunk);written+=len(chunk)
                            if written>want:raise RuntimeError('Server data exceeds published file size')
                            if time.time()-last>=30:
                                f.flush();status={'file':name,'bytes':written,'expected_bytes':want,'fraction':written/want,'elapsed_seconds':time.time()-start,'utc':utc()}
                                writejson(progress,status);log({'event':'progress',**status});last=time.time()
                if part.stat().st_size!=want:raise RuntimeError(f'Incomplete response {part.stat().st_size}/{want}')
            md5,sha=hashes(part)
            if md5!=published[name]:
                bad=HERE/(name+'.checksum_mismatch_'+str(int(time.time())));part.replace(bad)
                raise RuntimeError(f'Published MD5 mismatch, preserved at {bad.name}')
            part.replace(final)
            result={'file':name,'url':url,'retrieved_utc':utc(),'bytes':want,'published_md5':published[name],
                    'md5':md5,'published_md5_match':True,'sha256':sha,'http_attempts':records,'elapsed_seconds':time.time()-start}
            writejson(receipt,result);writejson(progress,{'file':name,'bytes':want,'expected_bytes':want,'fraction':1.,'verified':True,'utc':utc()})
            log({'event':'verified','file':name,'bytes':want,'sha256':sha,'elapsed_seconds':time.time()-start})
            return result
        except Exception as exc:
            log({'event':'retry_or_failure','file':name,'attempt':attempt,'error':str(exc),'partial_bytes':part.stat().st_size if part.exists() else 0})
            if attempt==6:raise
            time.sleep(min(attempt*2,10))
    raise RuntimeError('Unreachable')
def main():
    started=time.time();HERE.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for url,name in [(INDEX,'SOURCE_INDEX.html'),(BASE+'gw019a.checksum','gw019a.checksum')]:
        r=requests.get(url,timeout=(30,60));r.raise_for_status();(HERE/name).write_bytes(r.content)
        receipts.append({'url':url,'final_url':r.url,'status':r.status_code,'headers':dict(r.headers),'local_file':name,'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest(),'utc':utc()})
    writejson(HERE/'SOURCE_RECEIPTS.json',receipts)
    published={line.split()[1]:line.split()[0] for line in (HERE/'gw019a.checksum').read_text().splitlines() if line.strip()}
    assert len(published)==18
    log({'event':'batch_started','files':18,'total_expected_bytes':sum(EXPECTED.values()),'concurrency':2})
    order=[18,5]+[i for i in range(1,19) if i not in [18,5]]
    outcomes=[];failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs={pool.submit(retrieve,i,published):i for i in order}
        for job in concurrent.futures.as_completed(jobs):
            try:outcomes.append(job.result())
            except Exception as exc:failures.append({'file':f'gw019a_1_1.IDI{jobs[job]}','error':str(exc)})
            writejson(HERE/'DOWNLOAD_MANIFEST.json',{'expected_files':18,'expected_bytes':sum(EXPECTED.values()),'completed':outcomes,'failures':failures,'elapsed_seconds':time.time()-started,'utc':utc()})
    log({'event':'batch_complete','verified_files':len(outcomes),'failures':failures,'elapsed_seconds':time.time()-started})
    return bool(failures)
if __name__=='__main__':sys.exit(main())
