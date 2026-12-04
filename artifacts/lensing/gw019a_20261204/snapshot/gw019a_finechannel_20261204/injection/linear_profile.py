"""Signed compact-source estimator with an explicitly profiled nuisance sky.

This is a numerical estimator; calibration and empirical recovery determine
its scientific error budget. The returned normal inverse is not advertised
as a calibrated covariance or confidence interval.
"""
import numpy as np


class ProfileOperator:
    """Cache geometry for many injections with identical selection/weights."""
    def __init__(self, weight, nuisance, targets, rcond=1e-9, chunk=20000):
        p, q = nuisance.shape[1], targets.shape[1]
        nn = np.zeros((p, p)); nt = np.zeros((p, q)); tt = np.zeros((q, q))
        for start in range(0, len(weight), chunk):
            stop = min(start+chunk, len(weight))
            n, t, w = nuisance[start:stop], targets[start:stop], weight[start:stop]
            nn += (n.conj().T @ (n*w[:, None])).real
            nt += (n.conj().T @ (t*w[:, None])).real
            tt += (t.conj().T @ (t*w[:, None])).real
        invnn = np.linalg.pinv(nn, rcond=rcond, hermitian=True)
        coefficients = invnn@nt
        schur = tt-nt.T@coefficients
        self.information = (schur+schur.T)/2
        self.eigenvalues = np.linalg.eigvalsh(self.information)
        self.inverse = np.linalg.pinv(self.information, rcond=rcond, hermitian=True)
        self.score_matrix = (targets-nuisance@coefficients).conj().T*weight[None, :]
        self.retained_norm_fraction = np.diag(self.information)/np.diag(tt)
        self.rank = int(np.sum(self.eigenvalues > rcond*np.max(np.abs(self.eigenvalues))))

    def fit(self, vis):
        return self.inverse @ (self.score_matrix@vis).real


def profile_signed(vis, weight, nuisance, targets, rcond=1e-9, chunk=20000):
    p, q = nuisance.shape[1], targets.shape[1]
    normal = np.zeros((p+q, p+q))
    rhs = np.zeros(p+q)
    total = 0.0
    for start in range(0, len(vis), chunk):
        stop = min(start+chunk, len(vis))
        a = np.column_stack((nuisance[start:stop], targets[start:stop]))
        w = weight[start:stop]
        normal += (a.conj().T @ (a*w[:, None])).real
        rhs += (a.conj().T @ (w*vis[start:stop])).real
        total += float(w @ np.abs(vis[start:stop])**2)
    nn = normal[:p, :p]
    nt = normal[:p, p:]
    tt = normal[p:, p:]
    invnn = np.linalg.pinv(nn, rcond=rcond, hermitian=True)
    schur = tt-nt.T@invnn@nt
    schur = (schur+schur.T)/2
    score = rhs[p:]-nt.T@invnn@rhs[:p]
    invschur = np.linalg.pinv(schur, rcond=rcond, hermitian=True)
    amp = invschur@score
    nuisance_amp = invnn@(rhs[:p]-nt@amp)
    coefficients = np.r_[nuisance_amp, amp]
    eigen = np.linalg.eigvalsh(schur)
    cutoff = rcond * max(float(np.max(np.abs(eigen))), 1e-300)
    return {
        'target_amplitudes': amp,
        'nuisance_amplitudes': nuisance_amp,
        'profile_information': schur,
        'profile_eigenvalues': eigen,
        'profile_rank': int(np.count_nonzero(eigen > cutoff)),
        'retained_target_norm_fraction': np.divide(np.diag(schur), np.diag(tt),
            out=np.zeros(q), where=np.diag(tt)>0),
        'normal_rank': int(np.linalg.matrix_rank(normal, tol=rcond*np.linalg.norm(normal, 2))),
        'weighted_mean_square_residual': float((total-2*coefficients@rhs+coefficients@normal@coefficients)/weight.sum()),
        'coefficient_error_calibrated': False,
        'nuisance_constraints': 'Signed linear projection without positivity or regularization; differs deliberately from calibration sky estimator',
    }


def check_profile():
    rng = np.random.default_rng(41908)
    design = rng.normal(size=(400, 8)) + 1j*rng.normal(size=(400, 8))
    truth = rng.normal(size=8)
    weights = rng.uniform(.1, 3, 400)
    vis = design@truth + .1*(rng.normal(size=400)+1j*rng.normal(size=400))
    result = profile_signed(vis, weights, design[:, :5], design[:, 5:])
    sw = np.sqrt(weights)
    stacked = np.vstack(((design*sw[:, None]).real, (design*sw[:, None]).imag))
    data = np.r_[(vis*sw).real, (vis*sw).imag]
    independent = np.linalg.lstsq(stacked, data, rcond=None)[0]
    coefficients = np.r_[result['nuisance_amplitudes'], result['target_amplitudes']]
    error = float(np.max(np.abs(coefficients-independent)))
    direct = float(weights@np.abs(vis-design@coefficients)**2/weights.sum())
    residual_error = abs(direct-result['weighted_mean_square_residual'])
    cached = ProfileOperator(weights, design[:, :5], design[:, 5:]).fit(vis)
    cached_error = float(np.max(np.abs(cached-result['target_amplitudes'])))
    assert error < 1e-10 and residual_error < 1e-10 and cached_error < 1e-10
    return {'independent_stacked_lstsq_max_error': error, 'direct_residual_error': residual_error,
            'cached_projection_max_error': cached_error}


if __name__ == '__main__':
    import json
    print(json.dumps(check_profile()))
