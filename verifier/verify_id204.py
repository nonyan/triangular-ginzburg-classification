#!/usr/bin/env python3
"""Integer certificate: ideal membership, all ambiguities, forward DFA, Hilbert series.
No external packages. This is a computational-aided proof component, not a formal proof.
"""
from pathlib import Path
from collections import Counter
import json
import sys

if sys.flags.optimize:
    raise SystemExit('Run without Python optimization (-O).')

def require(condition, message):
    if not condition:
        raise ValueError(message)

P = lambda s: tuple(s.split())
A = [[f'{a}{i}' for i in range(n)] for a,n in zip('xyz',(3,4,6))]
arrows = sum(A, [])
src = {a:i for i,group in enumerate(A) for a in group}
dst = {a:(i+1)%3 for a,i in src.items()}
# Fix the claimed potential and order independently of the certificate.
W = list(map(P, ['x0 y1 z0','x0 y2 z1','x0 y3 z2','x1 y0 z3','x1 y1 z1',
                 'x1 y2 z2','x1 y3 z4','x2 y0 z4','x2 y1 z3','x2 y2 z5','x2 y3 z0']))
order_names = 'x0 z0 y1 x2 z5 z2 z4 y2 x1 z3 y0 z1 y3'.split()
rank = {a:i for i,a in enumerate(order_names)}

def key(w):
    return len(w), tuple(rank[a] for a in reversed(w))

def add(p, f, c=1, left=(), right=()):
    for w,b in f.items():
        v = left+w+right
        p[v] = p.get(v,0)+c*b
        if not p[v]:
            del p[v]

def path(w):
    return bool(w) and all(a in src for a in w) and all(dst[a]==src[b] for a,b in zip(w,w[1:]))

def load_rules(filename):
    data = json.loads(Path(filename).read_text())
    require(list(map(P,data['potential']))==W,'wrong potential')
    require(data['order_increasing']==order_names,'wrong order')
    require({a for w in W for a in w}==set(arrows),'unused arrow')
    require(all(len({w[:j]+w[j+1:] for w in W})==len(W) for j in range(3)), 'non-Latin support')
    G,H = [],[]
    for i,h,s,sign,corr,_ in data['rows']:
        require(i==len(G)+1 and sign in (-1,1),'bad rule number/sign')
        h=P(h); p={}
        if i<=len(arrows):
            require(s==arrows[i-1] and not corr,'derivative must be unmodified')
            p=dict(Counter(w[j+1:]+w[:j] for w in W for j in range(3) if w[j]==s))
        else:
            j,k,l=s
            require(1<=j<i and 1<=k<i,'bad parent')
            a,b=H[j-1],H[k-1]
            require(0<l<min(len(a),len(b)) and a[-l:]==b[:l],'bad overlap')
            add(p,G[j-1],right=b[l:]); add(p,G[k-1],-1,left=a[:-l])
            for c,u,j,v in corr:
                require(type(c) is int and 1<=j<i,'bad correction')
                add(p,G[j-1],c,P(u),P(v))
        require(p and max(p,key=key)==h and p[h]==sign,'bad leading word/coefficient')
        require(all(path(w) and len(w)==len(h) and src[w[0]]==src[h[0]] and dst[w[-1]]==dst[h[-1]] for w in p),'not homogeneous parallel paths')
        H.append(h); G.append({w:sign*c for w,c in p.items()})
    require(len(H)==len(set(H))==29,'wrong rule count')
    return H,G

def reduce_poly(p,H,G):
    p=p.copy(); normal={}
    while p:
        w=max(p,key=key); c=p[w]
        for i,h in enumerate(H):
            pos=next((j for j in range(len(w)-len(h)+1) if w[j:j+len(h)]==h),None)
            if pos is not None:
                add(p,G[i],-c,w[:pos],w[pos+len(h):])
                break
        else:
            normal[w]=p.pop(w)
    return normal

def ambiguities(H,G):
    overlaps=0; inclusions=0
    for i,a in enumerate(H):
        for j,b in enumerate(H):
            for l in range(1,min(len(a),len(b))):
                if a[-l:]!=b[:l]: continue
                p={}; add(p,G[i],right=b[l:]); add(p,G[j],-1,left=a[:-l])
                require(not reduce_poly(p,H,G),f'overlap failure {i+1},{j+1},{l}')
                overlaps+=1
            for pos in range(len(a)-len(b)+1):
                if a[pos:pos+len(b)]!=b or (i==j and pos==0): continue
                p=G[i].copy(); add(p,G[j],-1,a[:pos],a[pos+len(b):])
                require(not reduce_poly(p,H,G),f'inclusion failure {i+1},{j+1},{pos}')
                inclusions+=1
    return overlaps,inclusions

def automaton(H):
    prefixes={h[:j] for h in H for j in range(len(h))}
    states=[(i,()) for i in range(3)]; index={s:i for i,s in enumerate(states)}
    edges=[]
    for v,w in states:
        row=[]
        for a in A[v]:
            u=w+(a,)
            if any(u[-len(h):]==h for h in H): continue
            suffix=max((p for p in prefixes if not p or u[-len(p):]==p),key=len)
            state=(dst[a],suffix)
            if state not in index:
                index[state]=len(states); states.append(state)
            row.append(index[state])
        require(row,'normal word has no right extension')
        edges.append(row)
    return states,edges

def mm(A,B):
    return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]

def hilbert_check(states,edges):
    M=[[0,3,0],[0,0,4],[6,0,0]]; Mt=list(map(list,zip(*M)))
    Z=[[0]*3 for _ in range(3)]; I=[[int(i==j) for j in range(3)] for i in range(3)]
    counts=[[int(i==j) for j in range(len(states))] for i in range(3)]
    H=[Z,Z,Z]; B=[[int(v==j) for j in range(3)] for v,w in states]
    # A direct sum of the s-state DFA and the 9-dimensional Euler recurrence
    # has dimension s+9. Hence equality of its first s+9 outputs proves equality forever.
    for n in range(len(states)+9):
        actual=mm(counts,B)
        if n==0: expected=I
        else:
            a,b,c=mm(H[-1],M),mm(H[-2],Mt),H[-3]
            expected=[[a[i][j]-b[i][j]+c[i][j] for j in range(3)] for i in range(3)]
        require(actual==expected,f'Hilbert mismatch at length {n}')
        H.append(expected)
        nxt=[[0]*len(states) for _ in range(3)]
        for i,row in enumerate(counts):
            for j,c in enumerate(row):
                for k in edges[j]: nxt[i][k]+=c
        counts=nxt
    return len(states)+9

def main():
    filename = sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'certificates/id204.json'
    H,G=load_rules(filename)
    print(f'Ideal membership over Z: {len(G)} monic rules; all 13 cyclic derivatives included')
    o,i=ambiguities(H,G)
    print(f'All critical ambiguities reduced to zero over Z: {o} overlaps, {i} inclusions')
    states,edges=automaton(H)
    print(f'Forward DFA: {len(states)} reachable states, {sum(map(len,edges))} transitions; all extend')
    n=hilbert_check(states,edges)
    print(f'Exact Hilbert agreement: {n} coefficients per corner, lengths 0..{n-1}; Cayley-Hamilton applies')
    print('PASS (finite certificate only; regularity follows from the mathematical criterion)')

if __name__=='__main__': main()
