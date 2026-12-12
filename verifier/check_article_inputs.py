#!/usr/bin/env python3
"""Check the manuscript's two boundary tensors against its finite inputs.
Also count the 334 weight-5 Ginzburg complex independently of relation ranks.
Not a replacement for the mathematical proof or the three main verifiers.
"""
from pathlib import Path
import json
import re
from collections import defaultdict
import sys
if sys.flags.optimize:
    raise SystemExit('Run without Python optimization')
ROOT=Path(__file__).resolve().parent.parent

def require(ok,msg):
    if not ok: raise ValueError(msg)

def check_345(d):
    # Transcription of the displayed polynomial in Theorem 8.1, not from JSON.
    expected={
        (0,1,3):1,(0,2,3):-1,(0,2,4):-1,(0,3,1):1,(0,3,2):1,
        (1,0,0):1,(1,1,2):1,(1,1,3):1,(1,2,1):1,(1,3,1):1,
        (2,0,2):1,(2,0,4):1,(2,1,2):1,(2,2,1):1,(2,2,4):1,
    }
    require(d['dimensions']==[3,4,5],'345 dimensions')
    require(len(d['support'])==len(d['coeff'])==15,'345 number of terms')
    require(dict(zip(map(tuple,d['support']),d['coeff']))==expected,'345 potential mismatch')

def check_346(d):
    # Transcription of Theorem 8.2.
    expected={'x0 y1 z0','x0 y2 z1','x0 y3 z2','x1 y0 z3','x1 y1 z1',
              'x1 y2 z2','x1 y3 z4','x2 y0 z4','x2 y1 z3','x2 y2 z5','x2 y3 z0'}
    require(len(d['potential'])==11 and set(d['potential'])==expected,'346 potential mismatch')

def read_displayed_tensor(text, label):
    """Parse the restricted x_i(sum ± y_j z_l) display used in this draft.
    Refuse any other notation rather than silently interpreting it.
    """
    block=text.split(label,1)[1].split('証明：',1)[0]
    m=re.search(r'\$\$\s*\\begin\{aligned\}(.*?)\\end\{aligned\}\s*\$\$',block,re.S)
    require(m is not None,'displayed potential not found: '+label)
    formula=re.sub(r'\s+','',m.group(1)).replace('\\\\','').replace('&','')
    require(formula.startswith('W={}'),'unknown formula prefix')
    formula=formula[4:].rstrip('.')
    groups=list(re.finditer(r'([+-]?)x_(\d+)\(([^()]*)\)',formula))
    require(groups and ''.join(g[0] for g in groups)==formula,'unparsed x-group')
    ans={}
    for g in groups:
        sign0=-1 if g[1]=='-' else 1
        terms=list(re.finditer(r'([+-]?)y_(\d+)z_(\d+)',g[3]))
        require(terms and ''.join(t[0] for t in terms)==g[3],'unparsed yz-term')
        for t in terms:
            key=tuple(map(int,(g[2],t[2],t[3])))
            require(key not in ans,'duplicate term in display')
            ans[key]=sign0*(-1 if t[1]=='-' else 1)
    return ans

def dimensions_334():
    # Edge list: (source, target, weight, degree, multiplicity)
    edges=[]
    for i,n in enumerate((3,3,4)):
        j=(i+1)%3
        edges.extend([(i,j,1,0,n),(j,i,2,-1,n),(i,i,3,-2,1)])
    counts=[defaultdict(int) for _ in range(6)]
    counts[0][0,0]=1  # (end vertex, cohomological degree)
    for q in range(1,6):
        for i,j,w,d,m in edges:
            if q<w: continue
            for (v,e),count in counts[q-w].items():
                if v==i: counts[q][j,e+d]+=m*count
    return {d:n for (j,d),n in sorted(counts[5].items()) if j==2}

def main():
    a=json.loads((ROOT/'certificates/345_signed.json').read_text())
    b=json.loads((ROOT/'certificates/id204.json').read_text())
    check_345(a);check_346(b)
    article=(ROOT/'paper/article_ja.md').read_text()
    require(read_displayed_tensor(article,'**定理8.1.**')==dict(zip(map(tuple,a['support']),a['coeff'])),'article 345 tensor mismatch')
    expected346={tuple(int(w[1:]) for w in term.split()):1 for term in b['potential']}
    require(read_displayed_tensor(article,'**定理8.2.**')==expected346,'article 346 tensor mismatch')
    # Negative controls distinguish correspondence checks from shape checks.
    import copy
    x=copy.deepcopy(a);x['coeff'][0]*=-1
    y=copy.deepcopy(b);y['potential'][0]='x0 y0 z0'
    for f,z in ((check_345,x),(check_346,y)):
        try:f(z)
        except ValueError:pass
        else:raise RuntimeError('false PASS for modified tensor')
    dims=dimensions_334()
    require(dims=={-3:8,-2:163,-1:450,0:324},'334 weight-5 dimensions')
    require(sum((-1 if d%2 else 1)*n for d,n in dims.items())==29,'334 Euler')
    print('PASS: parsed displays in Theorem 8.1 (15 terms), Theorem 8.2 (11 terms) match fixed transcriptions and JSON inputs')
    print('PASS: two altered-potential inputs rejected')
    print('PASS: 334 dimensions by generator counting:',dims,'Euler=29')
if __name__=='__main__':main()
