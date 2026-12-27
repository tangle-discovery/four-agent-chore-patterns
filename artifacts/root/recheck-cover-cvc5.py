#!/usr/bin/env python3
"""Independent, per-copy cvc5 recheck. No imports from discovery/checker code.

Usage: recheck-cover-cvc5.py S4 clauses_file [timeout_seconds]
Costs are variables per type and per labelled chore. Kind equalities are explicit.
All removed chores and all other bundles occur in every allocation clause.
"""
import sys
import time
import cvc5
from cvc5 import Kind

shapes = {
    'S1': ((3,3,2,1,1),(3,1)),
    'S2': ((4,2,2,2),(2,1,1)),
    'S3': ((5,2,1,1,1),(2,1,1)),
    'S4': ((6,1,1,1),(1,1,1,1)),
    'S5': ((6,1,1,1,1),(2,2)),
    'S6': ((5,2,1,1),(1,1,1,1)),
    'S7': ((3,2,2,1,1,1),(1,1,1,1)),
    'S8': ((3,3,2,1,1),(2,1,1)),
    'C0': ((8,),(1,1,1,1)),
}

def main():
    shape,path=sys.argv[1:3]
    multiplicities,group_sizes=shapes[shape]
    number_of_items=sum(multiplicities)
    agent_types=[t for t,n in enumerate(group_sizes) for _ in range(n)]
    tm=cvc5.TermManager()
    solver=cvc5.Solver(tm)
    solver.setLogic('QF_LRA')
    solver.setOption('tlimit-per',str(int(1000*float(sys.argv[3] if len(sys.argv)>3 else 1800))))
    zero=tm.mkReal(0)
    one=tm.mkReal(1)
    costs=[[tm.mkConst(tm.getRealSort(),'cost_%d_%d'%(t,g))
            for g in range(number_of_items)] for t in range(len(group_sizes))]
    def total(t,bundle):
        terms=[costs[t][g] for g in bundle]
        if not terms: return zero
        if len(terms)==1: return terms[0]
        return tm.mkTerm(Kind.ADD,*terms)
    for row in costs:
        for entry in row:
            solver.assertFormula(tm.mkTerm(Kind.GT,entry,zero))
        solver.assertFormula(tm.mkTerm(Kind.EQUAL,tm.mkTerm(Kind.ADD,*row),one))
        offset=0
        for count in multiplicities:
            for g in range(offset+1,offset+count):
                solver.assertFormula(tm.mkTerm(Kind.EQUAL,row[offset],row[g]))
            offset+=count
    count=0
    with open(path) as stream:
        for line in stream:
            if not line.strip(): continue
            parts=line.split()
            if len(parts)!=2 or parts[0]!='full':
                raise ValueError('expected full allocation')
            bundles=[[int(x) for x in b.split(',')] if b else [] for b in parts[1].split(';')]
            if len(bundles)!=4 or sorted(x for b in bundles for x in b)!=list(range(number_of_items)):
                raise ValueError('not a partition of the labelled chores')
            failures=[]
            for agent in range(4):
                t=agent_types[agent]
                for removed in bundles[agent]:
                    after=[g for g in bundles[agent] if g!=removed]
                    for other in range(4):
                        if other!=agent:
                            failures.append(tm.mkTerm(Kind.GT,total(t,after),total(t,bundles[other])))
            disjunction=tm.mkTerm(Kind.OR,*failures) if len(failures)>1 else failures[0] if failures else tm.mkFalse()
            solver.assertFormula(disjunction)
            count+=1
    start=time.monotonic()
    result=solver.checkSat()
    print('COPY RECHECK shape=%s allocations=%d result=%s seconds=%.3f'%(shape,count,result,time.monotonic()-start),flush=True)
    if not result.isUnsat():
        raise SystemExit('INDEPENDENT COVER RECHECK FAILED')
    print('INDEPENDENT COVER RECHECK PASS',flush=True)

if __name__=='__main__': main()
