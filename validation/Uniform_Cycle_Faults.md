# Recovery of the uniform two-cycle after a one-time perturbation

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

Start on the shell phase with all 26 trits positive and the center clamped to zero. Replace k distinct shell values by zero or minus once, then resume the usual synchronous update. Recovery means first visiting either unperturbed uniform phase. Global sign symmetry gives identical results starting from the negative phase.

| Changed nodes | Trials | Returned | Never returned | Latest first return among recoveries |
|---:|---:|---:|---:|---:|
| 1 | 52 | 52 | 0 | 2 ticks |
| 2 | 1,300 | 1,300 | 0 | 3 ticks |
| 3 | 20,800 | 20,784 | 16 | 5 ticks |

## The sixteen exceptions

Every exception flips all three signs on a face of one labelled tetrahedron: either its three vertex nodes or its three edge nodes. There are four faces on each of two tetrahedra and two choices of node type per face. The verifier constructs this geometric list independently and checks set equality against the failed trials. It tests through tick 18 by the [full-shell entry bound](Full_Shell_Dynamics.md).

For example, reverse the three positive-pole edge nodes ab, ac, bc. At the next tick the background is negative; vertices a, b, c are positive and intersections ad, bd, cd are zero. Every other shell node matches the background. The following tick exactly restores the initial perturbed configuration. Reversing the three vertices of the same face instead produces the three reversed edges one tick later on the opposite background phase.

## Erasures alone

If some nodes are set to zero with every surviving sign unchanged, each surviving node generates a same-sign wave. Its support at tick t consists of endpoints of walks of length t. Waves within a part reinforce each other. The [two-seed result](Two_Seed_Shell_Dynamics.md) implies recovery within five ticks whenever at least one node in each part survives. If a whole part is erased it is empty on alternating ticks forever, so recovery is impossible. Thus any eleven erasures are correctable; erasing all twelve edge nodes is a smallest fatal erasure.

Run from the root with Python 3, NumPy and assertions enabled:

    python -m validation.verify_uniform_cycle_faults

[Verification script](verify_uniform_cycle_faults.py)
