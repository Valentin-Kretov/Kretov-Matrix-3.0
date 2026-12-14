# Fixed states, two-cycles and the 18-tick bound for the full shell

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

This result extends [pairwise balance](../Pairwise_Balance.md) to all scalar trit assignments on the 26 shell nodes. It uses the [labelled cell](../geometry/cell.py) and the [synchronous update](../dynamics/ternary_automaton.py) with the center held at zero. Each shell node takes the negative sign of the exact sum of its neighbors. The initial shell may violate antipodal balance.

| Quantity | Exact count |
|---|---:|
| Initial shell assignments | 2,541,865,828,329 |
| Fixed states | 2,391 |
| Distinct two-cycles (phases counted together) | 2,857,245 |
| Initial states ending at a fixed state | 468,038,123,339 |
| Initial states ending on a two-cycle | 2,073,827,704,990 |
| Maximum ticks to first periodic state | 18 |
| Initial states attaining the maximum | 255,091,680 |
| Initial states reaching the all-zero shell, including zero itself | 91 |

## Why there are only two types of outcome

Let A be the symmetric shell adjacency matrix. For consecutive snapshots x and y define F(x,y) = 2 xᵀAy + xᵀx + yᵀy. For a fixed integer neighbor sum h, the trit z minimizing 2hz + z² is uniquely the negative sign of h, including zero when h is zero. Consequently, for z = T(y), F(y,z) is strictly smaller than F(y,x) unless z=x. Symmetry gives F(y,x)=F(x,y). On this finite state space a strictly decreasing sequence must stop, at which point the trajectory repeats after one or two steps.

## Exact decomposition and counting

Let e denote the 12 edge-node trits and r the other 14 shell trits. Every shell adjacency crosses this partition. Thus T(e,r)=(f(r),g(e)). A fixed configuration is specified by an edge word e satisfying f(g(e))=e, with r=g(e). The verifier finds 2,391 such words. Taking the edge half of one fixed configuration and the other half of a distinct fixed configuration produces a two-cycle. Conversely, crossing the halves of the two phases of any two-cycle reconstructs its unordered pair of fixed configurations. There are therefore 2,391 × 2,390 / 2 distinct two-cycles.

For the entry-time calculation start with E₀ and R₀, the fixed sets of the two-step maps fg and gf. Their Cartesian product is the full periodic set. At each step take Eₜ₊₁ = g⁻¹(Rₜ) and Rₜ₊₁ = f⁻¹(Eₜ). The product of their sizes counts all initial states periodic by tick t, including those already periodic at tick zero. The first complete coverage occurs at tick 18. Subtracting coverage at tick 17 gives the count attaining the bound.

For each fixed background i, count the initial edge words and rest words converging to its corresponding halves under the two-step maps. Denote these counts by aᵢ and bᵢ. Exactly aᵢbᵢ full assignments reach fixed background i. Assignments with two different eventual labels reach the cycle determined by those labels. For the zero background the two factors are 7 and 13.

## Extinction is decided in one tick

Let y = T(x). If T(y) is the zero shell, then Ay = 0. By symmetry of the shell adjacency matrix,

    0 = xᵀAy = (Ax)ᵀy = −Σᵥ |(Ax)ᵥ|.

Thus Ax = 0 and y was already zero. Applying this implication backwards rules out any first arrival at zero after tick one. The initial local criterion is exact: eventual extinction occurs precisely when every shell node has neighbor sum zero in the initial snapshot. The center stays clamped throughout.

The verifier also counts the one-step preimages directly: seven edge words and thirteen rest words can independently give zero on the opposite half. Among their 91 combinations, one starts at zero and the remaining 90 first reach zero at tick one.

## The largest basins

Rank outcomes by the number of full initial shell assignments that eventually reach them. Two fixed states tie for the largest fixed-state basin: the 12 edge nodes have one common nonzero sign and the other 14 nodes have the opposite sign. Each attracts 156,178 × 1,446,661 = 225,936,621,658 assignments.

The unique largest cycle alternates between the all-plus shell and the all-minus shell. Its two underlying fixed labels are the two fixed states above. For distinct fixed labels i and j, the cycle basin has size aᵢbⱼ + aⱼbᵢ. Global sign symmetry makes the two terms equal for the winning pair, giving 451,873,243,316 assignments. The verifier checks this maximum and its uniqueness over all unordered pairs.

## Reproduce

From the repository root, with Python 3 and NumPy installed, run:

```sh
python -m validation.verify_full_shell_dynamics
```

The [verifier](verify_full_shell_dynamics.py) computes every local update using the project's balanced-ternary addition, negation and sign. Integer array indices encode words for exhaustive lookup. Counts use exact integers. The enumeration covers 531,441 edge words and 4,782,969 rest words, representing every full configuration by its unique pair of halves.
