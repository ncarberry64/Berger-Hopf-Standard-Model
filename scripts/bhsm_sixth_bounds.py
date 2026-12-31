"""Rational bounds for the signs of the saved cycle contrast polynomials."""
from fractions import Fraction as F
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems.sixth_contrast import BASES
import numpy as np


def lower_polynomial(M,k,launch):
    """Termwise phase bound with exact binary inputs and an L1 complex bound."""
    labels=BASES[k]
    b.require(np.array_equal(M,M.conj().T),"Hermitian contrast form")
    terms={}
    for i,p in enumerate(labels):
        for j,q in enumerate(labels):
            entry=M[i,j]
            factor=F(float(entry.real)) if i==j else -abs(F(float(entry.real)))-abs(F(float(entry.imag)))
            u=p+q
            key=u.count(2),u.count(3)
            terms[key]=terms.get(key,0)+factor*prod(F(float(launch[t-1])) for t in u)
    return terms


def cells(terms,n):
    """Use exact extrema for every signed monomial on each positive rectangle."""
    def powers(start,end):
        return [[(F(start*n+(end-start)*j,100*n))**i for i in range(7)] for j in range(n+1)]
    x,y=powers(68,104),powers(55,121)
    for i in range(n):
        for j in range(n):
            yield sum(c*x[i+(c<0)][r]*y[j+(c<0)][s] for (r,s),c in terms.items())


def bound(parts,n):
    a,b4,c=[list(cells(p,n)) for p in parts]
    # Divide out the positive common squared amplitude. The remaining
    # quadratic is minimized analytically over nonnegative squared amplitude.
    ratios=[1-min(0,y)**2/(4*x*z) if x>0 and z>0 else F(-1)
            for x,y,z in zip(a,b4,c)]
    low=min(ratios)
    return dict(subdivisions=n,lower=[float(min(v)) for v in (a,b4,c)],
                worst_cell=divmod(ratios.index(low),n),all_positive=bool(low>0),
                floor_ppm=int(low*1000000//1),unresolved=sum(r<=0 for r in ratios))


def main():
    args=b.arguments(__doc__)
    data,_,h=b.read("contrast")
    primary,_,h2=b.read("mean21")
    launch=64*primary["launch"]
    report={}
    pack=dict(launch=launch)
    for tag in ("moving","without_fifth"):
        for name in ("charge","em","shear"):
            key=tag+"_"+name
            parts=[lower_polynomial(data[f"{key}_change_{2*k}"],k,launch) for k in (1,2,3)]
            report[key]=[bound(parts,n) for n in (12,24,48)]
            print(key,report[key][-1],flush=True)
            pack[key]=np.array(
               [[k,r,s,float(c)] for k,p in enumerate(parts,1) for (r,s),c in p.items()])
    digest=b.sha256((h+h2).encode()).hexdigest()
    b.save("bounds",digest,pack,report,dict(v=[.68,1.04],w=[.55,1.21],
             meaning="Rational enclosure of archived binary matrices, no truncation bound"),args.write)


if __name__=="__main__":
    main()
