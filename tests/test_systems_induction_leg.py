"""Independent checks of the finite ray control. No measured BHSM data needed."""
import numpy as np

from bhsm.systems import association_slip as slip
from bhsm.systems import induction_leg as ray


def coefficients():
    rng = np.random.default_rng(20261230)
    return .01*(rng.normal(size=(7,9))+1j*rng.normal(size=(7,9)))


def test_vertex_against_fixed_chart_differences():
    poly = coefficients()
    table = ray.table(poly)
    state = ray.start(.01)
    for tau in np.linspace(-3.,0.,6):
        state[0] = tau
        state[1] = .7*tau
        def value(x):
            return slip.vertex(poly,*ray.coordinates(x)[:2],*x[3:5])
        v,dv = ray.jet(table,state)
        assert abs(v-value(state))<1.e-12
        for deriv,j in zip(dv,(0,1,3,4),strict=True):
            step = np.eye(6)[j]*1.e-5
            diff = (value(state-2*step)-8*value(state-step)+8*value(state+step)-value(state+2*step))/1.2e-4
            assert abs(diff-deriv)<5.e-10


def test_unchanged_ray_and_cut():
    output = ray.leg(ray.table(0.*coefficients()),1.+.002j,0.,.005,lambda x,y: 2.+x-y)
    expected = np.arctan2(ray.U,.5*(1-ray.U**2)*np.cos(2*ray.THETA))
    for key,duration,sign in (("exit",expected,-1),("entry",np.pi,1)):
        row = output[key]
        assert abs(row["duration"]-duration)<1.e-11
        assert abs(row["speed"]-sign*ray.U)<1.e-8
        assert row["relative_multiplier"]==row["brightness_multiplier"]==1.


def test_moving_crossings_and_linear_limit():
    poly = coefficients()
    table = ray.table(poly)
    eta = -.17+.12j
    omega = -3.0003+.0002j
    def background(x,y):
        return 3.+.2*x-.5*y
    t = np.arange(256)*np.pi/128
    z,dz,x,y = slip.orbit(ray.U,ray.THETA,t)
    k = np.fft.fftfreq(256)*256
    v = np.fft.fft(slip.vertex(poly,z,dz,x,y))/256
    f = background(x,y)
    source = 4*k+(k*(.2*x-.5*y)-.2)/f
    errors = []
    for a in (.005,.001,.0002):
        lo,hi = [ray.leg(table,omega,eta,b,background) for b in (-a,a)]
        assert max(lo["psi_error"],hi["psi_error"])<1.e-11
        err = []
        for event,duration in (("entry",np.pi),("exit",np.arctan2(ray.U,x*x-y*y))):
            for branch in (lo,hi):
                assert branch[event]["zero_error"]<1.e-11
                assert branch[event]["relative_multiplier"]>0
            diff = (hi[event]["relative_multiplier"]-lo[event]["relative_multiplier"])/(2*a)
            linear = 2*np.sum(source*v*(1-np.exp(1j*(omega-k)*duration))/(omega-k)).real
            err.append(abs(diff-linear))
        errors.append(max(err))
    assert errors[2]<.06*errors[1]<.06**2*errors[0]
    assert errors[2]<1.e-6
