"""R369: symbolic nonvanishing checks + finite diagnostics, not a finite-field proof of universality."""
import itertools as it
import random
from collections import Counter
if not __debug__:
    raise SystemExit('Do not disable assertions')

def parity(p):
    return (-1)**sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))

def unit(i,j):
    return tuple(int(k==3*i+j) for k in range(9))
zero=(0,)*9

def add(*xs):
    return tuple(map(sum,zip(*xs)))
def sub(x,y):
    return tuple(a-b for a,b in zip(x,y))
def det_monomial(entries):
    n=len(entries); terms=Counter()
    for p in it.permutations(range(n)):
        terms[add(*(entries[i][p[i]] for i in range(n)))]+=parity(p)
    assert len(terms)==len(list(it.permutations(range(n))))
    assert set(terms.values()) <= {-1,1}
    return terms
count=0
for n in (1,2,3):
    for I in it.combinations(range(3),n):
        for J in it.combinations(range(3),n):
            det_monomial([[unit(i,j) for j in J] for i in I]);count+=1
for transpose in (False,True):
    def u(i,j): return unit(j,i) if transpose else unit(i,j)
    for i in range(3):
        k,l=[j for j in range(3) if j!=i]
        det_monomial([[zero,sub(u(i,j),u(k,j)),sub(u(i,j),u(l,j))] for j in range(3)])
        count+=1
print('symbolic determinants, distinct monomials with coefficients +/-1:',count)

def echelon(rows,p,n=None):
    basis={}
    for row in rows:
        v=[x%p for x in row]
        for i in range(len(v)):
            if not v[i]: continue
            if i not in basis:
                a=pow(v[i],-1,p);basis[i]=[(x*a)%p for x in v];break
            a=v[i];b=basis[i]
            for j in range(i,len(v)):v[j]=(v[j]-a*b[j])%p
    return basis

def rank(rows,p):return len(echelon(rows,p))
def nullvec(rows,p,n):
    b=echelon(rows,p);free=next(i for i in range(n) if i not in b);v=[0]*n;v[free]=1
    for i in sorted(b,reverse=True):v[i]=-sum(b[i][j]*v[j] for j in range(i+1,n))%p
    assert all(sum(x*y for x,y in zip(r,v))%p==0 for r in rows)
    return v

def matrix_ok(M,p):
    for n in (1,2,3):
        for I in it.combinations(range(3),n):
            for J in it.combinations(range(3),n):
                if rank([[M[i][j] for j in J] for i in I],p)!=n:return False
    for N in (M,list(map(list,zip(*M)))):
        for i in range(3):
            k,l=[j for j in range(3) if j!=i]
            if rank([[1,N[i][j]*pow(N[k][j],-1,p),N[i][j]*pow(N[l][j],-1,p)] for j in range(3)],p)!=3:return False
    return True

def diagnose(M,p):
    I=range(3);K=range(4)
    e=[[int(i==j) for i in I] for j in I]+[[M[i][j] for i in I] for j in I]
    f=[[-M[i][j] for j in I] for i in I]+[[int(i==j) for i in I] for j in I]
    P=[[[x*y%p for y in b] for x in a] for a,b in zip(e,f)]
    B=[[[((int(i==a)-int(i==2))*(int(j==b)-int(j==2))*pow(M[i][j],-1,p))%p for j in I] for i in I] for a in range(2) for b in range(2)]
    def pairing(Q,T):return sum(Q[i][j]*T[i][j] for i in I for j in I)%p
    assert all(pairing(Q,T)==0 for Q in P for T in B)
    assert rank([[Q[i][j] for i in I for j in I] for Q in P[:5]],p)==5
    assert all(sum(Q[i][j] for Q in P)%p==0 for i in I for j in I)
    # The tangent map to Hom(D, V/D) in the basis p_0,...,p_4 and four B functionals.
    cols=[]
    for typ in range(3):
        for a,b in it.product(I,repeat=2):
            deltas=[]
            for s in range(5):
                if typ==0: Q=[[int(i==a)*P[s][b][j] for j in I] for i in I]
                elif typ==1:Q=[[int(j==a)*P[s][i][b] for j in I] for i in I]
                else:Q=[[int(i==a and j==b)*(int(s==3+b)-int(s==a)) for j in I] for i in I]
                deltas += [pairing(Q,T) for T in B]
            cols.append(deltas)
    assert rank(cols,p)==20
    # Coefficient tensor is T[i,j,k]=B[k][i][j]. Build all 450 relation rows independently.
    dims=(3,3,4,3,3);paths=list(it.product(*(range(d) for d in dims)));idx={w:i for i,w in enumerate(paths)}
    rel=[]
    for s in range(4):
        others=[q for q in range(5) if q not in (s,s+1)]
        for fixed in it.product(*(range(dims[q]) for q in others)):
            w=[0]*5
            for q,v in zip(others,fixed):w[q]=v
            for k in range((4,3,3,4)[s]):
                row=[0]*324
                for u,v in it.product(range(dims[s]),range(dims[s+1])):
                    w[s]=u;w[s+1]=v
                    row[idx[tuple(w)]]=(B[k][u][v] if s in (0,3) else B[v][k][u] if s==1 else B[u][v][k])
                rel.append(row)
    assert len(rel)==450
    dual=[]
    for a,b in it.permutations(range(6),2):
        U=[[sum(B[k][i][j]*f[a][j] for j in I) for k in K] for i in I]
        V=[[sum(B[k][i][j]*e[b][i] for i in I) for k in K] for j in I]
        z=nullvec(U+V,p,4)
        dual.append([P[a][i][j]*z[k]*P[b][l][m]%p for i,j,k,l,m in paths])
    assert rank(dual,p)==30
    assert all(sum(x*y for x,y in zip(d,r))%p==0 for d in dual for r in rel)
    rr=rank(rel,p);assert rr<=294
    print('p=%d M=%s tangent=20 dual=30 relation rank=%d quotient=%d'%(p,M,rr,324-rr))

# Independent count of weighted dg words by endpoint and cohomological degree.
from collections import defaultdict
arrows=[]
for i,a in enumerate((3,3,4)):
    j=(i+1)%3
    arrows.extend([(i,j,1,0,a),(j,i,2,-1,a),(i,i,3,-2,1)])
counts=[defaultdict(int) for _ in range(6)];counts[0][(0,0)]=1
for w in range(6):
    for (i,d),v in counts[w].items():
        for a,b,h,e,m in arrows:
            if i==a and w+h<=5:counts[w+h][(b,d+e)]+=v*m
sizes=[counts[5][(2,d)] for d in range(-3,1)]
assert sizes==[8,163,450,324] and -sizes[0]+sizes[1]-sizes[2]+sizes[3]==29
print('dg dimensions:',sizes,'Euler: 29')

rng=random.Random(369)
for p in (7,11,13,17,101):
    for _ in range(100000):
        M=[[rng.randrange(1,p) for j in range(3)] for i in range(3)]
        if matrix_ok(M,p):break
    else:raise RuntimeError('no good finite diagnostic point')
    diagnose(M,p)
print('PASS; symbolic nonvanishing is all-characteristic; finite diagnostics are not the universal proof.')
