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
    assert len(I)==3 and all(I), '添字集合が不正'
    assert len(S)==len(set(S)), '支持に重複'
    assert all(len(w)==3 and all(w[i] in I[i] for i in range(3)) for w in S), '支持の添字が範囲外'
    assert all({w[i] for w in S}==I[i] for i in range(3)), '未使用添字'
    assert all(len({(w[i],w[j]) for w in S})==len(S) for i,j in [(0,1),(1,2),(2,0)]), '部分Latin条件'
    a,z,ls=rec['bridge']; Ls=list(map(set,ls))
    assert a in I[0] and z in I[1] and Ls, '橋の添字または許容リスト'
    assert all(L and L<=I[0]-{a} for L in Ls), '許容Lが不正'
    assert not any(w[0]==a and w[1]==z for w in S), '橋の禁止対'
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
        i=row['i']; assert i in range(3), '辺番号'
        U=frozenset(row['U']); assert U and U<=I[i] and U not in F[i], '状態が空・範囲外・重複'
        assert len(U)==len(row['U']), '状態内の重複'
        F[i].add(U)
    for i in range(3):assert frozenset(I[i]) in F[i], '全状態が欠落'
    for L in Ls:
        H=I[0]-L; assert frozenset(H) in F[0] and B(0,H)==I[2], 'H_Lの所属または積像'
    for row in rec['steps']:
        i=row['i']; U,J,D=map(set,(row['U'],row['J'],row['D'])); x=row['x']; j=(i+1)%3
        assert len(J)==len(row['J']) and len(D)==len(row['D']), '前段またはcolonの重複' + f" (i={i}, U={sorted(U)})"
        assert x in U and x not in J and U==J|{x}, '一元追加条件' + f" (i={i}, U={sorted(U)})"
        assert frozenset(J) in F[i] and D and frozenset(D) in F[j], '前段・colonの所属または非空性' + f" (i={i}, U={sorted(U)})"
        # y belongs to the colon iff xy is zero or xy belongs to B_i(J).
        assert D=={y for y in I[j] if (x,y) not in P[i] or P[i][x,y] in B(i,J)}, 'colon等式' + f" (i={i}, U={sorted(U)})"
        assert B(j,D)==(I[i] if J else I[i]-{x}), '必要積像等式' + f" (i={i}, U={sorted(U)})"
        if i==1 and x==z:assert B(i,J)==B(i,U), '橋追加の積像不変性' + f" (i={i}, U={sorted(U)})"
        if i==2:assert all(D&({a}|L) for L in Ls), 'Y段階の橋交差条件' + f" (i={i}, U={sorted(U)})"
    return len(rec['steps'])

def verify(records):
    assert [(r['dimensions'],r['bridge']) for r in records]==EXPECTED, '開始例の寸法・橋指定'
    return [check(r) for r in records]

def main():
    path=Path(__file__).resolve().parents[1]/'certificates/bridge_direct.json'
    records=json.loads(path.read_text()); counts=verify(records)
    for r,c in zip(records,counts):print(r['dimensions'], 'PASS',c,'nonempty states')
    print('PASS',sum(counts),'steps;',sum(len(r['bridge'][2]) for r in records),'bridge choices')
if __name__=='__main__':main()
