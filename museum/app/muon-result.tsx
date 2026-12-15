import { OPERATION_MUON, SCIENCE } from './exhibits';

export function MuonResult() {
  return (
    <section
      id="muon-response"
      className="finding"
      aria-labelledby="muon-result-title"
    >
      <p className="eyebrow">Operation Muon · conditional local result</p>
      <h4 id="muon-result-title">The muon beyond the tree approximation</h4>
      <p>
        In a weak transverse magnetic field, a moving muon’s spin turns as its
        path curves. Operation Muon compares the spin and orbital frequencies at
        the same speed. Their difference isolates the extra magnetic response in
        the local model.
      </p>
      <div className="finding-split muon-calc">
        <div className="finding-calc">
          <small>Local tree result</small>
          <strong>F₂(0) = 0</strong>
          <span>Before loop corrections</span>
        </div>
        <div className="finding-calc">
          <small>Local two-loop coefficient</small>
          <strong>C₂μ ≈ 0.758461579404</strong>
          <span>With the frozen family ratios</span>
        </div>
      </div>
      <p>
        The coefficient multiplies the <em>square</em> of a small factor x. The
        full magnetic anomaly a<sub>μ</sub> includes other contributions.
      </p>
      <div className="finding-formula">
        a<sub>μ</sub> (local) = x / 2 + C₂μ x² + …{' '}
        <span>where x = α(0) / π</span>
      </div>
      <p>
        This calculation assumes an isolated lepton mode, a normalized photon
        and the usual perturbative lepton loops. It uses the{' '}
        <a href="#bare-ratios">charged-lepton ratios</a> at the historical BHSM
        shape.
      </p>
      <details>
        <summary>How charge, spin and orbit enter the calculation</summary>
        <p>
          The local charged-lepton vertex Γμ = Qℓγμ has Qℓ = −1 in all three
          families. Charge conservation constrains the charge term F₁. The
          transverse Pauli term F₂ can change without violating that identity.
          After charge normalization, a<sub>μ</sub> = (g<sub>μ</sub> − 2) / 2 =
          F₂(0).
        </p>
        <p>
          Compare how the spin frequency f<sub>s</sub> and the orbital frequency
          f<sub>c</sub> change with magnetic field B at fixed speed. In the
          positive-frequency convention, γ is the relativistic factor at that
          speed.
        </p>
        <div className="finding-formula">
          a = ∂<sub>B</sub>(f<sub>s</sub> − f<sub>c</sub>) / (γ ∂<sub>B</sub> f
          <sub>c</sub>)
        </div>
        <p>
          The precession display above uses measured CODATA magnetic moments.
          The Fermilab anomaly measurement is a separate experimental reference.
        </p>
      </details>
      <p className="finding-open">
        <b>Open question</b> Does this local calculation match the physical,
        finite-lived muon and photon? A complete BHSM prediction for the
        measured anomaly remains open.
      </p>
      <div className="finding-links">
        <a href={OPERATION_MUON}>Operation Muon · calculation and checks ↗</a>
        <a href={`${SCIENCE}/theory/ae31_c2_local_em_ward_identity.md`}>
          BHSM derivation and scope ↗
        </a>
        <a href={`${SCIENCE}/theory/muon_minimum_pauli_readout_20260930.md`}>
          Minimum Pauli projection and tests ↗
        </a>
        <a
          href={`${SCIENCE}/src/bhsm/interface/universal_precision_form_factor.py`}
        >
          Executable F₁/F₂ readout ↗
        </a>
        <a href="https://news.fnal.gov/2025/06/muon-g-2-most-precise-measurement-of-muon-magnetic-anomaly/">
          Fermilab’s 2025 measurement ↗
        </a>
        <a href="#latest-findings">All four findings →</a>
      </div>
    </section>
  );
}
