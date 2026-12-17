#!/usr/bin/env python3
"""Direct coordinate certificates; no search, no external dependencies."""
import json
from pathlib import Path
if not __debug__: raise SystemExit('Run without Python optimization')

EXPECTED = [([3,6,5], [0,2,[[2]]]), ([3,7,5], [2,3,[[1],[0,1]]]),
            ([4,8,4], [0,0,[[1,3]]]), ([4,7,4], [0,3,[[1,2]]]),
            ([5,9,4], [4,6,[[0,2,3]]])]

def check(rec):
    I=[set(range(n)) for n in rec['dimensions']]
    S=[tuple(w) for w in rec['support']]
    assert len(I)==3 and all(I), 'invalid index sets'
    assert len(S)==len(set(S)), 'duplicate support triple'
    assert all(len(w)==3 and all(w[i] in I[i] for i in range(3)) for w in S), 'support index out of range'
    assert all({w[i] for w in S}==I[i] for i in range(3)), 'unused index'
    assert all(len({(w[i],w[j]) for w in S})==len(S) for i,j in [(0,1),(1,2),(2,0)]), 'partial Latin condition'
    a,z,ls=rec['bridge']; Ls=list(map(set,ls))
    assert a in I[0] and z in I[1] and Ls, 'bridge indices or admissible lists'
    assert all(L and L<=I[0]-{a} for L in Ls), 'invalid admissible L'
    assert not any(w[0]==a and w[1]==z for w in S), 'forbidden bridge pair'
    # N_i(x) = set of last coordinates of the rotated support triples.
    N=[{x:set() for x in I[i]} for i in range(3)]
    P=[{} for _ in I]
    for w in S:
        for i in range(3):
            x,y,v=w[i],w[(i+1)%3],w[(i+2)%3]
            N[i][x].add(v); P[i][x,y]=v
    def B(i,U):return set().union(*(N[i][x] for x in U))
    F=[{frozenset()} for _ in I]
    for row in rec['steps']:
        i=row['i']; assert i in range(3), 'edge index'
        U=frozenset(row['U']); assert U and U<=I[i] and U not in F[i], 'empty, out-of-range, or duplicate state'
        assert len(U)==len(row['U']), 'duplicate index within state'
        F[i].add(U)
    for i in range(3):assert frozenset(I[i]) in F[i], 'missing full state'
    for L in Ls:
        H=I[0]-L; assert frozenset(H) in F[0] and B(0,H)==I[2], 'membership or product image of H_L'
    for row in rec['steps']:
        i=row['i']; U,J,D=map(set,(row['U'],row['J'],row['D'])); x=row['x']; j=(i+1)%3
        assert len(J)==len(row['J']) and len(D)==len(row['D']), 'duplicate index in predecessor or colon' + f" (i={i}, U={sorted(U)})"
        assert x in U and x not in J and U==J|{x}, 'one-element extension condition' + f" (i={i}, U={sorted(U)})"
        assert frozenset(J) in F[i] and D and frozenset(D) in F[j], 'predecessor or colon membership or nonemptiness' + f" (i={i}, U={sorted(U)})"
        # In composition order, y belongs to the colon iff yx is zero or yx belongs to B_i(J).
        assert D=={y for y in I[j] if (x,y) not in P[i] or P[i][x,y] in B(i,J)}, 'colon equality' + f" (i={i}, U={sorted(U)})"
        assert B(j,D)==(I[i] if J else I[i]-{x}), 'required product-image equality' + f" (i={i}, U={sorted(U)})"
        if i==1 and x==z:assert B(i,J)==B(i,U), 'product image unchanged by bridge addition' + f" (i={i}, U={sorted(U)})"
        if i==2:assert all(D&({a}|L) for L in Ls), 'bridge intersection condition at Y-step' + f" (i={i}, U={sorted(U)})"
    return len(rec['steps'])

def verify(records):
    assert [(r['dimensions'],r['bridge']) for r in records]==EXPECTED, 'seed dimensions and bridge data'
    return [check(r) for r in records]

def main():
    path=Path(__file__).resolve().parents[1]/'certificates/bridge_direct.json'
    records=json.loads(path.read_text()); counts=verify(records)
    for r,c in zip(records,counts):
        # Report-only: nonempty states per family in the certificate cyclic order (X,Z,Y) = (I_0,I_1,I_2),
        # for comparison with the table of Section 7.3. Verification logic and return values are unchanged.
        by_dir=[sum(1 for row in r['steps'] if row['i']==i) for i in range(3)]
        print(r['dimensions'], 'PASS',c,'nonempty states;', '(X,Z,Y) = (%d,%d,%d)'%tuple(by_dir))
    print('PASS',sum(counts),'steps;',sum(len(r['bridge'][2]) for r in records),'bridge choices')
if __name__=='__main__':main()
