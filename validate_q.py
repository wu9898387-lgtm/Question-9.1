"""Independent check of the K3,3 calibration and the size bound's matrix seed.
Python >=3.10. No SAT library or files needed.
"""
from itertools import product
from collections import deque,Counter
from math import prod

def mul(A,B):
    a,b,c,d=A
    e,f,g,h=B
    return (a*e+b*g,a*f+b*h,c*e+d*g,c*f+d*h)

def pingpong(L):
    I=(1,0,0,1)
    R=[(a,1-a*a,1,-a) for a in [-3,0,3]]
    assert all(mul(r,r)==I for r in R)
    m=11**L+2
    front=[(I,None)]
    total=0
    for _ in range(L):
        front=[(mul(S,r),j) for S,i in front for j,r in enumerate(R) if j!=i]
        for T,_ in front:
            assert any((a-b)%m for a,b in zip(T,I))
        total+=len(front)
    return total

def host():
    # A small 7-sheeted cover for testing the r=4 calibration only.
    return {(i,x):[(j,(x+d)%7) for j,d in enumerate(D)]
            for i,D in enumerate(((0,0,0),(0,1,2),(0,3,6))) for x in range(7)}

def graph(rows):
    ids={}
    def key(p):
        return ids.setdefault(p,len(ids))
    edges=[]
    for r,vs in rows.items():
        for v in vs:
            edges.append((key((0,r)),key((1,v))))
    A=[set() for _ in ids]
    for u,v in edges:A[u].add(v);A[v].add(u)
    return A

def girth(A):
    best=len(A)+1
    for s in range(len(A)):
        D={s:0}
        q=deque([s])
        while q:
            u=q.popleft()
            for v in A[u]:
                if v in D:
                    if D[v]>=D[u]:
                        best=min(best,D[u]+D[v]+1)
                else:
                    D[v]=D[u]+1
                    q.append(v)
    return best

def triconnected(A):
    # Deleting one vertex leaves a connected graph without articulation points.
    n=len(A)
    for off in range(n):
        seen={}
        def visit(u,p):
            seen[u]=val=len(seen)
            low=val
            sons=0
            for v in A[u]:
                if v==off or v==p:continue
                if v not in seen:
                    sons+=1
                    cand=visit(v,u)
                    assert p==-1 or cand<val
                    low=min(low,cand)
                else:
                    low=min(low,seen[v])
            assert p!=-1 or sons<=1
            return low
        visit(int(off==0),-1)
        assert len(seen)==n-1

def validate(rows):
    E={}
    for (a,tag),triple in rows.items():
        assert len(triple)==len(set(triple))==3
        for v in triple:E.setdefault(v,[]).append(a)
    assert all(sorted(t)==[0,1,2] for t in E.values())
    A=graph(rows)
    assert all(len(S)==3 for S in A)
    assert girth(A)==8
    triconnected(A)
    return len(A)

def covers(rows):
    col={}
    for j,r in enumerate(rows.values()):
        for v in r:col[v]=col.get(v,0)|(1<<j)
    incid=[[(v,col[v]) for v in t] for t in rows.values()]
    def dfs(avail,S):
        if not avail:
            yield frozenset(S)
            return
        a=avail
        best=()
        while a:
            b=a&-a
            a^=b
            opts=[(v,m) for v,m in incid[b.bit_length()-1] if m&avail==m]
            if not opts:return
            if not best or len(opts)<len(best):best=opts
            if len(best)==1:break
        for v,m in best:
            yield from dfs(avail^m,[*S,v])
    yield from dfs((1<<len(rows))-1,[])

def calibrator(H):
    # Three row modules labelled j, and three variable modules labelled i.
    # Their connecting edges use the Latin square colour c=(i+j) mod 3.
    out={}
    for j in range(3):
        for (a,x),t in H.items():
            if (a,x)==(0,0):continue
            out[(a+j)%3,("row",j,a,x)]=[("r",j,v) for v in t]
    for i in range(3):
        for (a,x),t in H.items():
            out[a,("var",i,a,x)]=[("v",i,v) if v!=(0,0) else
                                   ("r",a,((i+a)%3,0)) for v in t]
    return out

def check():
    print("reduced matrix words up to length 14:",pingpong(14))
    H=host()
    print("host vertex count:",validate(H))
    solutions=list(covers(H))
    alpha=[sum((j,0) in S for S in solutions) for j in range(3)]
    beta=[len(solutions)-alpha[0],alpha[0]]
    assert min(alpha+beta)>0 and sum(alpha)==len(solutions)
    D=prod(alpha)*beta[0]**2*beta[1]
    print("alpha:",alpha,"beta:",beta,"D:",D)
    M=calibrator(H)
    print("calibrator vertex count:",validate(M))
    C=Counter()
    for S in covers(M):
        z=[tuple(i for i in range(3) if ("r",j,((i+j)%3,0)) in S)
           for j in range(3)]
        assert len(set(z))==len(z[0])==1
        C[z[0][0]]+=1
    assert C==Counter({i:D for i in range(3)})
    print("independent counts by source true bit:",dict(sorted(C.items())))
    print("PASS")
if __name__=="__main__":check()
