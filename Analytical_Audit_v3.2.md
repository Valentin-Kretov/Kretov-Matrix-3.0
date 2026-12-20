# v3.2 — Analytical audit of the open problems

Kretov Matrix 3.0 is the research framework of Valentin Alexandrovich Kretov. This milestone concludes the analytical audit of the v3.1 proposals. It establishes two conditional relations and records the physical and computational questions that remain open. The companion verifier uses exact balanced-ternary rationals and static cell incidence. It does not evolve or enumerate graph states.

## 1. Polarization, delay and an operational clock

The baseline site update uses the current neighbor sum. In the polarized example its magnitude is two at an affected private edge. In the documented launch each affected edge touches one port changing from zero to plus, which changes that sum by one, so the next sign stays fixed. There is no accumulator in this rule. A separate delayed-junction experiment records periods 14, 18 and 22 at delays 5, 7 and 9 for one preparation; at delays 6 and 8 the very same preparation gives period two. Thus the affine period law below is an assumption on the chosen clock branch. [Threshold proof](./Continuum_Front_and_Compensation.md) · [Delay witness](./verify_directed_junction.py)

**Conditional clock theorem.** Write $\rho$ for a stationary local fraction of polarized sites, defined with a fixed sampling rule. This fraction is distinct from the v3.1 count of ports with opposed contributions, which vanishes on both tested backgrounds. Assume the effective delay is $\tau_0+a\rho$, with $\tau_0,a\ge0$. Assume the oscillator stays on a branch with period $P(\tau)=2\tau+4$ in common coordinate ticks over the range in use. For fractional delays this requires an effective interpolation or averaging prescription. Calibrate all clocks to count the same amount of local time per full cycle, taking the rate at $\rho=0$ to be one. Then, with $P_0=2\tau_0+4$,

$$
 R(\rho)=\frac{P_0}{P(\tau_0+a\rho)}=\frac{1}{1+\kappa\rho},
 \qquad \kappa=\frac{2a}{P_0}=\frac{a}{\tau_0+2}.
$$

Indeed $P=P_0+2a\rho$. Writing $x=\kappa\rho$, the exact remainder in the linear approximation is $R-(1-x)=x^2/(1+x)$. If only a leading linear delay law is assumed, only the leading clock-rate term is fixed.

With signature $(-,+,+,+)$, units $c=1$, and clocks at rest in a common stationary chart, **if** this calibrated rate measures proper time per unit coordinate time, then

$$
 \sqrt{-g_{00}}=R,\qquad
 g_{00}=-(1+\kappa\rho)^{-2}=-1+2\kappa\rho+O((\kappa\rho)^2).
$$

This identification specifies one operational metric component in that chart. The microscopic rule still needs a mechanism for accumulation, a calibration of $a$, and a test that distinct clock designs measure the same rate. Spatial components, a field equation, and coupling to sources remain open.

**Directional averaging.** In cell translation units, the axis, face-diagonal and body-diagonal directions have squared lengths 1, 2 and 3, asymptotic times 6, 8 and 12, and multiplicities 6, 12 and 8. Uniformly averaging squared slowness yields $1/c_0^2=492/13$. Averaging squared speed instead gives $17/624$, distinct from $13/492$. The choice of average does not change the polyhedral arrival cone.

## 2. A variational centering relation and the Koide phase

**Conditional minimization theorem.** Use a real, unwrapped scalar coordinate $\theta$. Label each of the six intersection ports by one, and each of the other 21 addresses (20 vertex or edge sites and the pinned center) by zero. Include the center in the cost with the same weight as every other address. If mismatch is measured by equal-weight squared error, its energy is

$$
 J(\theta)=6(\theta-1)^2+21\theta^2
          =27(\theta-2/9)^2+14/3.
$$

The square has a strictly positive coefficient, so the unique real minimizer is $\theta_*=2/9$. The center's *label* is fixed at zero; $\theta$ is a fitted common coordinate, not the numerical center trit. The unit label and the cost are part of the hypothesis. If the center is omitted, the minimizer is $6/26=3/13$. Giving each port weight two instead gives $12/33=4/11$. These changes preserve the cell geometry.

For the isolated symmetric cell the convergence argument uses a function of **two successive trit states** and symmetric adjacency. With symmetric coupling $W$, one sign convention gives $2y^{T}Wx-\|x\|^2-\|y\|^2$ for successive trit states $x,y$. The update increases this quantity strictly unless the new state repeats the state two ticks earlier. It has no continuous phase parameter. An independent reduction of that dynamical function to $J$ would be required to claim that physical frustration selects $\theta_*$. A periodic angular cost could have a different minimizer. Interpreting $\theta_*$ as an angle in radians in a lepton mass formula is another assumption. [Convergence argument](./verify_branch_cascade.py)

**Representation and mass statements.** Over the complex numbers $\Delta(27)$ has nine one-dimensional irreducible representations and two conjugate three-dimensional ones. The dimension sum is $27=9\cdot1^2+2\cdot3^2$. A triplet can accommodate three components. Assigning physical generations and determining their dynamics requires additional input.

In the Koide ansatz take $r_j=\sqrt{m_j}=A(1+u_j)$ with $A>0$, all $r_j\ge0$, and $u_j=\sqrt{2}\cos(\theta+2\pi j/3)$ for $j=0,1,2$. Then $\sum u_j=0$ and $\sum u_j^2=3$. The algebra gives $\sum r_j^2/(\sum r_j)^2=6/9=2/3$ for every admissible phase. Substituting $2/9$ radians gives $m_\mu/m_e\simeq206.770316$ for the ordered masses. CODATA 2022 gives $206.7682827(46)$. The phase $2/9$ in this parametrization already appears in the literature. [Representations, Appendix A](https://arxiv.org/abs/1601.03300) · [Phase parametrization and prior work](https://arxiv.org/abs/1301.4143) · [NIST muon/electron ratio](https://physics.nist.gov/cuu/Constants/Table/allascii.txt)

The proposed three terms for inverse alpha sum to $137+26/27^2+6/27^3=899093/6561$, or $137.0359701265\ldots$. The CODATA 2022 value is $137.035999177(21)$. The discrepancy exceeds the quoted uncertainty. A series interpretation needs an independently specified recurrence and a remainder bound. [NIST inverse fine-structure constant](https://physics.nist.gov/cuu/Constants/Table/allascii.txt)

## 3. Delay, a reversible gate and composition

A one-tick buffer shifts a stream and preserves XOR when applied to both input streams. Copies, shifts and affine bit operations alone cannot produce a product of two independent control bits. For Toffoli the target with incoming target zero is $ab$. Its values at control inputs $00,10,01,11$ are $0,0,0,1$, whose mixed difference is one modulo two. For every affine Boolean map this difference is zero. This obstruction applies only to delay and affine routing. The ternary automaton also has nonlinear junctions.

The outstanding constructive test is one fixed physical encoding, one circuit and a common read time that realize $(a,b,c)\mapsto(a,b,c\mathbin{\oplus}ab)$ on all eight inputs, preserve both controls, and supply outputs usable by another copy. A timing coincidence gives no such wiring or composition theorem. [Existing cascade audit](./verify_branch_cascade.py)

## Reproduction

Run `python verify_open_problems_closure.py` from the repository root with Python 3.9 or later and assertions enabled. The script checks rational identities, coefficients of the complete square, the tabulated delay examples, and the mixed-difference obstruction. The published trigonometric parametrization is reduced analytically before entering the rational kernel. The verifier imports the CODATA comparison as a rational number through the input boundary.
