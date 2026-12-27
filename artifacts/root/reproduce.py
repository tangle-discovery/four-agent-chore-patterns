#!/usr/bin/env python3
"""Re-run the delivered proof packet using the files in this repository.

Usage: python reproduce.py [path/to/repository]
Install Python packages z3-solver==5.5.0.0 cvc5==1.5.0; provide g++.
"""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
import tempfile

BASE=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()

def read_input(path):
    return (BASE / path).read_text()

def run(argv,cwd):
    print('RUN '+' '.join(map(str,argv)),flush=True)
    subprocess.run([str(a) for a in argv],cwd=cwd,check=True)

def main():
    answer=(BASE/'answer.md').read_text().splitlines()
    statuses=[]
    for i,line in enumerate(answer[:8],1):
        match=re.fullmatch('S%d: (PROVED|REFUTED|UNKNOWN)'%i,line)
        if not match: raise ValueError('invalid answer line '+line)
        statuses.append(match.group(1))
    if answer[-1]!=('ANSWER: UNKNOWN' if 'UNKNOWN' in statuses else 'ANSWER: SETTLED'):
        raise ValueError('invalid final answer line')
    with tempfile.TemporaryDirectory(prefix='efx-shapes-recheck-') as tmp:
        work=Path(tmp)
        for name in ['check-cover.py','full-count-cover.py','recheck-cover-cvc5.py','check-controls.py','s1.py','recheck-instances.py']:
            (work/name).write_text(read_input(Path('artifacts/root')/name))
        run([sys.executable,work/'check-controls.py'],work)
        run([sys.executable,work/'s1.py'],work)
        for i,status in enumerate(statuses,1):
            shape='S%d'%i
            if status!='PROVED' or shape=='S1': continue
            certificate=read_input(Path('certificates')/(shape+'.clauses'))
            path=work/(shape+'.clauses')
            path.write_text(certificate)
            print('CERTIFICATE '+shape+' sha256='+hashlib.sha256(certificate.encode()).hexdigest(),flush=True)
            run([sys.executable,work/'full-count-cover.py',shape,'generated-'+shape],work)
            if (work/('generated-'+shape+'.clauses')).read_bytes()!=path.read_bytes():
                raise ValueError('delivered certificate differs from deterministic generator: '+shape)
            run([sys.executable,work/'check-cover.py',shape,path],work)
            run([sys.executable,work/'recheck-cover-cvc5.py',shape,path],work)
        # This independently checks the two refutations from the JSON inputs.
        if statuses[6:]!=['REFUTED','REFUTED']:
            raise ValueError('unexpected refutation set')
        store_root=BASE
        run([sys.executable,work/'recheck-instances.py'],store_root)
        if 'UNKNOWN' in statuses:
            print('DELIVERED DECIDED CASES VERIFIED; UNRESOLVED: '+','.join('S%d'%(i+1) for i,s in enumerate(statuses) if s=='UNKNOWN'),flush=True)
        else:
            print('ALL EIGHT SHAPES INDEPENDENTLY VERIFIED',flush=True)

if __name__=='__main__': main()
