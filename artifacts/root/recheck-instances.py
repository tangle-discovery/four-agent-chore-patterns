from pathlib import Path
import json, subprocess, sys, tempfile

BASE = Path('.')

def content(path):
    return (BASE / path).read_text()

with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    (work/'exhaustive.cpp').write_text(content('artifacts/root/exhaustive.cpp'))
    (work/'efx_lead.py').write_text(content('artifacts/root/efx_lead.py'))
    subprocess.run(['g++','-O2','-std=c++17',str(work/'exhaustive.cpp'),'-o',str(work/'exhaustive')],check=True)
    for shape, mult in [('S7',[3,2,2,1,1,1]),('S8',[3,3,2,1,1])]:
        obj=json.loads(content('instance-'+shape+'.json'))
        assert obj['multiplicity']==mult
        costs=obj['costs']
        assert len(costs)==4 and all(len(row)==len(mult) for row in costs)
        assert all(type(v)==int and v>0 for row in costs for v in row)
        if shape=='S8': assert costs[0]==costs[1]
        expanded=[[v for v,n in zip(row,mult) for _ in range(n)] for row in costs]
        matrix='4 10\n'+'\n'.join(' '.join(map(str,row)) for row in expanded)+'\n'
        a=subprocess.run([str(work/'exhaustive')],input=matrix,text=True,capture_output=True,check=True).stdout.strip()
        path=work/(shape+'.json')
        path.write_text(json.dumps({'costs':expanded}))
        b=subprocess.run([sys.executable,'-I',str(work/'efx_lead.py'),str(path)],text=True,capture_output=True,check=True).stdout.strip()
        print(shape+' C++ '+a)
        print(shape+' Python '+b)
        assert a=='allocations=1048576 efx_allocations=0'
        assert b.endswith('efx_allocations=0')
    # Positive one-chore control: all four allocations are EFX.
    a=subprocess.run([str(work/'exhaustive')],input='4 1\n1\n2\n3\n4\n',text=True,capture_output=True,check=True).stdout.strip()
    path=work/'control.json'; path.write_text(json.dumps({'costs':[[1],[2],[3],[4]]}))
    b=subprocess.run([sys.executable,'-I',str(work/'efx_lead.py'),str(path)],text=True,capture_output=True,check=True).stdout.strip()
    assert a=='allocations=4 efx_allocations=4' and b.endswith('efx_allocations=4')
    # Malformed/zero-cost inputs are refused by both tools.
    bad=subprocess.run([str(work/'exhaustive')],input='4 1\n0\n2\n3\n4\n',text=True,capture_output=True)
    path.write_text(json.dumps({'costs':[[0],[2],[3],[4]]}))
    bad2=subprocess.run([sys.executable,'-I',str(work/'efx_lead.py'),str(path)],text=True,capture_output=True)
    assert bad.returncode!=0 and bad2.returncode!=0
    print('CONTROLS PASS: known-good input accepted; zero-cost input rejected')
print('S7 S8 INDEPENDENT EXHAUSTIVE RECHECK PASS')

