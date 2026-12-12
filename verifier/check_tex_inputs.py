"""Check the two TeX displays against the exact certificate tensors.
This is a restricted parser, not a general TeX interpreter."""
import sys
from pathlib import Path
# Resolve sibling modules even in Python safe-path mode.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_article_inputs import ROOT, read_displayed_tensor, require, check_345, check_346
import json, re

def main():
    text=(ROOT/'paper/article_ja.tex').read_text()
    a=json.loads((ROOT/'certificates/345_signed.json').read_text())
    b=json.loads((ROOT/'certificates/id204.json').read_text())
    check_345(a); check_346(b)
    for label,expected in [('8.1',dict(zip(map(tuple,a['support']),a['coeff']))),('8.2',{tuple(int(w[1:]) for w in term.split()):1 for term in b['potential']})]:
        marker=r'\label{stmt:'+label+'}'
        require(text.count(marker)==1,'missing/duplicate statement label')
        s=text.split(marker,1)[1].split('証明：',1)[0]
        s=s.replace(r'\[','$$').replace(r'\]','$$')
        require(read_displayed_tensor('TARGET'+s,'TARGET')==expected,'TeX tensor mismatch: '+label)
        print('PASS: TeX statement',label, 'terms',len(expected))
if __name__=='__main__': main()
