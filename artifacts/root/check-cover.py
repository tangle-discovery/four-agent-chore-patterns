#!/usr/bin/env python3
"""Independently encode full-allocation cover certificates in exact QF_LRA.

Usage: check-cover.py SHAPE CLAUSES [--cube 't:k<=l,...'] [--timeout SEC]
Every allocation in CLAUSES must be tagged 'full'. No imported cuts, pins,
kind sorting, or insertion lemmas are trusted. Indexing in --cube is by kind.
The complete SMT2 formula is written next to CLAUSES as .independent.smt2.
Both Z3 and cvc5 parse this independently constructed formula.
"""
import argparse
import itertools
import pathlib
import re
import time

SHAPES = {
    'S1': ([3,3,2,1,1], [0,0,0,1]),
    'S2': ([4,2,2,2], [0,0,1,2]),
    'S3': ([5,2,1,1,1], [0,0,1,2]),
    'S4': ([6,1,1,1], [0,1,2,3]),
    'S5': ([6,1,1,1,1], [0,0,1,1]),
    'S6': ([5,2,1,1], [0,1,2,3]),
    'S7': ([3,2,2,1,1,1], [0,1,2,3]),
    'S8': ([3,3,2,1,1], [0,0,1,2]),
}

def plus(terms):
    return '0' if not terms else terms[0] if len(terms)==1 else '(+ '+ ' '.join(terms)+')'

def linear(coeff, row):
    return plus([row[k] if n==1 else '(- '+row[k]+')' if n==-1
                 else '(* '+str(n)+' '+row[k]+')'
                 for k,n in enumerate(coeff) if n])

def encode(shape, filename, cube):
    mult, types = SHAPES[shape]
    kinds = [k for k, m in enumerate(mult) for _ in range(m)]
    rows = [['v%d_%d'%(t,k) for k in range(len(mult))]
            for t in range(max(types)+1)]
    assertions = []
    for row in rows:
        assertions.extend('(> '+v+' 0)' for v in row)
        assertions.append('(= '+linear(mult,row)+' 1)')
    if cube:
        for literal in cube.split(','):
            match = re.fullmatch(r'(\d+):(\d+)(<=|>)(\d+)', literal)
            if not match:
                raise ValueError('bad cube literal: '+literal)
            t,a,op,b = match.groups()
            assertions.append('(%s %s %s)'%(op,rows[int(t)][int(a)],rows[int(t)][int(b)]))
    allocations = set()
    for lineno, line in enumerate(pathlib.Path(filename).read_text().splitlines(),1):
        if not line.strip():
            continue
        pieces = line.split()
        if len(pieces)!=2 or pieces[0]!='full':
            raise ValueError('only complete allocation clauses accepted, line %d'%lineno)
        bundles = [tuple(map(int,b.split(','))) if b else () for b in pieces[1].split(';')]
        if len(bundles)!=4 or sorted(itertools.chain.from_iterable(bundles))!=list(range(len(kinds))):
            raise ValueError('invalid allocation at line %d'%lineno)
        counts = tuple(tuple(sum(kinds[e]==k for e in b) for k in range(len(mult))) for b in bundles)
        if counts in allocations:
            continue
        allocations.add(counts)
        violations = set()
        for i, own in enumerate(counts):
            for removed, quantity in enumerate(own):
                if not quantity:
                    continue
                for j, other in enumerate(counts):
                    if j==i:
                        continue
                    coefficients = [x-y-(k==removed) for k,(x,y) in enumerate(zip(own,other))]
                    violations.add('(> '+linear(coefficients,rows[types[i]])+' 0)')
        assertions.append('(or '+' '.join(sorted(violations))+')')
    script = '(set-logic QF_LRA)\n' + ''.join('(declare-fun '+v+' () Real)\n' for row in rows for v in row)
    script += ''.join('(assert '+a+')\n' for a in assertions)
    script += '(check-sat)\n'
    path = str(filename)+'.independent.smt2'
    pathlib.Path(path).write_text(script)
    return path,len(allocations)

def solve(path, timeout):
    import z3
    from cvc5 import InputParser, Solver, TermManager, SymbolManager
    formula = pathlib.Path(path).read_text()
    z = z3.Solver()
    z.set(timeout=int(1000*timeout))
    z.from_string(formula)
    start=time.monotonic()
    rz=str(z.check())
    print('Z3 result=%s seconds=%.3f'%(rz,time.monotonic()-start),flush=True)
    tm=TermManager()
    s=Solver(tm)
    s.setOption('tlimit-per',str(int(1000*timeout)))
    symbols=SymbolManager(tm)
    parser=InputParser(s,symbols)
    parser.setStringInput(__import__('cvc5').InputLanguage.SMT_LIB_2_6,formula,'certificate')
    start=time.monotonic()
    rc=None
    while True:
        cmd=parser.nextCommand()
        if cmd.isNull():
            break
        result=str(cmd.invoke(s,symbols)).strip()
        if cmd.getCommandName()=='check-sat':
            rc=result
    print('CVC5 result=%s seconds=%.3f'%(rc,time.monotonic()-start),flush=True)
    return rz=='unsat' and rc=='unsat'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('shape',choices=SHAPES)
    p.add_argument('clauses')
    p.add_argument('--cube',default='')
    p.add_argument('--timeout',type=float,default=1800)
    args=p.parse_args()
    path,count=encode(args.shape,args.clauses,args.cube)
    print('INDEPENDENT shape=%s cube=%s distinct_allocations=%d smt2=%s'%(args.shape,args.cube or 'all',count,path),flush=True)
    if not solve(path,args.timeout):
        raise SystemExit('COVER NOT VERIFIED')
    print('COVER VERIFIED',flush=True)

if __name__=='__main__':
    main()
