#!/usr/bin/env python3
"""Finite all-characteristic certificate for a (3,4,5) tensor. Python stdlib only.
Checks rational ranks and a unit maximal minor for every rank that must persist
in all fields; rational inclusions become integral by the unit-minor criterion.
"""
import json,itertools,sys
from fractions import Fraction
from pathlib import Path
if not __debug__:raise RuntimeError('optimization forbidden')
def check(ok,msg):
 if not ok:raise ValueError(msg)
def rank(rows,k):
 A=[list(map(Fraction,r)) for r in rows];p=0
 for j in range(k):
  h=next((h for h in range(p,len(A)) if A[h][j]),None)
  if h is None:continue
  A[p],A[h]=A[h],A[p];u=A[p][j];A[p]=[x/u for x in A[p]]
  for h in range(p+1,len(A)):
   u=A[h][j]
   if u:A[h]=[x-u*y for x,y in zip(A[h],A[p])]
  p+=1
 return p
def det(A):
 n=len(A);A=[list(r) for r in A];d=1;prev=1
 for j in range(n-1):
  h=next((h for h in range(j,n) if A[h][j]),None)
  if h is None:return 0
  if h!=j:A[j],A[h]=A[h],A[j];d=-d
  u=A[j][j]
  for h in range(j+1,n):
   for l in range(j+1,n):
    v=A[h][l]*u-A[h][j]*A[j][l];check(v%prev==0,'Bareiss division');A[h][l]=v//prev
   A[h][j]=0
  prev=u
 return d*A[-1][-1] if n else 1
def unit(k):return tuple(tuple(int(i==j) for i in range(k)) for j in range(k))
def verify(D):
 n=D['dimensions'];sup=D['support'];cs=D['coeff'];check(n==[3,4,5],'dimensions');check(len(sup)==len(cs)==len(set(map(tuple,sup)))==15,'support count');check(all(type(c) is int and abs(c)==1 for c in cs),'coefficients');check(all(len(t)==3 and all(type(a) is int and 0<=a<n[i] for i,a in enumerate(t)) for t in sup),'support indices')
 def basis(rows,k):
  check(all(len(v)==k and all(type(x) is int for x in v) for v in rows),'bad vector');return tuple(map(tuple,rows))
 def mul(i,u,v):
  j=(i+1)%3;k=(i+2)%3;w=[0]*n[k]
  for t,c in zip(sup,cs):w[t[k]]+=c*u[t[i]]*v[t[j]]
  return tuple(w)
 def im(i,U):return tuple(mul(i,u,v) for u in U for v in unit(n[(i+1)%3]))
 stable={};minor_counts=0
 def uniform(rows,k,label):
  nonlocal minor_counts
  r=rank(rows,k);minor_counts+=1
  if r:
   for I in itertools.combinations(range(len(rows)),r):
    for J in itertools.combinations(range(k),r):
     if abs(det([[rows[i][j] for j in J] for i in I]))==1:break
    else:continue
    break
   else:raise ValueError('no unit maximal minor: '+str(label))
  return r
 E=[];F=[{()} for i in range(3)]
 for i,U,J,a,C in D['edges']:
  check(type(i) is int and 0<=i<3,'vertex');j=(i+1)%3
  U,J,C=basis(U,n[i]),basis(J,n[i]),basis(C,n[j]);a=basis([a],n[i])[0]
  check(U and U not in F[i],'duplicate U');F[i].add(U);E.append((i,U,J,a,C))
 for i in range(3):
  check(unit(n[i]) in F[i],'missing full space');k=(i+2)%3
  for U in sorted(F[i]):
   check(uniform(U,n[i],('basis',i,U))==len(U),'dependent U')
   stable[i,U]=uniform(im(i,U),n[k],('image',i,U))
  check(stable[i,unit(n[i])]==n[k],'not generated in degree one')
 for e,(i,U,J,a,C) in enumerate(E):
  j=(i+1)%3;k=(i+2)%3
  check(J in F[i] and C in F[j] and C,'missing predecessor/colon')
  check(len(U)==len(J)+1,'cover dimension')
  check(uniform(J+(a,),n[i],('cover',e))==len(U) and rank(U+J+(a,),n[i])==len(U),'cover')
  B=im(i,J);r=stable[i,U]-stable[i,J]
  check(len(C)==n[j]-r,'degree one colon dimension')
  check(rank(B+tuple(mul(i,a,v) for v in C),n[k])==stable[i,J],'degree one colon inclusion')
  V=im(j,C);check(stable[j,C]==n[i]-(not J),'degree two colon dimension')
  if not J:check(all(sum(x*y for x,y in zip(a,v))==0 for v in V),'degree two colon inclusion')
 return dict(status='PASS',field='all',dimensions=n,terms=len(sup),family_sizes=list(map(len,F)),edges=len(E),colon_equalities=4*len(E),uniform_rank_checks=minor_counts)
if __name__=='__main__':
 p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'certificates/345_signed.json'
 print(json.dumps(verify(json.loads(p.read_text())),ensure_ascii=False))
