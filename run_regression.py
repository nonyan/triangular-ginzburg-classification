#!/usr/bin/env python3
"""Run all 12 verifiers in three modes; save one log per invocation."""
from pathlib import Path
import argparse, json, os, subprocess, sys, tempfile, time
ROOT=Path(__file__).resolve().parent
NAMES=('check_334.py','check_article_inputs.py','check_common_homology.py',
       'check_coverage.py','check_pbw.py','check_tex_inputs.py','test_345.py',
       'test_bridge.py','test_verifier.py','verify_345.py','verify_bridge.py','verify_id204.py')
MODES=('normal','safe','outside')
def main():
    if sys.version_info < (3,11) or not __debug__:
        raise SystemExit('Use Python 3.11+ without optimization')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode',choices=MODES,action='append',help='Select modes; default: all')
    ap.add_argument('--script',choices=NAMES,action='append',help='Select scripts; default: all')
    ns=ap.parse_args()
    actual=tuple(sorted(p.name for p in (ROOT/'verifier').glob('*.py')))
    if actual!=NAMES: raise SystemExit('Unexpected verifier inventory')
    logs=ROOT/'regression_logs'; logs.mkdir(exist_ok=True)
    env=os.environ.copy()
    for key in ('PYTHONSAFEPATH','PYTHONOPTIMIZE','PYTHONPATH','PYTHONHOME'):
        env.pop(key,None)
    env['PYTHONIOENCODING']='utf-8'
    rows=[]
    with tempfile.TemporaryDirectory() as outside:
        for mode in ns.mode or MODES:
            for name in ns.script or NAMES:
                path=ROOT/'verifier'/name
                args=[sys.executable]+(['-P'] if mode=='safe' else [])
                args.append(str(path if mode=='outside' else path.relative_to(ROOT)))
                cwd=outside if mode=='outside' else ROOT
                t=time.monotonic()
                try:
                    r=subprocess.run(args,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
                    code=r.returncode; data=r.stdout; status='completed'
                except subprocess.TimeoutExpired as e:
                    code=None; data=e.stdout or b''; status='timeout'
                stem=f'{path.stem}_{mode}'
                (logs/(stem+'.log')).write_bytes(data)
                row=dict(script=name,mode=mode,status=status,exit_code=code,seconds=round(time.monotonic()-t,3),log=stem+'.log')
                (logs/(stem+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
                rows.append(row); print(row,flush=True)
    print(f'PASS {sum(r["exit_code"]==0 for r in rows)}/{len(rows)}')
    if any(r['exit_code']!=0 for r in rows): raise SystemExit('FAIL')
if __name__=='__main__': main()
