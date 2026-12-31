"""Algebraic harmonic comparisons and their limits on the charged surface."""
import numpy as np
from scipy.special import eval_legendre

from . import association_rest, coupled_response, harmonic_contact as contact
from . import triad, triad_stability as st, triad_trial as trial
from .gap_metric import require


def carrier_relation():
    """Saturated kernel of a common phase and the integer carrier action."""
    m = triad.CENTERS
    k = np.cross(np.ones(3,dtype=int),m)
    q = k//np.gcd.reduce(abs(k))
    if q[-1]<0:
        q = -q
    require(np.array_equal(q,st.WEIGHT),"one primitive relation")
    return q


def examples():
    """Use the two supplied theorem generators, ordered as high, low, middle."""
    signature = np.array([1,-1,0])
    q = carrier_relation()
    result = []
    for high in (2,3):
        k = np.array([high,0,1])
        result.append(dict(signature=signature,generator=k,allowed=bool(q@signature==0),
                           gap_ratio=(k[0]-k[2])/(k[2]-k[1]),mismatch=q@k))
    return result


def phase_test(z,rows,name):
    """Does any positive, fixed intensity ratio admit phase drift?"""
    c,r = triad.extract(rows,name)
    rho = r.copy()
    rho[2] = rho[2].conjugate()
    # Real and imaginary parts span the instantaneous exchange plane.
    null = np.cross(rho.real,rho.imag)
    singular = np.linalg.svd(np.column_stack((rho.real,rho.imag)),compute_uv=False)
    require(min(singular)>1.e-8 and min(abs(null))>1.e-9,"rank two with nonzero minors")
    null /= max(abs(null))
    sigma = z.imag
    w = np.cross(np.ones(3),sigma)
    w /= np.linalg.norm(w)
    # For nonconstant combination phase in the slow model the coefficient
    # of the phase and the phase-independent part must both vanish.
    p = w/null
    require(abs(sum(p))>1.e-8,"normalization")
    p /= sum(p)
    residual = w@c.real@p
    # Constant combination phase and changing relative carrier orientation:
    # compare the two extremal Fourier terms in the full, unaveraged model.
    v = trial.tensor(rows,name)
    high = v[1,triad.TRIPLES.index((-2,1,1))]
    low = v[0,triad.TRIPLES.index((-1,2,2))]
    ratio = -w[1]*high/(w[0]*low.conjugate())
    return dict(exchange_real=rho.real,exchange_imag=rho.imag,singular=singular,
                exchange_null=null,positive_norm=bool(min(null)>0 or max(null)<0),
                growth_normal=w,required_fractions=p,positive_candidate=bool(min(p)>0),
                exchange_error=abs((w/p)@rho),remaining_rate=residual,
                fast_ratio=[ratio.real,ratio.imag],fast_sine=ratio.imag/abs(ratio))


def comparison(data,summary):
    z = np.array(data["z"])@[1.,1j]
    k = carrier_relation()
    linear = -1j*z
    rates = k@linear
    require(np.all(z.imag>0),"growing family")
    modes = {name:phase_test(z,data["cubic"],name) for name in ("charged","pole","shear")}
    # Paired brightness and corrected log-amplitude bounds at arbitrary phases.
    prior = summary["modes"]["charged"]
    upper = prior["cone"]["even"]
    return dict(n=data["n"],frequency=z.real,growth=z.imag,
                log_modulus_rate=rates.real,phase_rate=rates.imag,
                min_quadratic_divisor=min(abs(linear[:,None].conj()+linear).ravel()),
                max_dipole=max(x["checks"]["dipole"] for x in data["cubic"]),
                cutoff_test=upper,section=prior["refined"]["initial"],readings=modes)


TRIPLES = (((0,1),(0,4),(0,5)), ((2,1),(4,0),(6,1)))
# Disk crossing contribution of a unit Legendre coefficient in the two columns.
TRANSFER = np.pi*np.array([7./16384,-49./393216])


def harmonics(field,p,q,w,indices):
    result = {}
    for i,j in indices:
        basis = eval_legendre(i,p)*eval_legendre(j,q)
        coefficient = (2*i+1)*(2*j+1)*np.sum(w*field*basis)
        result[i,j] = coefficient*basis
    return result


def triple_value(fields,w,keys):
    x,y,z = (fields[key] for key in keys)
    return np.sum(w*x*y*z)/np.sqrt(np.sum(w*x*x)*np.sum(w*y*y)*np.sum(w*z*z))


def reconstruct(field,p,q,w,max_i,max_j):
    """Recover signs by adjacent triple products, anchored only by orientation.

    Requires full rectangular nonzero support in this real, even-p example.
    No clock, crossing observable or equation of motion enters the signs.
    """
    keys = [(i,j) for i in range(0,max_i+1,2) for j in range(max_j+1)]
    fields = harmonics(field,p,q,w,keys)
    def triple(a,b,c):
        return triple_value(fields,w,(a,b,c))
    coeff = {(i,j):(2*i+1)*(2*j+1)*np.sum(w*field*eval_legendre(i,p)*eval_legendre(j,q))
             for i,j in keys}
    require(min(map(abs,coeff.values()))>1.e-8,"nonzero support")
    s = {(0,0):1,(0,1):np.sign(coeff[0,1]),(2,0):np.sign(triple((2,0),(2,0),(2,0)))}
    for i in range(0,max_i+1,2):
        if i>=4:
            s[i,0] = s[i-2,0]*s[2,0]*np.sign(triple((2,0),(i-2,0),(i,0)))
        for j in range(1,max_j+1):
            if (i,j) not in s:
                s[i,j] = s[i,j-1]*s[0,1]*np.sign(triple((0,1),(i,j-1),(i,j)))
    restored = np.array([s[key]*abs(coeff[key]) for key in keys])
    require(np.allclose(restored,[coeff[key] for key in keys],atol=1.e-10,rtol=0.),"sign recursion")
    return dict(indices=keys,restored=restored,closures=[triple_value(fields,w,t) for t in TRIPLES])


def directional(raw):
    a,state = coupled_response.fp.ec.build(raw["electron"],raw["circulation"])
    bath = 4.5/a.lam
    pops,match = contact.construct(state,bath,128,contact.EXAMPLE)
    p,q,w,_ = contact.grid(state,bath,128)
    base = association_rest.study(state[3],bath,72)["moment"]["crossing"]
    results = {}
    for name,pop in zip(("plus","minus"),pops):
        intensity = bath-pop.signed((p+q)/2,(p-q)/2)
        record = reconstruct(intensity,p,q,w,6,6)
        at = record["indices"].index
        signed = record["restored"][[at(contact.FIRST),at(contact.EXAMPLE)]]
        predicted = base+TRANSFER@(signed-match["base"])
        direct = association_rest.study(pop,bath,72)["moment"]["crossing"]
        record.update(disk_from_signs=predicted,disk_direct=direct,disk_error=abs(predicted-direct))
        results[name] = record
    difference = abs(results["plus"]["restored"])-abs(results["minus"]["restored"])
    return dict(base_crossing=base,transfer=TRANSFER,largest_magnitude_difference=max(abs(difference)),
                **results)


def audit(raw):
    reference = raw["triad_analysis"]["results"]
    return dict(carriers=triad.CENTERS,phase_relation=carrier_relation(),supplied_generators=examples(),
                resolutions=[comparison(raw["triad_"+str(row["n"])]["results"],row) for row in reference],
                doubled_preparation=directional(raw))
