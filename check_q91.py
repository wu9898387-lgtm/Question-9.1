"""Independent finite checks for Q9.1.md (Python 3.10+, no dependencies).
Uses cyclic covers where they are smaller than the existence proof.
The three proper edge colors are found by repeated bipartite matching.
"""
import sys
from itertools import product
from functools import lru_cache
import json


def lift(sheets,a,b,c):
    return [tuple(j*sheets+(i+d)%sheets for j,d in enumerate(shifts))
            for shifts in [(0,0,0),(0,1,a),(0,b,c)] for i in range(sheets)]


def graph(rows, colors):
    n=len(rows)
    adj=[[] for _ in range(2*n)]
    for i,row in enumerate(rows):
        assert len(row)==len(set(row))==3
        for x in row:
            assert 0<=x<n
            adj[x].append(i+n)
            adj[i+n].append(x)
    for x in range(n):
        assert sorted(colors[i-n] for i in adj[x])==[0,1,2]
    return adj


def girth(A, omit=None):
    best=len(A)+1
    for start in range(len(A)//2):
        if start==omit: continue
        seen={start}
        active=[start]
        for depth in range(1,best//2+1):
            if depth*2>=best or not active: break
            new=[v for u in active for v in A[u] if v not in seen and v!=omit]
            if len(set(new))!=len(new):
                best=2*depth
                break
            seen.update(new)
            active=new
    return best


def check_three(A):
    # After deletion of any one vertex, check connectivity and no cut vertex.
    n=len(A)
    sys.setrecursionlimit(max(sys.getrecursionlimit(),n*2+10))
    for omit in range(n):
        num=[0]*n
        time=0
        def visit(x,parent):
            nonlocal time
            time+=1
            num[x]=low=time
            children=0
            for y in A[x]:
                if y==omit or y==parent: continue
                if num[y]:
                    if num[y]<low: low=num[y]
                else:
                    sub=visit(y,x)
                    assert parent<0 or sub<num[x]
                    children+=1
                    if sub<low: low=sub
            assert parent>=0 or children<=1
            return low
        visit(int(omit==0),-1)
        assert time==n-1


def exact(rows,n,forced):
    # A variable set to 1 occupies every incident row once.
    sys.setrecursionlimit(max(sys.getrecursionlimit(),5*n+100))
    cover=[0]*n
    for i,r in enumerate(rows):
        for x in r: cover[x]|=1<<i
    rem=(1<<len(rows))-1
    for x,b in forced.items():
        if b:
            if rem&cover[x]!=cover[x]: return 0
            rem^=cover[x]
    opts=[[cover[x] for x in row if x not in forced] for row in rows]
    @lru_cache(None)
    def rec(R):
        if not R: return 1
        w=R
        k=4
        while w:
            u=w&-w
            w^=u
            avail=[m for m in opts[u.bit_length()-1] if m&R==m]
            if not avail: return 0
            if len(avail)<k:
                k=len(avail)
                best=avail
            if k==1: break
        return sum(rec(R^m) for m in best)
    ans=rec(rem)
    rec.cache_clear()
    return ans


def signatures(H,t):
    # q = variable 0 and p = row 0.
    N=len(H)
    V={}
    W={}
    for bits in product((0,1),repeat=3):
        rows=[tuple(x if x else N+i//t for x in r) for i,r in enumerate(H)]
        V[bits]=exact(rows,N+3,{N+i:b for i,b in enumerate(bits)})
        W[bits]=exact(H[1:],N,dict(zip(H[0],bits)))
    assert all((z>0)==(len(set(u))==1) for u,z in V.items())
    assert all((z>0)==(sum(u)==1) for u,z in W.items())
    A=[V[(i,)*3] for i in (0,1)]
    B=[W[tuple(int(j==i) for j in range(3))] for i in range(3)]
    assert sum(A)==sum(B)==exact(H,N,{})
    return V,W,A,B


def edge_order(S):
    # Reorder each row by the three edge colors from disjoint matchings.
    used=set()
    ret=[[] for _ in S]
    for c in range(3):
        match={}
        def add(i,seen):
            for x in S[i]:
                if x in seen or (i,x) in used: continue
                seen.add(x)
                if x not in match or add(match[x],seen):
                    match[x]=i
                    return True
            return False
        for i in range(len(S)):
            assert add(i,set())
        for x,i in match.items():
            used.add((i,x))
            ret[i].append(x)
    assert all(len(set(col))==len(S) for col in zip(*ret))
    return ret


def expand(S,H):
    n=len(S)
    m=len(H)
    t=m//3
    k=n//3
    out=[]
    colors=[]
    # First n components are copies of H-q. Assign m-1 private IDs each.
    # Last n components are copies of H-p. Assign m variable IDs each.
    remote={}
    for i,row in enumerate(S):
        c=i//k
        offset=n*(m-1)+i*m
        for edge_color,x in enumerate(row):
            remote[x,c]=offset+H[0][edge_color]
        for j in range(1,m):
            out.append(tuple(offset+v for v in H[j]))
            colors.append((j//t+c)%3)
    for x in range(n):
        for i,r in enumerate(H):
            c=i//t
            out.append(tuple(x*(m-1)+v-1 if v else remote[x,c] for v in r))
            colors.append(c)
    return out,colors


def exhaustive_interfaces(S,V,W):
    # Enumerate every assignment of the n source variables using the two
    # independently computed terminal tables. No multiplicity formula here.
    n=len(S)
    k=n//3
    total=0
    for bits in product((0,1),repeat=n):
        z=1
        for b in bits: z*=V[(b,b,b)]
        for r in S:
            z*=W[tuple(bits[x] for x in r)]
        total+=z
    return total


def run():
    cases={8:(7,2,3,6),10:(19,4,8,13),12:(30,8,14,10)}
    # Positive and negative sources. S_yes has three solutions.
    S_yes=lift(3,2,2,1)
    S_no=[(0,4,8),(1,2,7),(3,5,6),(4,5,7),(0,1,3),
          (2,6,8),(1,2,4),(0,5,8),(3,6,7)]
    assert exact(S_yes,len(S_yes),{})==3
    assert exact(S_no,len(S_no),{})==0
    report={}
    for g,(t,a,b,c) in cases.items():
        H=lift(t,a,b,c)
        G=graph(H,[i//t for i in range(3*t)])
        check_three(G)
        assert girth(G)==girth(G,0)==g
        V,W,A,B=signatures(H,t)
        D=A[0]**2*A[1]*B[0]*B[1]*B[2]
        rec={'sheets':t,'A':A,'B':B,'D':D}
        for label,src in [('source',S_yes),('negative',S_no),('calibration',lift(1,0,0,0))]:
            S=edge_order(src)
            check_three(graph(S,[i//(len(S)//3) for i in range(len(S))]))
            rows,colors=expand(S,H)
            G=graph(rows,colors)
            assert girth(G)==g
            check_three(G)
            Z=exhaustive_interfaces(S,V,W)
            assert Z==exact(S,len(S),{})*D**(len(S)//3)
            raw=exact(rows,len(rows),{})
            assert raw==Z
            rec[label]={'order':len(G),'interface_count':Z,'raw_exact_cover':raw}
        assert rec['calibration']['interface_count']==3*D
        report[g]=rec
    print(json.dumps(report,indent=2))

if __name__=='__main__': run()
