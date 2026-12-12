import copy,json,subprocess,sys
from pathlib import Path
# Resolve sibling modules even in Python safe-path mode.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_345 import verify
p=Path(__file__).resolve().parent.parent/'certificates/345_signed.json';d=json.loads(p.read_text());assert verify(d)['status']=='PASS'
for label,mut in [('all positive',lambda x:x.update(coeff=[1]*15)),('zero coefficient',lambda x:x['coeff'].__setitem__(0,0)),('missing edge',lambda x:x['edges'].pop(0)),('zero a',lambda x:x['edges'][0].__setitem__(3,[0,0,0])),('duplicate support',lambda x:x['support'].__setitem__(0,x['support'][1]))]:
 x=copy.deepcopy(d);mut(x)
 try:verify(x)
 except ValueError as e:print(label,'REJECT',e)
 else:raise RuntimeError('false PASS '+label)
r=subprocess.run([sys.executable,'-O',str(Path(__file__).with_name('verify_345.py'))],capture_output=True);assert r.returncode!=0;print('optimized mode REJECT')
