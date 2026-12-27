#!/usr/bin/env python3
"""Write count-table full allocations with no cost/order restrictions.

Skip only allocations that cannot be EFX for any strictly positive costs:
an elementary componentwise domination gives a universally violated inequality.
Omitting allocations is always safe for a universal cover certificate.
"""
import itertools
import sys
import time
import importlib.util

spec=importlib.util.spec_from_file_location('cover','check-cover.py')
cover=importlib.util.module_from_spec(spec)
spec.loader.exec_module(cover)

def compositions(m):
    for a in range(m+1):
        for b in range(m-a+1):
            for c in range(m-a-b+1):
                yield (a,b,c,m-a-b-c)

def main():
    shape, prefix=sys.argv[1:3]
    mult,types=cover.SHAPES[shape]
    nall=kept=0
    start=time.monotonic()
    with open(prefix+'.clauses','w') as out:
        for columns in itertools.product(*(tuple(compositions(m)) for m in mult)):
            nall+=1
            bundles=tuple(tuple(col[i] for col in columns) for i in range(4))
            if any(not sum(b) for b in bundles):
                continue
            if any(types[i]==types[j] and bundles[i]>bundles[j] for i in range(4) for j in range(i+1,4)):
                continue
            impossible=False
            for i,own in enumerate(bundles):
                for removed in range(len(mult)):
                    if not own[removed]:
                        continue
                    for j,other in enumerate(bundles):
                        if i==j:
                            continue
                        v=[x-y-(k==removed) for k,(x,y) in enumerate(zip(own,other))]
                        if all(x>=0 for x in v) and any(x>0 for x in v):
                            impossible=True
                            break
                    if impossible: break
                if impossible: break
            if impossible: continue
            items=[[] for i in range(4)]
            e=0
            for k,m in enumerate(mult):
                for i in range(4):
                    items[i].extend(range(e,e+bundles[i][k]))
                    e+=bundles[i][k]
            assert e==sum(mult)
            out.write('full '+';'.join(','.join(map(str,b)) for b in items)+'\n')
            kept+=1
    print('COUNT GENERATION shape=%s total_tables=%d certificate_allocations=%d seconds=%.3f'%(shape,nall,kept,time.monotonic()-start),flush=True)
    path,count=cover.encode(shape,prefix+'.clauses','')
    print('ENCODED shape=%s distinct_allocations=%d file=%s'%(shape,count,path),flush=True)

if __name__=='__main__': main()
