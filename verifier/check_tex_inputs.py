"""Second, strict parser of the displayed composition-order polynomials.
Check exact coefficients in traversal coordinates against the certificates.
Finite data correspondence, not verification of the mathematical arguments.
"""
from pathlib import Path
import json
import re
import sys
if sys.flags.optimize:
    raise SystemExit('Run without Python optimization')
ROOT=Path(__file__).resolve().parent.parent

def require(ok, message):
    if not ok:
        raise ValueError(message)

def parse(text,label,proof_marker="証明："):
    marker=r'\label{stmt:'+label+'}'
    require(text.count(marker)==1,'missing/duplicate statement label')
    tail=text.split(marker,1)[1]
    require(proof_marker in tail,'missing proof delimiter')
    block=tail.split(proof_marker,1)[0]
    start=r'\begin{aligned}'
    end=r'\end{aligned}'
    require(block.count(start)==block.count(end)==1,'expected one aligned display')
    raw=block.split(start,1)[1].split(end,1)[0]
    # Split lines rather than finding groups in a concatenated expression.
    lines=raw.strip().split(r'\\')
    result={}
    for n,line in enumerate(lines):
        line=''.join(line.split()).replace('&','')
        prefix='W={}' if n==0 else '+'
        require(line.startswith(prefix),'unexpected line prefix')
        line=line[len(prefix):]
        if n==len(lines)-1 and line.endswith('.'):
            line=line[:-1]
        g=re.fullmatch(r'\(([^()]*)\)x_(\d+)',line)
        require(g is not None,'malformed group')
        i=int(g[2]); words=re.split(r'([+-])',g[1])
        require(words[0]!='' and len(words)%2==1,'malformed sign list')
        for j in range(0,len(words),2):
            t=re.fullmatch(r'z_(\d+)y_(\d+)',words[j])
            require(t is not None,'malformed term')
            key=(i,int(t[2]),int(t[1]))
            require(key not in result,'duplicate coordinate')
            result[key]=1 if j==0 or words[j-1]=='+' else -1
    return result

def main():
    a=json.loads((ROOT/'certificates/345_signed.json').read_text())
    b=json.loads((ROOT/'certificates/id204.json').read_text())
    expected=[('8.1',dict(zip(map(tuple,a['support']),a['coeff']))),
              ('8.2',{tuple(int(w[1:]) for w in term.split()):1 for term in b['potential']})]
    master=(ROOT/'paper/main.tex').read_text(encoding='utf-8')
    names=['sections_01_03_en','sections_04_05_en','sections_06_07_en',
           'sections_08_09_en','section_10_disclosure_en']
    require([line.strip() for line in master.splitlines() if line.lstrip().startswith(r'\input')]
            ==[r'\input{'+name+'}' for name in names], 'unexpected English master inputs')
    texts=[('JA',(ROOT/'paper/article_ja.tex').read_text(encoding='utf-8'),'証明：'),
           ('EN','\n'.join((ROOT/'paper'/(name+'.tex')).read_text(encoding='utf-8') for name in names),r'\emph{Proof.}')]
    for lang,text,proof in texts:
        for label,coeff in expected:
            require(parse(text,label,proof)==coeff,lang+' TeX tensor mismatch: '+label)
            print('PASS:',lang,'TeX statement',label,'terms',len(coeff))
        for (label,coeff),mutations in zip(expected,[
            [('z_3y_1','z_4y_1'),('-z_3y_2','+z_3y_2'),
             ('z_3y_1','y_1z_3'),(')x_0',')x_1'),
             ('+z_2y_3','z_2y_3'),('&+(z_0y_0','&(z_0y_0')],
            [('z_0y_1','z_1y_1'),('+z_1y_2','-z_1y_2'),
             ('+z_1y_2',''),
             ('+z_2y_3','z_2y_3'),('&+(z_3y_0','&(z_3y_0')]
        ]):
            marker=r'\label{stmt:'+label+'}'
            start,rest=text.split(marker,1)
            block,delimiter,after=rest.partition(proof)
            require(bool(delimiter),'negative-control proof delimiter missing')
            for old,new in mutations:
                require(old in block,'negative-control anchor missing: '+label)
                bad=start+marker+block.replace(old,new,1)+delimiter+after
                try:
                    require(parse(bad,label,proof)==coeff,'modified display')
                except ValueError:
                    print('PASS:',lang,'TeX statement',label,'reject display corruption:',old,'->',new)
                else:
                    raise RuntimeError('accepted corrupted display: '+label)
if __name__=='__main__': main()
