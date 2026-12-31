"""Independent angular control and interpretation of the rigid shift rows."""
import numpy as np

from scripts import bhsm_sixth_summary as review


def test_same_reference_and_refined_drive():
    records = {r["order"]:r for r in review.audit()}
    # Matching the old quadrature is a discrete consistency test.
    assert records[50]["load_change"] == 0.
    assert .0004 < records[58]["load_change"] < .0005
    assert max(records[50]["relative"]) < min(records[58]["relative"])
    assert max(records[58]["relative"]) < 1.e-8
    assert 1.e-7 < max(records[58]["worst"]) < 1.2e-7
    assert records[58]["active"] > 1.e-13
    assert records[58]["passive"] < 2.e-22
    # The finer inventory check improves while the mean constraints worsen.
    low, high = [review.b.read("mean"+str(n))[1]["diagnostics"] for n in (50,58)]
    for get in (lambda d:d["times"][0]["triangle"]["inventory"],
                lambda d:abs(d["times"][0]["moments"]["inventory"])):
        assert get(high) < .002*get(low)
    assert low["times"][0]["moments"]["omitted"][0] > 0 > high["times"][0]["moments"]["omitted"][0]


def test_shift_directions_and_cross_reversal():
    b = review.b
    frame = b.tr.db.basis((0,0),24)
    y = np.array([.17,.39,.71])
    _,shift,_ = frame.evaluate(y)
    for i, sign in enumerate((1,-1)):
        np.testing.assert_allclose(shift[:,i],np.column_stack((0*y,np.sqrt(y),sign*np.sqrt(1-y))))
    pack, doc, _ = b.read("mean58")
    # Restore the missing member of each conjugate pair explicitly.
    a = pack["launch"]*4*np.exp(1j*np.array([.4,-.7,1.]))
    for sample in doc["diagnostics"]["mixed"]:
        combined = 0.
        for key,row in zip(b.KEYS,pack["cross"],strict=True):
            phase = np.exp(-1j*b.tr.frequency(pack["zs"],key)*sample["time"])
            amplitude = np.prod([a[i-1] if i>0 else a[-1-i].conjugate() for i in key])
            term = phase*amplitude*row
            combined += term
            if key != b.tr.reverse(key):
                combined += term[::-1].conjugate()
        np.testing.assert_allclose(combined.real,sample["moments"]["cross"],rtol=1.e-9,atol=1.e-22)
