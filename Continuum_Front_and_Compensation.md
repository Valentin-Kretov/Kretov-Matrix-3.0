# A continuum limit for first arrival in a ternary cell network

**Research framework** — Kretov Matrix 3.0, Valentin Alexandrovich Kretov. This calculation uses the published dual-tetrahedral cell and pinned-center baseline. The periodic connections below are a specified extension. The trits and updates are exact. Real coordinates enter at the macroscopic limit.

## The recursive topology

The baseline update at a mobile address is

$$
s_v(t+1)=-\operatorname{sgn}\!\sum_{u\sim v}s_u(t),\qquad s_C(t)=0.
$$

With graph Laplacian $L=D-A$, the neighbor sum is $(Ds-Ls)_v$. The update applies a sign to that sum. The Laplacian identity supplies no second time difference. The group law on the 27 addresses does not specify spatial translations or intercell edges. The four-cycle junction experiment uses a different sign at shared sites.

**Proposition.** At every depth of the published common-center construction, the time series on each shell depends only on that copy's initial shell state. The same holds for any two distinct copies in the infinite hierarchy. The only common site is the pinned center. Deleting its identically zero contribution gives independent shell updates, and induction gives independence at all ticks. The nominal address count $27^n$ adds no paths. The response in a second copy to a localized perturbation of the first is exactly zero at every scale.

## A regular periodic extension

Index copies of the cell by $z\in\mathbb Z^3$. Assign ports $X_{ab},X_{ac},X_{ad}$ to the positive directions and their complements $X_{cd},X_{bd},X_{bc}$ to the corresponding negative directions. Identify each positive port with the next cell's negative port along that direction. There is one shared trit per such interface. Keep the 20 vertex and edge sites in each copy private. Pinned centers contribute zero even if identified globally. Apply the baseline negative sign at every mobile site, including an interface. The basis indexes cell translations. Each cell retains its own dual-tetrahedral incidence graph. The allowed fields need not be antipodally balanced in every perturbed cell.

**Observable.** On the zero background, initialize all six ports of cell 0 at $+$ and release them. The arrival time $D(z)$ is the first tick when any port of cell $z$ differs from its unperturbed control. It measures first passage. The interface with a cell one axial step away already carries the input at tick zero.

**Theorem.** For $z\ne0$, let $l=\|z\|_1$, $m=\|z\|_\infty$, and $[r]_+=\max(r,0)$. Then

$$
 D(z)=4(l-1)+2[2m-l-1]_+,\qquad D(0)=0.
$$

With cell spacing and tick duration both scaled by $\varepsilon$, the arrival times converge locally uniformly:

$$
 \varepsilon D(\lfloor x/\varepsilon\rfloor)\longrightarrow
 T(x)=4\|x\|_1+2[2\|x\|_\infty-\|x\|_1]_+ .
$$

**Proof.**

1. At a fixed tick all nonzero trits have the same sign, which reverses at the next tick. A site is active exactly when it is the endpoint of a walk of that tick length from the seed. Earliest arrival therefore equals shortest-path distance in the mobile graph. Repeated walks or bipartite parity have no effect on earliest arrival.
2. Within a single cell, distinct noncomplementary ports are four edges apart. Their same-tetrahedron edge neighbors meet a common vertex, and there is no two-edge path. Complementary ports are six edges apart. Their edge neighbors have disjoint vertex labels on each tetrahedron and have no common port, so there is no four-edge path. For example, on one tetrahedron the edge-label sequence $ab,ac,cd$ realizes a six-edge path from $X_{ab}$ to $X_{cd}$. The pinned center cannot transmit a signal.
3. Decompose a shortest mobile path into successive cell crossings, with free choice of a source and target port. An immediate reversal would revisit the same shared port and can be removed. For $N$ boundary crossings there are $N-1$ passages through intervening cells. Each turn costs at least four ticks; continuing straight costs at least six. A path may touch another port without crossing it. The within-cell lower bound still applies. If $q$ crossings are on the dominant axis, the other $N-q$ crossings can separate its steps into at most $N-q+1$ runs. Since $q\ge m$, at least $[2m-N-1]_+$ successive pairs go straight. Total cost is at least $4(N-1)+2[2m-N-1]_+$. This is increasing in $N$, and $N\ge l$.
4. A monotone path with $N=l$ attains the bound. If the dominant step outnumbers all other steps plus one, interleave the minority steps between dominant runs. This leaves exactly $2m-l-1$ straight passages. Otherwise arrange the three step types with no identical neighbors. Write down $m$ dominant steps. If the minority counts sum to $m-1$, place them in the internal gaps. If their sum is at least $m$, use the $m$ gaps immediately after the dominant steps, including the last one. Fill distinct gaps from the left with the second type and from the right with the third. Every internal gap is occupied. Any overlap puts two different minority types in one gap. Each passage realizes the local minimum in step 2. This proves the formula. Its difference from $T(z)$ is bounded by six ticks uniformly in $z$. Rounding coordinates incurs a further bounded error before scaling.

**Continuum PDE.** With $T(0)=0$, the distance solves the anisotropic eikonal equation $H(\nabla T)=1$ off the source, in the viscosity sense at corners, where

$$
 H(p)=\sup_{T(v)\le1}p\cdot v
 =\max\left\{\max_i\frac{|p_i|}{6},\
                \max_{i<j}\frac{|p_i|+|p_j|}{8}\right\}.
