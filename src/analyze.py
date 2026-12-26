"""Validate complete results and show operation summaries from raw data."""
import argparse,csv,json
from pathlib import Path
from benchmark import summarize, catalogue

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('directory',type=Path); a=p.parse_args()
    meta=json.loads((a.directory/'metadata.json').read_text()); assert meta['status']=='complete','Incomplete run'
    with (a.directory/'raw.csv').open() as f: rows=list(csv.DictReader(f))
    summary=summarize(rows)
    with (a.directory/'summary.csv').open() as f: saved=list(csv.DictReader(f))
    assert [{k:str(v) for k,v in r.items()} for r in summary]==saved,'Summary mismatch'
    assert len(rows)==len(meta['algorithms'])*meta['rounds']*3,'Unexpected row count'
    assert len({(r['algorithm'],r['operation'],r['trial']) for r in rows})==len(rows),'Duplicate trial'
    assert all(int(r['output_bytes'])==int(catalogue()[r['algorithm']]['output_bytes']) for r in rows),'Unexpected output length'
    print(meta['openssl'], '|',meta['cpu']); print('CLI wall-clock; not core algorithm timing')
    for r in summary: print(f"{r['algorithm']:24s} {r['operation']:12s} n={r['n']:3d} median={r['median_ms']:9.3f} ms p95={r['p95_ms']:9.3f} ms")
if __name__=='__main__': main()
