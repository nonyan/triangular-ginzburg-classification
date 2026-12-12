#!/usr/bin/env python3
"""Finite regression tests for general PBW formulas (not an unbounded proof)."""
from itertools import combinations, product
from collections import Counter, defaultdict
import sys
if sys.flags.optimize:
    raise SystemExit('Run without optimization')

# Letters are pairs (arrow group, label). Order is large to small within groups.
def seed(n):
    X=[(0,i) for i in range(1,4)]
    Y=[(1,i) for i in range(1,n+1)]
    Z=[(2,i) for i in range(1,n+1)]
    x=lambda i:X[i-1]; y=lambda i:Y[i-1]; z=lambda i:Z[i-1]
    W=[(x(1),y(2),z(n)),(x(2),y(3),z(1)),(x(2),y(1),z(n)),(x(3),y(1),z(n-1)),(x(3),y(2),z(n-2))]
    W += [(x(1),y(j),z(j-1)) for j in range(3,n+1)]
    W += [(x(3),y(j),z(j-3)) for j in range(4,n+1)]
    return [X,Y,Z],W

def rectangle(p,q,D):
    H=[(0,i) for i in range(p)]; m=(0,'m'); t=(0,'t')
    S=(1,'S'); eta=(1,'eta'); L=[(1,j) for j in range(q)]
    h=(2,'h'); v=(2,'v'); z=lambda i,j:(2,(i,j))
    special=z(p-1,q-1)
    rest=sorted((z(i,j) for i,j in D if z(i,j)!=special),key=lambda a:(-a[1][1],a[1][0]))
    W=[(H[i],L[j],z(i,j)) for i,j in sorted(D)]
    W += [(H[0],eta,v),(m,L[-1],h),(m,S,v),(t,S,special),(t,eta,h)]
    W += [(H[i],S,z(i-1,0)) for i in range(1,p)]
    W += [(t,L[j],z(0,j+1)) for j in range(q-1)]
    return [H+[m,t],[S,eta]+L,[h,special,v]+rest],W

def compulsory(p,q):
    return {(0,j) for j in range(q)} | {(i,0) for i in range(p-1)} | {(p-1,q-1)}

def extend(A,W):
    # First arrow of each group is a permissible unused tail in both families.
    x,y,z=[g[0] for g in A]
    X,Y,Z=[(i,('new',len(g))) for i,g in enumerate(A)]
    return [g+[a] for g,a in zip(A,(X,Y,Z))], W+[(x,Y,Z),(X,y,Z),(X,Y,z)]

def check(A,W):
    rank={a:-j for g in A for j,a in enumerate(g)}
    key=lambda w:tuple(rank[a] for a in w)
    r={a:Counter(w[j+1:]+w[:j] for w in W for j in range(3) if w[j]==a) for g in A for a in g}
    assert all(r.values())
    f={max(p,key=key):p for p in r.values()}
    assert len(f)==sum(map(len,A)) and all(p[h]==1 for h,p in f.items())
    byfirst=defaultdict(list)
    for h in f: byfirst[h[0]].append(h)
    overlaps=[(a,b) for a in f for b in byfirst[a[-1]]]
    assert Counter(a[0][0] for a,b in overlaps)=={0:1,1:1,2:1}
    assert all(not byfirst[b[-1]] for a,b in overlaps)
    assert all(g[0] not in {h[1] for h in f} for g in A)
    def add(P,p,c,l=(),rr=()):
        for w,d in p.items():
            v=l+w+rr; P[v]=P.get(v,0)+c*d
            if P[v]==0: del P[v]
    for a,b in overlaps:
        P={}; add(P,f[a],1,rr=b[1:]); add(P,f[b],-1,l=a[:1])
        # deterministic leading reduction, exact integers
        while P:
            w=max(P,key=key); c=P[w]
            h=next((w[i:i+2] for i in range(2) if w[i:i+2] in f),None)
            assert h is not None,('nonzero normal remainder',w,c)
            i=0 if w[:2]==h else 1
            add(P,f[h],-c,w[:i],w[i+2:])
        s=a[0][0]
        rotations=[w[s:]+w[:s] for w in W]
        assert a+b[1:]==max(rotations,key=key)
    # direct last-letter DP, compare all corners against Euler recurrence
    M=[[len(A[i]) if j==(i+1)%3 else 0 for j in range(3)] for i in range(3)]
    Mt=list(map(list,zip(*M)))
    Z=[[0]*3 for _ in range(3)]; I=[[int(i==j) for j in range(3)] for i in range(3)]
    H=[Z,Z,I]
    counts=[{a:1 for a in A[i]} for i in range(3)]
    for n in range(1,11):
        actual=[[sum(d for a,d in C.items() if (a[0]+1)%3==j) for j in range(3)] for C in counts]
        expected=[[sum(H[-1][i][k]*M[k][j]-H[-2][i][k]*Mt[k][j] for k in range(3))+H[-3][i][j] for j in range(3)] for i in range(3)]
        assert actual==expected,(tuple(map(len,A)),n,actual,expected)
        H.append(expected)
        nxt=[]
        for C in counts:
            D=Counter()
            for a,d in C.items():
                for b in A[(a[0]+1)%3]:
                    if (a,b) not in f: D[b]+=d
            nxt.append(D)
        counts=nxt
    return len(overlaps),90

def construct(a,b,c):
    assert 3<=a<=b<=c<=(a-2)*(b-2)+2
    if b==c:
        A,W=seed(b-a+3); k=a-3
    else:
        k=max(0,a+b-c-3); p,q=a-k-2,b-k-2
        D=compulsory(p,q)
        extra=c-k-2-len(D)
        assert 0<=extra<=p*q-len(D)
        D|=set(sorted(set(product(range(p),range(q)))-D)[:extra])
        A,W=rectangle(p,q,D)
    for _ in range(k): A,W=extend(A,W)
    assert tuple(map(len,A))==(a,b,c)
    return A,W

def main():
    counts=Counter(); oc=hc=0
    def verify(kind,A,W):
        nonlocal oc,hc
        o,h=check(A,W); counts[kind]+=1; oc+=o; hc+=h
    for n in range(3,31):
        A,W=seed(n); verify('seeds',A,W)
        for _ in range(2): A,W=extend(A,W); verify('seed extensions',A,W)
    for p,q in product(range(2,5),repeat=2):
        C=compulsory(p,q); extra=sorted(set(product(range(p),range(q)))-C)
        for n in range(len(extra)+1):
            for ex in combinations(extra,n):
                A,W=rectangle(p,q,C|set(ex)); verify('all small rectangles',A,W)
                if p<=3 and q<=3:
                    A,W=extend(A,W); verify('rectangle extensions',A,W)
    for a in range(3,8):
        for b in range(a,11):
            for c in range(b,min((a-2)*(b-2)+2,2*b)+1):
                verify('constructed triples',*construct(a,b,c))
    print(dict(counts)); print('integer overlap reductions:',oc,'Hilbert entries:',hc,'PASS')

if __name__=='__main__': main()
