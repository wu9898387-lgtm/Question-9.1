"""Check the independent source construction in section 0 of review.md."""
from validate_q import graph,triconnected,covers
from collections import defaultdict

def template(src):
    rows={}
    share=defaultdict(list)
    for ri,t in enumerate(src):
        assert len(t)==len(set(t))==3
        for k in range(3):
            for j in range(3):
                z=[('p',ri,k,j,x) for x in t]
                rows[j,('r',ri,k)]=z
                for x,v in zip(t,z):
                    share[x,j].append(v)
    for x in set(y for y,j in share):
        w=len(share[x,0])
        for i in range(w):
            for side in [0,1]:
                key=(x,i,side)
                for j in range(3):
                    z=share[x,j][(i-j*side)%w]
                    rows[(j+side+1)%3,('e',key)]=[z,('u',key),('v',key)]
    return rows

def test(src):
    H=template(src)
    E=defaultdict(list)
    for (j,key),t in H.items():
        assert len(t)==len(set(t))==3
        for v in t:E[v].append(j)
    assert len(H)==len(E)==63*len(src)
    assert all(sorted(t)==[0,1,2] for t in E.values())
    A=graph(H)
    assert all(len(t)==3 for t in A)
    triconnected(A)
    print('rows in, rows out, 3-connected:',len(src),len(H),True)
    if len(src)==1:
        n=sum(1 for _ in covers(H))
        assert n==3*2**12
        print('exact count on 63 variables:',n)

if __name__=='__main__':
    test([(1,2,3)])
    test([(1,2,3),(3,4,5),(5,6,7)])
    test([(0,1,2),(0,1,3),(0,2,3),(1,2,3)])
    print('PASS')
