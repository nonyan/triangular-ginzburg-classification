"""Small negative tests: corrupted certificate must be rejected."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
script=root/'verifier/verify_id204.py'
data=json.loads((root/'certificates/id204.json').read_text())
def run(*args):
    return subprocess.run([sys.executable,*map(str,args)],capture_output=True,text=True)
def check(cond,msg):
    if not cond: raise RuntimeError(msg)
check(run(script).returncode==0,'valid certificate rejected')
check(run('-O',script).returncode!=0,'optimization accepted')
for name,change in [
    ('wrong potential',lambda d:d['potential'].pop()),
    ('wrong order',lambda d:d['order_increasing'].reverse()),
    ('wrong sign',lambda d:d['rows'][0].__setitem__(3,-1)),
    ('missing rule',lambda d:d['rows'].pop()),
    ('wrong correction',lambda d:d['rows'][13][4][0].__setitem__(0,2)),
]:
    d=copy.deepcopy(data); change(d)
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'bad.json'; f.write_text(json.dumps(d))
        r=run(script,f)
        check(r.returncode!=0,name+' accepted')
        print(name+': rejected')
print('PASS: valid input, optimization rejection, 5 corruptions')
