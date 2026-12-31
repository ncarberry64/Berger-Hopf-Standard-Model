"""Constraint-compatible starts and Euler evolution with responding bulk flux."""
import numpy as np

from .gap_metric import require
from .nonround_action import gravity, ORBIT, boundary


class Coupled:
    """The archived vacuum stays in L. Add one conjugate pair over the two caps."""
    def __init__(self, source, strength=1., points=96):
        self.source = source
        self.eps = strength/ORBIT
        self.points = points
        self.n = source.order
        self.q = 3*self.n+1
        self.dim = 8*self.n+2
        self.inertia = 2*self.n-1

    def system(self, field, with_gradient=False):
        y, z = field[:self.dim], field[self.dim:]
        v = y[self.q:2*self.q]
        action, g, h = gravity(y, self.points, self.source.proper)
        energy, grad, dz, hmm = self.source.evaluate(y, z)
        g = g-self.eps*grad
        h[2*self.q:, 2*self.q:] -= self.eps*hmm
        # Directional derivative of the additional lapse and shift equations.
        # q' and field velocities are known. The unknown m' multiplies h_mm.
        axis = np.zeros(self.dim)
        axis[:self.q] = v
        rate = self.source.evaluate(y+1.e-20j*axis, z+1.e-20j*dz, False)[1].imag/1.e-20
        rhs = np.r_[g[:self.q], self.eps*rate[2*self.q:]]-h[self.q:, :self.q]@v
        matrix = h[self.q:, self.q:]
        constraints = np.r_[v@g[self.q:2*self.q]-action+self.eps*energy, g[2*self.q:]]
        jac = np.vstack((v@matrix[:self.q]-np.r_[np.zeros(self.q), g[2*self.q:]], matrix[self.q:]))
        result = matrix, rhs, dz, constraints, jac
        return (*result, grad) if with_gradient else result

    def launch(self, endpoint, tolerance=2.e-11, iterations=16):
        """Minimum Euclidean norm corrections in (velocity, multipliers) only."""
        x = np.r_[endpoint, self.source.start]
        defects = []
        for _ in range(iterations):
            matrix, _, _, c, jac = self.system(x)
            defects.append(float(max(abs(c))))
            if defects[-1] < tolerance:
                break
            step, _, rank, _ = np.linalg.lstsq(jac, -c, rcond=None)
            require(rank == 2*self.n+1, "rank of initial constraints")
            x[self.q:self.dim] += step
        require(defects[-1] < tolerance, "initial constraint correction")
        self.inertia = int(sum(np.linalg.eigvalsh(matrix) < 0))
        return x, defects

    def rhs(self, x, check=True):
        matrix, target, dz, _, _ = self.system(x)
        if check:
            eig = np.linalg.eigvalsh(matrix)
            require(eig[self.inertia-1] < 0 < eig[self.inertia], "changed inertia of velocity and multiplier block")
        return np.r_[x[self.q:2*self.q], np.linalg.solve(matrix, target), dz]

    def tangent(self, x, pivot=None):
        """A positive pivot follows decreasing velocity, a negative one increasing."""
        matrix, target, dz, c, _, grad = self.system(x, True)
        if pivot is None:
            eig = np.linalg.eigvalsh(matrix)
            require(eig[self.inertia-1] < 0 < eig[self.inertia], "changed inertia before clock switch")
            dv, dt = np.linalg.solve(matrix, target), 1.
        else:
            size = len(matrix)
            border = np.zeros((size+1, size+1))
            border[:size, :size], border[:size, size] = matrix, -target
            border[size, abs(pivot)] = -1 if pivot >= 0 else 1
            column = np.linalg.solve(border, np.eye(size+1)[-1])
            dv, dt = column[:size], column[size]
        r, n = boundary(x[:self.dim])
        dx = np.r_[x[self.q:2*self.q]*dt, dv, dz*dt]
        readings = np.array([dt, n*dt, n*dt/r, grad[:self.q]@dx[:self.q],
                             grad[2*self.q:-self.n]@dx[2*self.q:self.dim-self.n],
                             grad[-self.n:]@dx[self.dim-self.n:self.dim]])
        return dx, readings, max(abs(c))

    def step(self, x, ds, pivot=None):
        """RK4 with independent clocks and integrated spatial, lapse and shift work."""
        a, t1, defect = self.tangent(x, pivot)
        b, t2, _ = self.tangent(x+.5*ds*a, pivot)
        c, t3, _ = self.tangent(x+.5*ds*b, pivot)
        d, t4, _ = self.tangent(x+ds*c, pivot)
        return x+ds*(a+2*b+2*c+d)/6, ds*(t1+2*t2+2*t3+t4)/6, defect


def follow(model, endpoint, steps=64, ds=.5, pivot=18, switch=.00066):
    """Follow the branch to the first resolved stationary coordinate time.

    Only increasing-time points are retained. A trial past the maximum is
    used to localize it, never interpreted as subsequent physical motion.
    """
    x, defects = model.launch(endpoint)
    clocks = np.zeros(6)
    samples = [(x, clocks)]
    error = defects[-1]
    for i in range(steps):
        dt = switch*(((i+1)/steps)**1.5-(i/steps)**1.5)
        x, dc, residual = model.step(x, dt)
        clocks = clocks+dc
        error = max(error, residual)
        if (i+1) % (steps//8) == 0:
            samples.append((x, clocks))
    require(model.tangent(x, pivot)[1][0] > 0, "wrong orientation of parameter")
    for _ in range(int(40/ds)):
        other, change, residual = model.step(x, ds, pivot)
        error = max(error, residual)
        if model.tangent(other, pivot)[1][0] <= 0:
            break
        x, clocks = other, clocks+change
        samples.append((x, clocks))
    else:
        raise ValueError("no time maximum resolved")
    # A safeguarded secant locates dt/ds=0 on the short final step.
    lo, hi = 0., ds
    left, right = model.tangent(x, pivot)[1][0], model.tangent(other, pivot)[1][0]
    for _ in range(14):
        length = lo+(hi-lo)*left/(left-right)
        end, change, _ = model.step(x, length, pivot)
        slope = model.tangent(end, pivot)[1][0]
        if abs(slope) < 5.e-12:
            break
        if slope > 0.:
            lo, left = length, slope
        else:
            hi, right = length, slope
    require(abs(slope) < 1.e-10 and change[0] > 0., "stationary time solve")
    samples.append((end, clocks+change))
    mat, drive, _, c, _ = model.system(end)
    eig, vec = np.linalg.eigh(mat)
    index = int(np.argmin(abs(eig)))
    line = vec[:, index]
    flank = []
    for direction in (-1, 1):
        side = model.step(end, direction*.05, pivot)[0]
        flank.append(model.tangent(side, pivot)[1][0])
    return dict(samples=samples, launch=defects, max_constraint=max(error, max(abs(c))),
                coordinate_time_slope=slope, time_slopes_either_side=flank,
                near_zero=eig[index], neighbor=min(abs(eig[index-1]), abs(eig[index+1])),
                pivot_overlap=abs(line[abs(pivot)]), projected_force=abs(line@drive),
                clock_curvature=(flank[1]-flank[0])/.10)
