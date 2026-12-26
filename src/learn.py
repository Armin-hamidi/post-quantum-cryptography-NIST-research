"""Tiny, deliberately insecure LWE illustration and byte budget calculator."""
import argparse
from benchmark import catalogue

def toy_lwe():
    q=17; secret=7; a=[3,5,8,11]; noise=[1,-1,0,1]
    b=[(x*secret+e)%q for x,e in zip(a,noise)]
    def centered(x): return (x+q//2)%q-q//2
    scores=sorted((sum(centered(y-x*s)**2 for x,y in zip(a,b)),s) for s in range(q))
    return a,b,scores

def budget(n, payload):
    if n<0 or payload<=0: raise ValueError('nonnegative bytes and positive payload required')
    return (n+payload-1)//payload

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--payload',type=int,default=1200); a=p.parse_args()
    if a.payload<=0: p.error('payload must be positive')
    x,y,s=toy_lwe(); print('Toy LWE (not secure): a =',x,'b =',y,'best score, secret =',s[0]); print('\nHypothetical payload chunks (not real network packets):')
    for r in catalogue().values():
        if r['public_bytes']: print(f"{r['algorithm']:24s} {budget(int(r['public_bytes'])+int(r['output_bytes']),a.payload):3d} chunks for public key + output")
if __name__=='__main__': main()
