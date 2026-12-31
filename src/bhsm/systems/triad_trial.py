"""Check the cubic vector field including all rapidly rotating terms."""
import numpy as np
from scipy import linalg
from scipy.integrate import solve_ivp
from . import triad, triad_stability as st
from .gap_metric import require

K,I,J = (np.abs(np.array(triad.TRIPLES))-1).T
PAIRS = [(i-1,j-1) for i,j in triad.PAIRS]


def tensor(rows,name):
    require(tuple(tuple(x['triple']) for x in rows)==triad.TRIPLES, "term ordering")
    return (np.array([x["rates"][name] for x in rows])@[1.,1j]).T.copy()


def form(z, coefficients):
    """Hermitian forms for the nonlinear power and linear power times norm squared."""
    h = np.zeros((6,6),complex)
    for target in range(3):
        for k,i,j,col in zip(K,I,J,coefficients[target],strict=True):
            h[PAIRS.index(tuple(sorted((k,target)))),PAIRS.index((i,j))] += col
    s = z.imag
    d = [s[i] if i==j else s[i]+s[j] for i,j in PAIRS]
    return (h+h.conj().T)/2,np.diag(d)


def local(z, coefficients):
    h,d = form(z,coefficients)
    lam = linalg.eigvalsh(h,d)[0]
    linear = -1j*z
    diff = linear[I]+linear[J]+linear[K].conj()-linear[:,None]
    require(np.min(abs(diff))>0,"divisors")
    return dict(min_divisor=np.min(abs(diff)),least_eigenvalue=lam,
                outward_radius=1/np.sqrt(-lam) if lam<0 else None)


def section(z,c,r,a):
    """Refine the section and compare the perturbation map to differenced turns."""
    linear = -1j*(z-st.CARRIERS)
    p = .5*np.log(a["averaged"][-1]["squares"])
    direction = a["running"]["direction"]
    def turn(x,t):
        return st._cycle(x,linear,c,t*r,direction)
    for level in (.25,.5,.75,1.):
        for _ in range(12):
            g,m,period,amp = turn(p,level)
            if max(abs(g)) < 2.e-11:
                break
            step = np.linalg.solve(m-np.eye(3),g)
            p -= step/max(1.,2*max(abs(step)))
        require(max(abs(g)) < 2.e-11,"phase section refinement")
    eps = 1.e-5
    fd = np.eye(3)+np.column_stack([(turn(p+e,1.)[0]-turn(p-e,1.)[0])/(2*eps)
                                    for e in eps*np.eye(3)])
    angles = np.linspace(0.,direction*2*np.pi,amp.shape[1])
    y = amp.astype(complex)
    y[0] *= np.exp(-1j*angles)
    ratios = np.stack([abs(st.coordinate_change(x,linear,c,r)/x) for x in y.T])
    return dict(period=period, initial=np.exp(p), gap=max(abs(g)),
                abs_multipliers=abs(np.linalg.eigvals(m)), difference=np.max(abs(fd-m)),
                coordinate_min=ratios.min(axis=0),coordinate_max=ratios.max(axis=0),
                sampled_min=amp.min(axis=1),sampled_max=amp.max(axis=1))


def fast(z, coefficients, seed, tol, turns=3):
    """All 54 coefficients, two fast phases and perturbations of the section point."""
    carrier = st.CARRIERS
    linear = -1j*(z-carrier)
    length = seed["period"]
    base = np.asarray(seed["initial"])
    phase = np.exp(1j*np.array([0.,np.pi/4])[:,None]*np.array([1.,-1.,0.]))
    shift = np.array([[1.,1.,1.],[1.01,.99,1.01]])
    launch = (phase[:,None,:]*shift[None,:,:]).reshape(-1,3).T.copy()
    samples = np.linspace(0.,turns*length,turns*2048+1)

    def vector(t,x):
        u = np.exp(-1j*t*carrier)*base
        b = x.reshape(3,-1)
        v = u[:,None]*b
        force = coefficients@(v[I]*v[J]*v[K].conj())
        return (linear[:,None]*b+force/u[:,None]).ravel()

    def guard(t,x):
        return 8.-max(abs(x))
    guard.terminal = True
    sol = solve_ivp(vector,(0.,samples[-1]),launch.ravel(),method="DOP853",
                    events=guard,t_eval=samples,rtol=tol,atol=tol*.01,max_step=.6)
    b = sol.y.reshape(3,-1,len(sol.t))*base[:,None,None]
    theta = np.unwrap(np.angle(b[2]**2*b[0].conj()*b[1].conj()),axis=1)
    require(np.max(abs(np.diff(theta,axis=1)))<.5,"resolve measured phase")
    err = np.log(abs(b[:,1::2,:])/abs(b[:,::2,:]))
    changes = abs(err).max(axis=(0,1))
    return dict(tol=tol, status=sol.status, end=sol.t[-1], function_calls=sol.nfev,
                winding=theta[:,-1]/(2*np.pi), initial_gap=changes[0],
                end_gap=changes[-1], peak_gap_last_quarter=max(changes[3*len(changes)//4:]),
                sampled_min=abs(b).min(axis=(1,2)),sampled_max=abs(b).max(axis=(1,2)))