$$

The unit ball of $T$ is the convex hull of the axial velocities $\pm e_i/6$ and the alternating-axis velocities $(\pm e_i\pm e_j)/8$ for $i\ne j$. To see this, pair as much dominant displacement with minority displacement as possible and take any excess straight. When no coordinate dominates, the nonnegative pair amounts are $(|v_i|+|v_j|-|v_k|)/2$ for the three unordered pairs. These decompositions use exactly time $T(v)$. Conversely every listed velocity has $T=1$ and $T=\max(4\|v\|_1,2\|v\|_1+4\|v\|_\infty)$ is convex. This proves the formula for $H$. Every supporting gradient at $x\ne0$ pairs to $T(x)$ with $x$ and has dual norm 1. This gives the eikonal equation. It describes the arrival surface. The signed field behind it is a separate observable.

**Cone test.** $T(e_1)=T(e_2)=6$, while $T(e_1+e_2)=T(e_1-e_2)=8$. The squared times violate the parallelogram identity, with $128\ne144$. Even a constant anisotropic positive quadratic spatial form cannot describe this reciprocal homogeneous front. A translation-invariant Lorentzian null cone with reversible travel times would give a quadratic spatial travel norm, since reversibility removes the time-space cross term. The computed front is polyhedral. Its axial and face-diagonal squared Euclidean speeds are respectively $1/36$ and $1/32$ in the chosen units. Changing the unit of time preserves their ratio. Other observables and other interface rules are outside this conclusion.

## A counterexample to a density-only speed law

Define $\rho$ on the unperturbed background using the two-cell convention. A shared port counts when one cell supplies $+2$ and the other supplies $-2$, in either order. The following stationary backgrounds on the same periodic network have $\rho=0$ everywhere and zero signed cell sum.

* **Quiet.** All trits are zero. The released port perturbation travels with the exact front derived above.
* **Polarized.** All four positive-tetrahedron vertices are $+$ and its six edge sites are $-$. Give their antipodes opposite trits. Set every port to 0. Each vertex receives three identical trits. Each edge receives two identical vertex trits and a zero port. Each cell's own input at each port is $+1-1=0$. The background is stationary. Apply the same six-port perturbation. Each private edge touches only one port. Its input changes by at most one from magnitude two, so its output is unchanged. The vertices and the next port trits see unchanged edge trits. After one tick the entire field equals its control and remains there.

The second argument also holds for a single port edit and for oppositely signed edits at paired ports. Thus the stated compensation density alone cannot predict even whether this probe propagates across all these backgrounds. A different compensation observable or a restricted ensemble requires its own test.

There is a related invariant sector even if the junction alone uses the reversed sign from the four-cycle experiments. Give each copy its own trits $a,b$ on the positive vertices and edges, respectively, and their opposites on the negative tetrahedron. All ports are zero. Every cell then supplies zero to each shared port, so either sign at a junction gives zero. Within each copy the exact update is $(a,b)\mapsto(-b,-a)$ regardless of the labels in neighboring copies. In particular $b=-a$ gives independent static cell labels with arbitrary spatial variation. This sector by itself does not exclude traveling modes in a different preparation.

## One simulation on one lattice

The companion script evolves the signed update on one periodic array of $19^3=6859$ cells using the same perturbation on both backgrounds. The torus is a simulation boundary; the proof uses the infinite network. Because the formula is nondecreasing in the absolute coordinate displacements, nearest coordinate representatives minimize it among periodic images. The verifier checks the first arrivals (including those still out of range) at **every cell** through tick 60.

| Offset scale $n$ | First tick at $(n,0,0)$ | First tick at $(n,n,0)$ |
|---:|---:|---:|
| 1 | 0 | 4 |
| 2 | 6 | 12 |
| 4 | 18 | 28 |
| 8 | 42 | 60 |

The polarized trial agrees with its control at every mobile address after the first update. Run the companion verifier from the project root using Python 3 with assertions enabled. Site addresses and report indices are ordinary integers. Site sums and signs use the project's balanced-ternary engine.

## What would establish a physical wave sector?

Specify the infinite gluing, generator, background class, measured amplitude, space and time scaling, and admissible perturbations. Identify a mode with a surviving macroscopic amplitude and demonstrate long-wavelength dispersion and convergence for that amplitude. For a metric interpretation the limiting principal symbol must supply a Lorentzian quadratic cone. A propagation metric for a probe still needs a separate dynamical equation, including its response to sources, to yield Einstein gravity.

**Primary sources.** [Labelled cell](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/e65486a55b01d5bc9e4ca75cf2c86d9f65b74999/geometry/cell.py) · [Baseline automaton](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/e65486a55b01d5bc9e4ca75cf2c86d9f65b74999/dynamics/ternary_automaton.py) · [Recursive topology](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/e65486a55b01d5bc9e4ca75cf2c86d9f65b74999/fractal/recursive_cell.py) · [Prior first-arrival analysis](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/e65486a55b01d5bc9e4ca75cf2c86d9f65b74999/validation/First_Arrival_Event_Distances.md) · [Junction update](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/blob/e65486a55b01d5bc9e4ca75cf2c86d9f65b74999/verify_wave_chain.py) · [M. Visser, Acoustic black holes](https://arxiv.org/abs/gr-qc/9712010).
