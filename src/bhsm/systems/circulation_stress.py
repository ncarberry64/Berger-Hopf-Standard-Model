"""Local momentum, force and stress on a self-sourced stationary branch."""
import numpy as np

from .circulation_moving import dot, tdot
from .gap_metric import require


def tensor(a, c, eigen):
    """Orthonormal order radial, phase one, phase two. All densities use normalized Haar."""
    y, lam = a.y, a.lam
    x, z = np.sqrt(y), np.sqrt(1-y)
    v, p, dv, dp = a.fields(c)
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    kinetic = eigen-v
    f, j1, j2, rho, j = a.sources(c)
    k, t = (x, z), (-z, x)
    lu = (a.n/x-x*p, -z*p[::-1])
    ld = (lu[0]+1/x, lu[1]+1/z)
    mom = []
    for i, charge in enumerate((x*j1, z*j2)):
        spin = k[i]*(dot(u, u)-dot(d, d))+2*t[i]*dot(u, d)
        mom.append(.5*(dot(u, u)*lu[i]+dot(d, d)*ld[i]+.5*spin+kinetic*charge))
    iso = .5*(tdot(u, u)+tdot(d, d))
    def stress(i, j):
        return (k[i]*(tdot(u, u)*lu[j]-tdot(d, d)*ld[j])
                +t[i]*tdot(u, d)*(lu[j]+ld[j]))
    p11 = iso+stress(0, 0)
    p22 = iso+stress(1, 1)
    p12 = .5*(stress(0, 1)+stress(1, 0))
    pr = iso+2*x*z*(tdot(d, a.du@up)-tdot(u, a.dd@down))
    er = -2*x*z*dv
    b2 = 2*z*(p+y*dp)
    b1 = b2[::-1]
    field = (er**2+b1**2+b2**2)/(2*lam)
    field_normal = field-er**2/lam
    material_normal = pr+pr[::-1]
    matter = kinetic*f
    m = 2*(u[:, 0]*u[:, 1]+d[:, 0]*d[:, 1])
    flow1 = mom[0]-mom[1][::-1]-er*b2/lam
    flow2 = mom[1]-mom[0][::-1]+er*b1/lam
    return dict(energy=matter+matter[::-1]+field, scalar=m+m[::-1],
                pressure=material_normal+field_normal,
                normal_field=field_normal, normal_matter=material_normal,
                p11=p11+p22[::-1]+field-b1*b1/lam,
                p22=p22+p11[::-1]+field-b2*b2/lam, p12=p12+p12[::-1]-b1*b2/lam,
                flow1=flow1, flow2=flow2, electric=er, b1=b1, b2=b2,
                field=field, charge=rho, current1=j, current2=j[::-1],
                force=rho*er+x*j*b2-z*j[::-1]*b1)


def gradient(y, data, degree):
    """Differentiate the polynomial in y on this finite spinor branch."""
    poly = np.polynomial.Legendre.fit(y, data, degree, domain=[0., 1.])
    return poly.deriv()(y)


def balance(a, fields, scale=1., slope=0.):
    y = a.y
    h = fields
    root = np.sqrt(y*(1-y))
    s, p, q = h["pressure"], h["p11"], h["p22"]
    div = 2*root*(gradient(y, s, 2*a.field_order)+(s-p)/(2*y)-(s-q)/(2*(1-y)))
    em = h["normal_field"]
    div_em = 2*root*(gradient(y, em, 2*a.field_order)
                     +(em-h["field"]+h["b1"]**2/a.lam)/(2*y)
                     -(em-h["field"]+h["b2"]**2/a.lam)/(2*(1-y)))
    return dict(divergence=max(abs(div+2*root*a.mu*slope*h['scalar'])), reaction=max(abs(div_em+h["force"])),
                trace=max(abs(h["energy"]-s-p-q-a.mu*scale*h["scalar"])),
                angular=abs(a.w@(np.sqrt(y)*h["flow1"])-a.n))


def audit(a, c, eigen, moving):
    fields = tensor(a, c, eigen)
    err = balance(a, fields)
    require(max(err.values()) < 1.e-8 and
            abs(a.w@fields["energy"]-moving["selected"]["pair_energy"]) < 1.e-9,
            "local stress, trace, rotation and energy")
    names = ["pressure", "normal_field", "normal_matter", "energy", "p11", "p12",
             "p22", "flow1", "flow2", "field", "force"]
    return dict(status="local electromagnetic and kinetic pressure from the same two states",
                assumptions=["stationary optical branch, fixed scalar, no neutral-sector stress",
                             "Belinfante stress, physical field energy included once"],
                averages={k: round(a.w@fields[k], 11) for k in names},
                ranges={k: [round(min(fields[k]), 10), round(max(fields[k]), 10)] for k in names},
                residuals_below=1.e-8, trace_variation=round(np.ptp(a.mu*fields["scalar"]), 13),
                physical_prediction=False, empirical_reference=None, relative_error=None)
