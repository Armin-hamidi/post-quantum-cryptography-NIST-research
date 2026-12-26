"""OpenSSL 3.5+ CLI lab. Temporary test keys only; exports no secrets."""
import argparse,csv,datetime,hmac,json,math,os,platform,statistics,subprocess,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def catalogue():
    with (ROOT/'data/parameters.csv').open() as f: return {r['algorithm']:r for r in csv.DictReader(f)}
def run(exe,args,cwd=None,negative=False):
    start=time.perf_counter_ns()
    p=subprocess.run([exe,*args],cwd=cwd,capture_output=True,timeout=120)
    ms=(time.perf_counter_ns()-start)/1e6
    if negative:
        if p.returncode!=1 or b'verification failure' not in (p.stdout+p.stderr).lower(): raise RuntimeError(f'Expected verification failure: {p.stdout!r} {p.stderr!r}')
    elif p.returncode: raise RuntimeError(p.stderr.decode(errors='replace'))
    return ms
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def flip(b): return bytes([b[0]^1])+b[1:]
def trial(exe,alg,spec,work,negative=False):
    t={}
    def op(name,*args): t[name]=run(exe,args,work)
    def read(name): return (work/name).read_bytes()
    def write(name,b): (work/name).write_bytes(b)
    keygen=['genpkey','-algorithm',alg,'-out','key.pem']
    if alg=='RSA': keygen+=['-pkeyopt','rsa_keygen_bits:3072']
    op('keygen',*keygen)
    run(exe,['pkey','-in','key.pem','-pubout','-out','pub.pem'],work)
    if spec['primitive']=='KEM':
        op('encapsulate','pkeyutl','-encap','-pubin','-inkey','pub.pem','-out','ct.bin','-secret','a.bin')
        op('decapsulate','pkeyutl','-decap','-inkey','key.pem','-in','ct.bin','-secret','b.bin')
        a,b=read('a.bin'),read('b.bin')
        require(len(a)==32 and hmac.compare_digest(a,b),'Shared secret mismatch')
        output=len(read('ct.bin'))
        if negative:
            write('bad.bin',flip(read('ct.bin')))
            run(exe,['pkeyutl','-decap','-inkey','key.pem','-in','bad.bin','-secret','badsecret.bin'],work)
            require(len(read('badsecret.bin'))==32 and not hmac.compare_digest(a,read('badsecret.bin')),'Implicit rejection check failed')
    else:
        write('msg.bin',b'PQC research lab: firmware release version 1.0.')
        extra=['-digest','sha256','-pkeyopt','rsa_padding_mode:pss','-pkeyopt','rsa_pss_saltlen:digest'] if alg=='RSA' else []
        op('sign','pkeyutl','-sign','-rawin','-inkey','key.pem','-in','msg.bin','-out','sig.bin',*extra)
        verify=['pkeyutl','-verify','-rawin','-pubin','-inkey','pub.pem','-in','msg.bin','-sigfile','sig.bin',*extra]
        op('verify',*verify)
        output=len(read('sig.bin'))
        if negative:
            original=read('msg.bin'); write('msg.bin',flip(original)); run(exe,verify,work,negative=True)
            write('msg.bin',original); write('sig.bin',flip(read('sig.bin'))); run(exe,verify,work,negative=True)
    require(output==int(spec['output_bytes']),'Output length mismatch')
    return t,output
def summarize(rows):
    groups={}
    for r in rows: groups.setdefault((r['algorithm'],r['operation']),[]).append(float(r['elapsed_ms']))
    return [dict(algorithm=a,operation=o,n=len(v),median_ms=round(statistics.median(v),6),p95_ms=round(sorted(v)[math.ceil(.95*len(v))-1],6),min_ms=round(min(v),6),max_ms=round(max(v),6)) for (a,o),v in groups.items()]
def csv_write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--openssl',default=os.environ.get('OPENSSL','openssl')); p.add_argument('--rounds',type=int,default=5)
    p.add_argument('--algorithms',nargs='+',choices=list(catalogue()),default=list(catalogue())); p.add_argument('--out',type=Path,default=ROOT/'results'/'local')
    a=p.parse_args()
    if not 1<=a.rounds<=1000 or len(set(a.algorithms))!=len(a.algorithms): p.error('Use 1..1000 rounds and unique algorithms')
    a.out.mkdir(parents=True,exist_ok=False)
    version=subprocess.check_output([a.openssl,'version'],text=True).strip(); cpu=platform.processor()
    if Path('/proc/cpuinfo').exists(): cpu=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),cpu)
    meta=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),openssl=version,python=platform.python_version(),platform=platform.platform(),cpu=cpu,rounds=a.rounds,warmups=1,algorithms=a.algorithms,method='CLI wall-clock including startup and file I/O; fresh key per trial; sequential; negative checks in warmup',status='running')
    (a.out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n'); rows=[]; checks=[]
    for alg in a.algorithms:
        spec=catalogue()[alg]
        with tempfile.TemporaryDirectory(prefix='pqc-lab-') as d:
            work=Path(d); trial(a.openssl,alg,spec,work,negative=True); checks.append(dict(algorithm=alg,roundtrip='pass',negative='pass'))
            for i in range(1,a.rounds+1):
                times,size=trial(a.openssl,alg,spec,work)
                for name,ms in times.items(): rows.append(dict(algorithm=alg,trial=i,operation=name,elapsed_ms=round(ms,6),output_bytes=size))
        print(alg,'OK',flush=True)
    csv_write(a.out/'raw.csv',rows); csv_write(a.out/'summary.csv',summarize(rows)); csv_write(a.out/'checks.csv',checks)
    meta['status']='complete'; (a.out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__': main()
