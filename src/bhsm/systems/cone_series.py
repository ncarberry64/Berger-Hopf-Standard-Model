"""Lazy bivariate series on 0 <= x <= eta. Each row has fixed total degree.

row[n][j] is the coefficient of eta**(n-j) x**j. There are no factorials.
The only integration domains used are the moving wave front and the trace x=0.
"""
from math import comb

import mpmath as mp


def _sum(a, b):
    return tuple(i+j for i, j in zip(a, b, strict=True))


def _product(a, b):
    v = [0]*(len(a)+len(b)-1)
    for i, t in enumerate(a):
        if t:
            for j, x in enumerate(b):
                if x:
                    v[i+j] += t*x
    return v


class Series:
    def __init__(self, row=None):
        self.row = row
        self.rows = []

    def __getitem__(self, n):
        if n < 0:
            raise IndexError(n)
        while len(self.rows) <= n:
            if self.row is None:
                raise ValueError("requested an unknown coefficient")
            self.append(self.row(len(self.rows)))
        return self.rows[n]

    def append(self, row):
        if len(row) != len(self.rows)+1:
            raise ValueError("wrong polynomial degree")
        self.rows.append(tuple(row))

    def scalar(self, x):
        self.append((mp.mpf(x),)+(0,)*len(self.rows))

    def __neg__(self):
        return Series(lambda n: tuple(-v for v in self[n]))

    def __add__(self, other):
        b = constant(other)
        return Series(lambda n: _sum(self[n], b[n]))

    __radd__ = __add__

    def __sub__(self, other):
        return self+(-other)

    def __rsub__(self, other):
        return (-self)+other

    def __mul__(self, other):
        if not isinstance(other, Series):
            return Series(lambda n: tuple(other*v for v in self[n]))
        return Series(lambda n: _conv(self, other, 0, n))

    __rmul__ = __mul__

    def __pow__(self, exp):
        if type(exp) is not int or exp < 0:
            raise ValueError("use a nonnegative integer exponent")
        if exp == 0:
            return constant(1)
        if exp == 1:
            return self
        half = self**(exp//2)
        return half*half if exp % 2 == 0 else self*(half*half)

    def __truediv__(self, other):
        if isinstance(other, Series):
            return self*other.inverse()
        return self*(mp.mpf(1)/other)

    def __rtruediv__(self, other):
        return self.inverse()*other

    def inverse(self):
        def coefficient(n):
            a = self[0][0]
            if not n:
                return (mp.mpf(1)/a,)
            return tuple(-v/a for v in _conv(self, out, 1, n))
        out = Series(coefficient)
        return out

    def exp(self):
        # Euler's homogeneous differentiation operator on exp(self).
        def coefficient(n):
            if not n:
                return (mp.exp(self[0][0]),)
            return tuple(mp.mpf(v)/n for v in _conv(self, out, 1, n, weighted=True))
        out = Series(coefficient)
        return out

    def trace(self):
        return Series(lambda n: (self[n][0],)+(0,)*n)

    def across(self):
        """Integrate from zero to eta at fixed eta, including both front and origin."""
        def row(n):
            if not n:
                return (0,)
            return (sum(mp.mpf(v)/(j+1) for j, v in enumerate(self[n-1])),)+(0,)*n
        return Series(row)

    def depth(self):
        return Series(lambda n: tuple((j+1)*self[n+1][j+1] for j in range(n+1)))

    def time(self):
        return Series(lambda n: tuple((n+1-j)*self[n+1][j] for j in range(n+1)))

    def value(self, n, eta, x=0):
        if not x:
            return mp.polyval([self[i][0] for i in reversed(range(n+1))], eta)
        return sum(t*x**j*eta**(i-j) for i in range(n+1) for j, t in enumerate(self[i]) if t)


def constant(x):
    if isinstance(x, Series):
        return x
    return Series(lambda n: (0,)*(n+1) if n else (mp.mpf(x),))


def _conv(a, b, start, n, weighted=False):
    result = (0,)*(n+1)
    for i in range(start, n+1):
        product = _product(a[i], b[n-i])
        result = _sum(result, (v*i for v in product) if weighted else product)
    return result


def incident_row(forcing):
    """Solve (d_eta - d_x)L = forcing with L(eta,eta)=0, one degree at a time."""
    n = len(forcing)
    ans = [0]*(n+1)
    for j in reversed(range(n)):
        ans[j] = (mp.mpf(forcing[j])+(j+1)*ans[j+1])/(n-j)
    correction = sum(ans)/mp.mpf(2)**n
    return tuple(v-comb(n, j)*correction for j, v in enumerate(ans))


def potential_row(incident, slope):
    """Solve (d_eta + d_x)u = L with d_x u(eta,0) = slope."""
    n = len(incident)
    ans = [(mp.mpf(incident[0])-slope)/n]
    for j, v in enumerate(incident):
        ans.append((v-(n-j)*ans[j])/(j+1))
    return ans
