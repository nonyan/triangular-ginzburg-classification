#!/usr/bin/env python3
import copy,json
from pathlib import Path
import sys
# Resolve sibling modules even in Python safe-path mode.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_bridge import verify
if not __debug__: raise SystemExit('Run without optimization')
records=json.loads((Path(__file__).resolve().parents[1]/'certificates/bridge_direct.json').read_text())
assert verify(records)==[19,24,39,24,38]
def reject(label,mutate):
    bad=copy.deepcopy(records);mutate(bad)
    try:verify(bad)
    except AssertionError:print('PASS reject',label);return
    raise RuntimeError('accepted invalid certificate: '+label)
reject('missing seed',lambda x:x.pop())
reject('duplicate support triple',lambda x:x[0]['support'].append(x[0]['support'][0]))
reject('missing state',lambda x:x[0]['steps'].pop())
reject('wrong colon',lambda x:x[0]['steps'][0].update(D=[]))
reject('wrong predecessor',lambda x:x[0]['steps'][0].update(J=x[0]['steps'][0]['U']))
reject('duplicate state',lambda x:x[0]['steps'].append(x[0]['steps'][0]))
reject('wrong bridge',lambda x:x[0]['bridge'].__setitem__(1,0))
