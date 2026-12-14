# Two seeds select the full-shell outcome in five ticks

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

Use the labelled 26-node shell, zero center and synchronous negative-sign update of [Full shell dynamics](Full_Shell_Dynamics.md). A seed is a nonzero trit in the initial snapshot. There is no subsequent input. The cost of reaching a specified attractor is the smallest initial number of nonzero shell nodes among all trajectories ending there.

## Two-seed theorem

Choose one edge node from the 12-node part E and one node from the complementary 14-node part R. Give them signs a and b, respectively. All other trits start at zero. At tick five every E node has sign -b and every R node has sign -a. At each earlier tick at least one shell node is zero.

* Equal seed signs reach the cycle alternating between the all-plus and all-minus shells.
* Opposite signs reach a fixed state with opposite uniform signs on the two parts.

**Proof.** From a single seed, the support after t ticks consists exactly of the endpoints of shell walks of length t starting there. Inductively, all contributions at the next tick have the same sign, which reverses with each step. The two parts alternate along a walk. Seeds starting in opposite parts therefore occupy disjoint parts at every tick and each propagates without cancellation by the other. The remaining distance assertion is a finite property of this labelled graph. The verifier steps the original automaton on all 168 cross-part address pairs and all four sign choices, checks incomplete coverage at ticks zero through four, and checks both uniform part signs at tick five. One further update verifies the stated outcome.

Seeds confined to a single part always leave the other part of the alternating support empty. Thus two seeds are necessary for the uniform cycle. At cost two the equal-sign, cross-part placements above are precisely its possible starts.

## Minimum cost across all attractors

For fixed label i let aᵢ and bᵢ be the least costs of E and R words converging to their respective halves under two ticks. The halves evolve independently every two ticks, so the exact minimum for fixed state i is aᵢ+bᵢ. For the two-cycle defined by distinct labels i and j, the minimum is the smaller of aᵢ+bⱼ and aⱼ+bᵢ. Each minimum is attained by combining minimizing half-words.

The verifier examines all 531,441 edge words and 4,782,969 complementary words. It reports the cost distribution for all 2,391 fixed states and all 2,857,245 two-cycles. Two cycles have minimum cost one. Two nonzero fixed states have minimum cost two. The largest minimum is 21: exactly 96 fixed states and 4,560 cycles require that many initial trits. This cost refers to one-time preparation with the center held at zero.

## Reproduce

From the repository root, with Python 3 and NumPy installed and assertions enabled, run:

```sh
python -m validation.verify_shell_seed_costs
```

[Verification script](verify_shell_seed_costs.py)
