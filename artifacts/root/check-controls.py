#!/usr/bin/env python3
"""Calibrate both encodings against a valid and two degraded certificates."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile

def main():
    here=Path(__file__).resolve().parent
    spec=importlib.util.spec_from_file_location('checker',here/'check-cover.py')
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    checker.SHAPES['C0']=([8],[0,1,2,3])
    with tempfile.TemporaryDirectory(prefix='efx-controls-') as tmp:
        path=Path(tmp)/'fixture.clauses'
        for text,expected in [('full 0,1;2,3;4,5;6,7\n',True),('',False)]:
            path.write_text(text)
            smt,count=checker.encode('C0',path,'')
            result=checker.solve(smt,10)
            if result!=expected: raise AssertionError('first checker control')
            proc=subprocess.run([sys.executable,str(here/'recheck-cover-cvc5.py'),'C0',str(path),'10'],capture_output=True,text=True)
            print(proc.stdout,end='')
            if (proc.returncode==0)!=expected: raise AssertionError('second checker control')
            if not expected and 'result=sat ' not in proc.stdout: raise AssertionError('degraded case must be SAT')
        path.write_text('full 0,1;2,3;4,5;6,6\n')
        try:
            checker.encode('C0',path,'')
        except ValueError:
            pass
        else:
            raise AssertionError('first checker accepted malformed partition')
        proc=subprocess.run([sys.executable,str(here/'recheck-cover-cvc5.py'),'C0',str(path),'10'],capture_output=True,text=True)
        if proc.returncode==0 or 'not a partition' not in proc.stderr:
            raise AssertionError('second checker accepted malformed partition')
    print('CHECKER CONTROLS PASS: valid cover UNSAT; empty cover SAT; malformed partition rejected',flush=True)

if __name__=='__main__': main()
