# Moving surface research checkpoint

[Systems map](BHSM_SYSTEM.md) · [Earlier checkpoint](BHSM_FLOW_SUPPORT.md) · [Results](../artifacts/systems/finite_surface.json) · [Replay](../scripts/bhsm_finite_surface.py)

The calculations after `bcdd8296` prescribe the motion of the parent. **A self-sustaining, localized electron remains an open question.** The [parent response study](BHSM_PARENT_RESPONSE.md) checks these estimates and tests two new preparations. No formal requirement or reference prediction has changed.

* The [moving enclosure](finite_link.md) distinguishes conserved winding from concentration of winding at the charge. The rigid moving pattern fails the Dirac equation.
* The [screened pair](finite_state.md) retains its relative degree through repeated changes of radius. The net electric field cancels at alignment. Half the degree lies in a cap containing less than $3.92\times10^{-18}$ of the occupied probability.
* The [transport estimate](finite_transport.md) preserves the original launch comparison and a separate small electric displacement. The [follow-up calculation](parent_transport.md) checks the bounds across spatial modes. The numerical tests check the comparison equations.
* The [moving pressure bound](finite_pressure.md) limits what periodic storage can supply. The [mean reaction](finite_balance.md) reconstructs the missing work in a different comparison. No microscopic source has been selected for that reaction.

Continue with [normal stress](parent_material.md) and [angular recoil](parent_recoil.md). Keep the different occupation choices separate.

```sh
python -B scripts/bhsm_finite_surface.py --check
python -B -m pytest -q tests/test_systems_finite_surface.py tests/test_systems_finite_link.py tests/test_systems_finite_state.py tests/test_systems_finite_pressure.py
```
