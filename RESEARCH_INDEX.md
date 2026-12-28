# Kretov Matrix research index

[Axis of Fullness · interactive demo in Russian](https://valentin-kretov.github.io/Kretov-Self-Closing-Simplex-Lattice/axis.html) · [§§48–51 · 30 → 72 → 27](https://github.com/Valentin-Kretov/Kretov-Self-Closing-Simplex-Lattice/blob/main/research/AXIS.md)


Valentin Alexandrovich Kretov’s three public projects share a ternary alphabet. Each study specifies its own geometry, update rule and observable. The links below identify the source of each result.

| Project | Entry point | What to reproduce |
|---|---|---|
| Kretov Matrix 3.0 | [Core benchmark freeze](./CORE_3_0.md) · [Run the suite](./verify_all.py) | Active centers, clocked regeneration and the oriented-port operator |
| Kretov Matrix phase-memory studies | [Project overview](https://github.com/Valentin-Kretov/kretov-matrix/blob/70d7201887835e40500656b8f2af93e28ac46474/README.md) · [Two-layer axis memory](https://github.com/Valentin-Kretov/kretov-matrix/blob/70d7201887835e40500656b8f2af93e28ac46474/axis-memory-after-a-uniform-shell-snapshot.md) | Recovery of any of 13 axis marks after a spatially uniform relative reading |
| Simplex Lattice v7.3 | [Versioned preprint](https://github.com/Valentin-Kretov/-The-Kretov-Matrix-A-Triangulated-Balanced-Ternary-Simplex-Lattice--1-0-1-3-to--1-0-1-54-/blob/cbcbc640b399c2ab55230d3b73493d1a2ccfe327/README.md) · [Matrix census](https://github.com/Valentin-Kretov/-The-Kretov-Matrix-A-Triangulated-Balanced-Ternary-Simplex-Lattice--1-0-1-3-to--1-0-1-54-/blob/cbcbc640b399c2ab55230d3b73493d1a2ccfe327/kretov_exact_combinatorics.py) | Symmetric operator census and source predictions for neutrino observables |

**Cite the framework.** [Citation file](./CITATION.cff) · [ORCID](https://orcid.org/0009-0008-8133-6169) · [Foundation archive](https://doi.org/10.5281/zenodo.24959836) · [Research archive](https://doi.org/10.5281/zenodo.25094881).

## Post-freeze research

[Separator, two-tick response and phase winding](./research/phase_response/README.md) includes the four independent verification commands, Russian derivations, shared-port controls and a pinned-center SystemVerilog testbench. These studies extend the research record beyond the [frozen revision](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/2ff08a12cade6410051622eb9a6252e4c527f21e).

## Files in the core freeze

The inventory covers the tracked files in the core freeze, grouped by directory. For newer material, consult the [live repository](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0).

### Repository root

- [.zenodo.json](./.zenodo.json)
- [Analytical_Audit_v3.2.md](./Analytical_Audit_v3.2.md)
- [CITATION.cff](./CITATION.cff)
- [COMPARATIVE_FOUNDATIONS.md](./COMPARATIVE_FOUNDATIONS.md)
- [COPYRIGHT.md](./COPYRIGHT.md)
- [CORE_3_0.md](./CORE_3_0.md)
- [Center_Reconstruction.md](./Center_Reconstruction.md)
- [Continuum_Front_and_Compensation.md](./Continuum_Front_and_Compensation.md)
- [Equilibrium_Triples_and_Delta27.md](./Equilibrium_Triples_and_Delta27.md)
- [GLOBAL_TETRAHEDRAL_RESONANCE.md](./GLOBAL_TETRAHEDRAL_RESONANCE.md)
- [Kretov_Matrix_Research_Results.md](./Kretov_Matrix_Research_Results.md)
- [Optimal_Carry_Probes.md](./Optimal_Carry_Probes.md)
- [Pairwise_Balance.md](./Pairwise_Balance.md)
- [README.md](./README.md)
- [RESEARCH_INDEX.md](./RESEARCH_INDEX.md)
- [TERNARY_ALGEBRA_FOUNDATIONS.md](./TERNARY_ALGEBRA_FOUNDATIONS.md)
- [TERNARY_MANIFESTATION_DYNAMICS.md](./TERNARY_MANIFESTATION_DYNAMICS.md)
- [index.html](./index.html)
- [llms.txt](./llms.txt)
- [signed-readings.html](./signed-readings.html)
- [sitemap.xml](./sitemap.xml)
- [verify_all.py](./verify_all.py)
- [verify_branch_cascade.py](./verify_branch_cascade.py)
- [verify_carry_probes.py](./verify_carry_probes.py)
- [verify_cell_reconstruction.py](./verify_cell_reconstruction.py)
- [verify_center_reconstruction.py](./verify_center_reconstruction.py)
- [verify_continuum_front.py](./verify_continuum_front.py)
- [verify_directed_junction.py](./verify_directed_junction.py)
- [verify_kretov_results.py](./verify_kretov_results.py)
- [verify_open_problems_closure.py](./verify_open_problems_closure.py)
- [verify_pairwise_balance.py](./verify_pairwise_balance.py)
- [verify_shared_intersections.py](./verify_shared_intersections.py)
- [verify_wave_carrier.py](./verify_wave_carrier.py)
- [verify_wave_chain.py](./verify_wave_chain.py)

### .github/workflows

- [ternary-validation.yml](./.github/workflows/ternary-validation.yml)

### axioms

- [FOUNDATIONAL_AXIOMS.md](./axioms/FOUNDATIONAL_AXIOMS.md)

### dynamics

- [ternary_automaton.py](./dynamics/ternary_automaton.py)

### fractal

- [recursive_cell.py](./fractal/recursive_cell.py)

### geometry

- [cell.py](./geometry/cell.py)

### metadata

- [research-profile.jsonld](./metadata/research-profile.jsonld)

### operator

- [generative.py](./operator/generative.py)

### papers

- [KRETOV_MATRIX_3_0.md](./papers/KRETOV_MATRIX_3_0.md)

### phase

- [exact_phase.py](./phase/exact_phase.py)

### spectral

- [exact_spectrum.py](./spectral/exact_spectrum.py)

### ternary

- [engine.py](./ternary/engine.py)

### theory

- [FUNDAMENTAL_THEORY.md](./theory/FUNDAMENTAL_THEORY.md)

### validation

- [Autonomous_Shell_Trace.md](./validation/Autonomous_Shell_Trace.md)
- [First_Arrival_Event_Distances.md](./validation/First_Arrival_Event_Distances.md)
- [Free_Defect_Trajectories.md](./validation/Free_Defect_Trajectories.md)
- [Full_Shell_Dynamics.md](./validation/Full_Shell_Dynamics.md)
- [Interlayer_Reduction.md](./validation/Interlayer_Reduction.md)
- [Layer_Observability.md](./validation/Layer_Observability.md)
- [Minimum_Interlayer_Equations.md](./validation/Minimum_Interlayer_Equations.md)
- [Phase_Independent_Clock_Response.md](./validation/Phase_Independent_Clock_Response.md)
- [Pulse_Observability.md](./validation/Pulse_Observability.md)
- [Shell_Triple_Layers.md](./validation/Shell_Triple_Layers.md)
- [Signed_Probe_and_Source.md](./validation/Signed_Probe_and_Source.md)
- [Stable_Probe_Response.md](./validation/Stable_Probe_Response.md)
- [Tetrahedral_Shell_Audit.md](./validation/Tetrahedral_Shell_Audit.md)
- [Two_Address_Preparation.md](./validation/Two_Address_Preparation.md)
- [Two_Seed_Shell_Dynamics.md](./validation/Two_Seed_Shell_Dynamics.md)
- [Uniform_Cycle_Faults.md](./validation/Uniform_Cycle_Faults.md)
- [constants.py](./validation/constants.py)
- [verify_active_center.py](./validation/verify_active_center.py)
- [verify_autonomous_trace.py](./validation/verify_autonomous_trace.py)
- [verify_background_readout.py](./validation/verify_background_readout.py)
- [verify_clock_onset.py](./validation/verify_clock_onset.py)
- [verify_delta27_equilibrium.py](./validation/verify_delta27_equilibrium.py)
- [verify_driven_periods.py](./validation/verify_driven_periods.py)
- [verify_event_distances.py](./validation/verify_event_distances.py)
- [verify_free_defects.py](./validation/verify_free_defects.py)
- [verify_full_shell_dynamics.py](./validation/verify_full_shell_dynamics.py)
- [verify_interlayer_minimum.py](./validation/verify_interlayer_minimum.py)
- [verify_layer_observability.py](./validation/verify_layer_observability.py)
- [verify_pair_readouts.py](./validation/verify_pair_readouts.py)
- [verify_pinned_pairs.py](./validation/verify_pinned_pairs.py)
- [verify_prepared_geometry.py](./validation/verify_prepared_geometry.py)
- [verify_pulse_calibration.py](./validation/verify_pulse_calibration.py)
- [verify_relational_arrivals.py](./validation/verify_relational_arrivals.py)
- [verify_shell_layers.py](./validation/verify_shell_layers.py)
- [verify_shell_profile_response.py](./validation/verify_shell_profile_response.py)
- [verify_shell_reconstruction.py](./validation/verify_shell_reconstruction.py)
- [verify_shell_seed_costs.py](./validation/verify_shell_seed_costs.py)
- [verify_signed_shell_response.py](./validation/verify_signed_shell_response.py)
- [verify_staggered_clock_readout.py](./validation/verify_staggered_clock_readout.py)
- [verify_static_clock_source.py](./validation/verify_static_clock_source.py)
- [verify_tetrahedral_routes.py](./validation/verify_tetrahedral_routes.py)
- [verify_timed_shell.py](./validation/verify_timed_shell.py)
- [verify_two_address_preparation.py](./validation/verify_two_address_preparation.py)
- [verify_two_pulse_bridge.py](./validation/verify_two_pulse_bridge.py)
- [verify_uniform_cycle_faults.py](./validation/verify_uniform_cycle_faults.py)

### validation/active_center

- [README.md](./validation/active_center/README.md)
- [cascade_probe.py](./validation/active_center/cascade_probe.py)
- [check_interfaces.py](./validation/active_center/check_interfaces.py)
- [core_results.txt](./validation/active_center/core_results.txt)
- [ensemble_probe.py](./validation/active_center/ensemble_probe.py)
- [results.txt](./validation/active_center/results.txt)
- [spectrum_probe.py](./validation/active_center/spectrum_probe.py)
- [triplet_probe.py](./validation/active_center/triplet_probe.py)
- [verify_audit.py](./validation/active_center/verify_audit.py)
- [verify_class_operator.py](./validation/active_center/verify_class_operator.py)
- [verify_regenerated_cascade.py](./validation/active_center/verify_regenerated_cascade.py)
