#!/usr/bin/env python3
"""Check the manuscript's two boundary tensors against its finite inputs.
Also check the increasing arrow order of Theorem 8.2 as an ordered sequence.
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

ORDER_346=['x0','z0','y1','x2','z5','z2','z4','y2','x1','z3','y0','z1','y3']

def check_346(d):
    # Transcription of Theorem 8.2.
    expected={'x0 y1 z0','x0 y2 z1','x0 y3 z2','x1 y0 z3','x1 y1 z1',
              'x1 y2 z2','x1 y3 z4','x2 y0 z4','x2 y1 z3','x2 y2 z5','x2 y3 z0'}
    require(len(d['potential'])==11 and set(d['potential'])==expected,'346 potential mismatch')
    # Transcription of the increasing arrow order in the proof of Theorem 8.2 (ordered sequence).
    require(d['order_increasing']==ORDER_346,'346 arrow order mismatch')

def read_displayed_tensor(text, label, proof_marker="証明："):
    """Read (sum +/- z_l y_j) x_i in the composition-order TeX.
    Return coefficients indexed by traversal coordinates (i,j,l).
    Reject unparsed normalized text, missing additive separators, and duplicate coordinates.
    """
    require(text.count(label)==1, 'missing/duplicate statement label: '+label)
    tail=text.split(label,1)[1]
    require(proof_marker in tail,'missing proof delimiter: '+label)
    block=tail.split(proof_marker,1)[0]
    matches=re.findall(r'\\\[\s*\\begin\{aligned\}(.*?)\\end\{aligned\}\s*\\\]',block,re.S)
    require(len(matches)==1,'expected exactly one displayed potential: '+label)
    formula=re.sub(r'\s+','',matches[0]).replace('\\\\','').replace('&','')
    require(formula.startswith('W={}'),'unknown formula prefix')
    formula=formula[4:]
    if formula.endswith('.'): formula=formula[:-1]
    groups=list(re.finditer(r'([+-]?)\(([^()]*)\)x_(\d+)',formula))
    require(groups and ''.join(g[0] for g in groups)==formula,'unparsed x-group')
    ans={}
    for group_index,g in enumerate(groups):
        require(group_index==0 or bool(g[1]),'missing x-group separator')
        sign0=-1 if g[1]=='-' else 1
        terms=list(re.finditer(r'([+-]?)z_(\d+)y_(\d+)',g[2]))
        require(terms and ''.join(t[0] for t in terms)==g[2],'unparsed zy-term')
        for term_index,t in enumerate(terms):
            require(term_index==0 or bool(t[1]),'missing zy-term separator')
            key=tuple(map(int,(g[3],t[3],t[2])))
            require(key not in ans,'duplicate term in display')
            ans[key]=sign0*(-1 if t[1]=='-' else 1)
    return ans

def read_displayed_order(text, label, proof_marker):
    """Read the increasing arrow order printed in the proof of the statement `label`.
    The proof extends to the next sectioning command. Exactly one \\texttt{...} must occur there;
    its tokens are separated by '\\ ' and each must be an arrow name. Return the ordered list.
    """
    require(text.count(label)==1, 'missing/duplicate statement label: '+label)
    tail=text.split(label,1)[1]
    require(proof_marker in tail,'missing proof delimiter: '+label)
    proof=tail.split(proof_marker,1)[1]
    require('\\section' in proof,'missing end of proof: '+label)
    block=proof.split('\\section',1)[0]
    matches=re.findall(r'\\texttt\{([^{}]*)\}',block)
    require(len(matches)==1,'expected exactly one displayed arrow order: '+label)
    tokens=matches[0].split('\\ ')
    require(all(re.fullmatch(r'[xyz][0-9]+',t) for t in tokens),'unparsed arrow-order token: '+label)
    return tokens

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

def manuscripts():
    """Check the English master really includes the boundary-example source."""
    ja=(ROOT/'paper/article_ja.tex').read_text(encoding='utf-8')
    master=(ROOT/'paper/main.tex').read_text(encoding='utf-8')
    files=re.findall(r'\\input\{([^{}]+)\}',master)
    require(files==['sections_01_03_en','sections_04_05_en','sections_06_07_en',
                    'sections_08_09_en','section_10_disclosure_en'], 'unexpected English input list')
    en='\n'.join((ROOT/'paper'/ (name+'.tex')).read_text(encoding='utf-8') for name in files)
    return [('JA',ja,'証明：'),('EN',en,r'\emph{Proof.}')]

def main():
    a=json.loads((ROOT/'certificates/345_signed.json').read_text())
    b=json.loads((ROOT/'certificates/id204.json').read_text())
    check_345(a);check_346(b)
    expected345=dict(zip(map(tuple,a['support']),a['coeff']))
    expected346={tuple(int(w[1:]) for w in term.split()):1 for term in b['potential']}
    for lang,article,proof in manuscripts():
        for label,expected in [('8.1',expected345),('8.2',expected346)]:
            require(read_displayed_tensor(article,r'\label{stmt:'+label+'}',proof)==expected,
                    lang+' article tensor mismatch: '+label)
            print('PASS:',lang,'Theorem',label,len(expected),'terms')
        order=read_displayed_order(article,r'\label{stmt:8.2}',proof)
        # Ordered comparison: the same arrows in another order must be rejected.
        require(order==b['order_increasing'],lang+' article arrow order mismatch: 8.2')
        print('PASS:',lang,'Theorem 8.2 arrow order',len(order),'arrows (ordered sequence)')
        marker2=r'\label{stmt:8.2}'
        pre2,tail2=article.split(marker2,1)
        shown='\\ '.join(order)
        require(tail2.count(shown)==1,'negative-control anchor missing: arrow order')
        rejected=0
        for i in range(len(order)-1):
            swapped=order[:i]+[order[i+1],order[i]]+order[i+2:]
            require(sorted(swapped)==sorted(order),'adjacent swap must keep the arrow set')
            bad=pre2+marker2+tail2.replace(shown,'\\ '.join(swapped),1)
            try:
                require(read_displayed_order(bad,marker2,proof)==b['order_increasing'],'modified arrow order')
            except ValueError:
                rejected+=1
            else: raise RuntimeError('accepted swapped arrow order')
        print('PASS:',lang,'reject all',rejected,'adjacent swaps of the arrow order')
        for label,expected,mutations in [
            ('8.1',expected345,[
                ('z_3y_1','z_4y_1'),('-z_3y_2','+z_3y_2'),
                ('z_3y_1','y_1z_3'),(')x_0',')x_1'),
                ('+z_2y_3','z_2y_3'),('&+(z_0y_0','&(z_0y_0')]),
            ('8.2',expected346,[
                ('z_0y_1','z_1y_1'),('+z_1y_2','-z_1y_2'),
                ('+z_1y_2',''),
                ('+z_2y_3','z_2y_3'),('&+(z_3y_0','&(z_3y_0')])
        ]:
            marker=r'\label{stmt:'+label+'}'
            pre,tail=article.split(marker,1)
            block,delimiter,after=tail.partition(proof)
            require(bool(delimiter),'negative-control proof delimiter missing')
            for old,new in mutations:
                require(old in block,'negative-control anchor missing: '+label)
                bad=pre+marker+block.replace(old,new,1)+delimiter+after
                try:
                    require(read_displayed_tensor(bad,marker,proof)==expected,'modified display')
                except ValueError:
                    print('PASS:',lang,'Theorem',label,'reject',old,'->',new)
                else: raise RuntimeError('accepted corrupted display: '+label)
    # Negative controls distinguish correspondence checks from shape checks.
    import copy
    x=copy.deepcopy(a);x['coeff'][0]*=-1
    y=copy.deepcopy(b);y['potential'][0]='x0 y0 z0'
    for f,z in ((check_345,x),(check_346,y)):
        try:f(z)
        except ValueError:pass
        else:raise RuntimeError('false PASS for modified tensor')
    o=copy.deepcopy(b);o['order_increasing'][0:2]=o['order_increasing'][1::-1]
    try:check_346(o)
    except ValueError:pass
    else:raise RuntimeError('false PASS for swapped certificate arrow order')
    dims=dimensions_334()
    require(dims=={-3:8,-2:163,-1:450,0:324},'334 weight-5 dimensions')
    require(sum((-1 if d%2 else 1)*n for d,n in dims.items())==29,'334 Euler')
    print('PASS: two altered-potential inputs rejected')
    print('PASS: certificate with two adjacent arrows swapped in the order rejected')
    print('PASS: 334 dimensions by generator counting:',dims,'Euler=29')
if __name__=='__main__':main()
