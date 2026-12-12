#!/usr/bin/env python3
"""Finite arithmetic regression for R371, not a proof of infinite coverage."""
import sys
from collections import Counter
from itertools import combinations_with_replacement
if sys.flags.optimize: raise SystemExit('Run without optimization')

def C(a,b,c):return a*a+b*b+c*c-a*b*c

def branch(a,b,c):
    assert 3<=a<=b<=c and 2*c<=a*b
    if (a,b,c)==(3,3,4):return '334'
    if c<=(a-2)*(b-2)+2:return 'PBW'
    if a==5:
        assert (b,c) in [(5,12),(6,15)]
        return 'five bridge'
    if a==4:
        assert c in (2*b-1,2*b)
        assert (4,4+(b-4),(7 if c%2 else 8)+2*(b-4))==(a,b,c)
        assert c-2*(b-4) in (7,8)
        return 'four bridge'
    assert a==3
    if b==4:
        assert c in (5,6)
        return str(a)+str(b)+str(c)
    assert b>=5
    d=c-b
    if d==1:
        m=b-5; assert m>=0 and (3,5+m,6+m)==(a,b,c)
    else:
        m=d-2;n=b-d-3
        assert min(m,n)>=0 and (3,5+m+n,7+2*m+n)==(a,b,c)
    return 'three bridge'

def main():
    counts=Counter(); total=0; steps=0
    for a,b,c in combinations_with_replacement(range(1,81),3):
        z=C(a,b,c)
        if z>0:continue
        total+=1; aa,bb,cc=a,b,c
        while 2*cc>aa*bb:
            new=aa*bb-cc
            assert 0<new<cc and C(aa,bb,new)==z
            aa,bb,cc=sorted((aa,bb,new)); steps+=1
        B=branch(aa,bb,cc)
        assert (B=='334')==(z==-2)
        counts[B]+=1
    print('C<=0 triples with c<=80:',total,'descent steps:',steps,dict(counts))
    reduced=Counter()
    for a in range(3,31):
        for b in range(a,81):
            for c in range(b,a*b//2+1):
                reduced[branch(a,b,c)]+=1
    print('reduced a<=30,b<=80 (all c):',sum(reduced.values()),dict(reduced))
    checks=0
    for L in range(2,101):
        u=[1,L]; v=1
        for n in range(1,41):
            if n>=2:u.append(L*u[-1]-u[-2])
            assert u[n]-u[n-1]>=1
            v+=(-1)**n*u[n]
            assert v*(-1)**n>=1+n//2
            checks+=1
    print('alternating-sum checks:',checks,'PASS')
if __name__=='__main__':main()
