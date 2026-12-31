"""Compare stored optical moments with one common history in phase and energy."""
import numpy as np
from scipy.interpolate import make_interp_spline

from .gap_metric import require
from .motion_mean import quadrature
from .organize_flow import array, number
from .preparation_waves import Waves
from .recirc_loop import T


def parts(layer, state):
    n = layer.n
    return np.split(state[layer.size:], np.cumsum([n]*3+[len(layer.skin.k2)]*2+[4]*2+[12]*2))


def energy(matrix, vector):
    return .5*vector@matrix@vector


class History:
    def __init__(self, layer, cells=192, order=6):
        self.layer = layer
        self.m, self.w = layer.loop, Waves(layer)
        self.angular = np.linalg.pinv(self.m.bulk, rcond=1.e-12)
        self.tensor = np.linalg.inv(self.w.bulk)
        self.grid = np.linspace(0., T, cells+1)
        self.age, self.weights, self.primitive = quadrature(order, cells)

    def read(self, saved):
        return make_interp_spline(self.grid, saved["trace"], k=5)(T-self.age)

    def plane(self, p, departure, driver):
        freq = abs(p.rot).sum(axis=0)
        cos = np.cos(self.age[:, None]*freq)
        sin = np.sinc(self.age[:, None]*freq/np.pi)*self.age[:, None]
        def rotate(data, sign):
            return cos*data+sign*sin*(data@p.rot.T)
        force = rotate(driver@(p.rot@p.k).T, -1)
        bulk = departure-rotate(self.primitive(force), 1)
        qh = bulk@p.q
        moment = self.weights@rotate(qh, -1)
        memory = T*self.weights@force
        cost = .5*self.weights@np.sum(qh*bulk, axis=1)
        return moment, memory, cost


    def recover(self, saved, *, match=False):
        """Use traces for both reflecting sectors, moments for both transmitting sectors."""
        l, m, w = self.layer, self.m, self.w
        state = np.array(saved["state"])
        trace = np.array(saved["trace"])
        left, right, memory, _, vel, strain, _, moment, delay, work = parts(l, state)
        def stored():
            return energy(self.angular, left)+energy(self.angular, right)+energy(self.tensor, moment)
        def dependent():
            a, b = l.shifted(l.sources(state[:l.size])[2], left, right, vel)
            return work[2]+.5*((a*a+b*b)@(1/m.a))+(w.k@strain)@moment
        initial = dependent()
        minimum, before = stored(), work[2]
        view = self.read(saved)
        n = l.n
        a, am, first = self.plane(m, view[:, :n], view[:, n+w.n:-4])
        s, sm, shear = self.plane(w, view[:, n:n+w.n]*w.split, view[:, -4:]*[0, 1, 0, 1])
        diag = moment*(1-w.split)
        dt, dm, _ = self.plane(w, view[:, n:n+w.n]*(1-w.split), view[:, -4:]*[1, 0, 1, 0])
        defects = [np.max(abs(a-left)), np.max(abs(am-memory)), np.max(abs(s-moment*w.split)),
                   np.max(abs(sm-delay*w.split)), np.max(abs(dt-diag)), np.max(abs(dm-delay*(1-w.split)))]
        # Rigid component is constant along each flight. Restore its measured mean exactly.
        fix = (left[0]-a[0])/m.bulk[0, 0]
        first += a[0]*fix+.5*m.bulk[0, 0]*fix**2
        trace[:, 0] += fix
        left[:] = a+fix*m.bulk[:, 0]
        memory[:] = am
        moment[:] = diag+s
        delay[:] = sm+dm
        # Diagonal moments evolve autonomously. Synchronize the redundant diagonal
        # departure at every knot with that finite age expansion.
        freq = abs(w.rot).sum(axis=0)
        force = (view[:, -4:]*[1, 0, 1, 0])@w.rk.T
        rotated = (np.cos(self.age[:, None]*freq)*force -
                   self.age[:, None]*np.sinc(self.age[:, None]*freq/np.pi)*(force@w.rot.T))
        steps = (T*self.weights[:, None]*rotated).reshape(len(self.grid)-1, -1, w.n).sum(axis=1)
        pre = self.tensor@diag+np.vstack((np.zeros(w.n), np.cumsum(steps, axis=0)))
        knots = np.cos(self.grid[:, None]*freq)*pre + (
            self.grid[:, None]*np.sinc(self.grid[:, None]*freq/np.pi)*(pre@w.rot.T))
        trace[:, n:n+w.n] = trace[:, n:n+w.n]*w.split+knots[::-1]*(1-w.split)
        transparent = energy(self.angular, right)
        diagonal = energy(self.tensor, diag)
        work[2] = first+transparent+diagonal+shear
        mismatch = dependent()-initial

        # Orthogonal projection onto changing transparent moments with no instantaneous shift.
        k = m.k*(~l.mean[:, None])
        mobile = right*(~l.mean)
        dark = mobile-m.bulk@k@np.linalg.solve(k.T@m.bulk@k, k.T@mobile)
        neutral = energy(self.angular, dark)
        factor = 1.
        if match:
            require(0 < mismatch < neutral and np.linalg.norm(m.k.T@dark) < 1.e-11,
                    "available shift-preserving sky correction")
            factor = np.sqrt(1-mismatch/neutral)
            right += (factor-1)*dark
            work[2] += energy(self.angular, right)-transparent
            require(abs(dependent()-initial) < 1.e-11, "matched live energy")
        diff = dependent()-initial
        require(abs(left[0]+l.mass*vel[0]-l.inventory)+abs(right[0]+l.inventory) < 1.e-10,
                "angular inventories")
        require(work[2]-stored() > -1.e-11, "realizable ray energy")
        stats = dict(recorded=number(before), minimum=number(minimum), defects=array(defects),
                     rigid=number(fix), angular=number(first), shear=number(shear),
                     diagonal=number(diagonal), transparent=number(energy(self.angular, right)),
                     sky=number(work[2]), surplus=number(work[2]-stored()),
                     unmatched=number(mismatch), unchanged_shift_cost=number(neutral),
                     factor=number(factor), energy_change=number(diff))
        return dict(saved, state=state.tolist(), trace=trace.tolist()), stats
