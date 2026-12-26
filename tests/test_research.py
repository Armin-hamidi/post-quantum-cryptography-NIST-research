import sys,unittest,csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from benchmark import catalogue, summarize, flip
from learn import budget,toy_lwe
class ResearchTests(unittest.TestCase):
    def test_catalogue(self):
        c=catalogue(); self.assertEqual(len(c),20); self.assertEqual(c['ML-DSA-44']['nist_category'],'2'); self.assertEqual(c['ML-KEM-768']['output_bytes'],'1088'); self.assertEqual(c['SLH-DSA-SHAKE-256f']['output_bytes'],'49856')
    def test_stats(self):
        r=summarize([dict(algorithm='a',operation='o',elapsed_ms=x) for x in [9,1,3,7,5]])[0]; self.assertEqual(r['median_ms'],5); self.assertEqual(r['p95_ms'],9)
    def test_toy(self): self.assertEqual(toy_lwe()[2][0],(3,7))
    def test_budget(self):
        self.assertEqual(budget(2272,1200),2); self.assertEqual(budget(1200,1200),1); self.assertEqual(budget(0,1200),0)
        with self.assertRaises(ValueError): budget(3,0)
    def test_flip(self): self.assertEqual(flip(flip(b'hello')),b'hello')
    def test_reference(self):
        d=ROOT/'results/reference'; meta=json.loads((d/'metadata.json').read_text()); self.assertEqual(meta['status'],'complete')
        with (d/'raw.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),len(meta['algorithms'])*meta['rounds']*3)
        with (d/'checks.csv').open() as f: checks=list(csv.DictReader(f))
        self.assertEqual(len(checks),len(meta['algorithms'])); self.assertTrue(all(x['roundtrip']==x['negative']=='pass' for x in checks))
if __name__=='__main__': unittest.main()
