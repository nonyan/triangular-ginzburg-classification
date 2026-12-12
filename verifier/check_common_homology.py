"""Finite consistency checks, not a proof of general homological statements."""
from itertools import product
from functools import lru_cache
if not __debug__:
    raise RuntimeError('run without -O')

@lru_cache(None)
def compositions(q):
    if q == 0:
        return ((),)
    return tuple((n,)+s for n in (1,2,3) if n <= q for s in compositions(q-n))

def sign_exp(w):
    p=len(w)
    return (p-1)*(p-2)//2 + sum(sum(w[:l])-1 for l in range(1,p)) if p else 0

splits=0
for q in range(1,13):
    for w in compositions(q):
        p=len(w)
        for j,n in enumerate(w):
            for r in range(1,n):
                new=w[:j]+(r,n-r)+w[j+1:]
                # j is zero based; old reversed bar sign p-(j+1).
                old=p-j-1
                leibniz=sum(1-x for x in w[:j])+r-1
                assert (old+sign_exp(new)-sign_exp(w)-leibniz)%2==0
                splits+=1
print('bar split sign:',splits,'checks, q=1..12')

reversals=0
for p in range(2,21):
    s=lambda n:(n-1)*(n-2)//2
    for k in range(1,p):
        assert ((k-1)+s(p-1)-(p-k-1)-s(p))%2==0
        reversals+=1
print('opposite reduced bar sign:',reversals,'checks, p=2..20')

alphabet='xy'; pairs=tuple(''.join(w) for w in product(alphabet,repeat=2))
@lru_cache(None)
def words(n): return tuple(''.join(w) for w in product(alphabet,repeat=n))
def adj(w): return (w[i:i+2] for i in range(len(w)-1))
def basis(R,q,n):
    return {(u,v) for u in words(q-n) if all(a not in R for a in adj(u))
                  for v in words(n) if all(a in R for a in adj(v))}
def arrows(R,q,n):
    if n==0: return set()
    return {((u,v),(u+v[0],v[1:])) for u,v in basis(R,q,n)
              if all(a not in R for a in adj(u+v[0]))}
def dual(pair): u,v=pair; return v[::-1],u[::-1]
blocks=0; arrows_count=0
for bits in product((0,1),repeat=4):
    R={p for p,b in zip(pairs,bits) if b}
    Rdual={p[::-1] for p in pairs if p not in R}
    for q in range(1,9):
        for n in range(q+1):
            assert {dual(x) for x in basis(R,q,n)}==basis(Rdual,q,q-n)
            if n:
                E=arrows(R,q,n)
                assert {(dual(y),dual(x)) for x,y in E}==arrows(Rdual,q,q-n+1)
                arrows_count+=len(E);blocks+=1
print('monomial Koszul duality: 16 quadratic monomial algebras, q=1..8;',blocks,'differential blocks,',arrows_count,'nonzero entries')
print('PASS (finite diagnostic only)')
