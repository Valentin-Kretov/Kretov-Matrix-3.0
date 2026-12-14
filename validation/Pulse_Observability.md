# Observing pulses on the four-stage ternary cycle

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

This experimental protocol uses a static background from the [seven shell fields](Layer_Observability.md). One tick rotates the center and three uniform layer offsets from (c,u1,u2,u3) to (u3,c,u1,u2). An address reports its background trit plus its layer offset modulo three. Reported charge is the exact sum of the three signed readings. Stage rotation and uniform modulation are choices of this protocol.

## One pulse

Seven quiescent backgrounds and fourteen signed four-cycles give 63 states. Four ordered reads of any middle triple distinguish all 63. For a nonzero background the observed triple permutes the three trits and its charge stays zero. On the zero background the pulse gives three equal signed readings. Separately, if the only constraints are the 13 central congruences, all 27 words on a middle triple remain possible for each central trit. The active-center experiment observes a finite trit under a specified update.

## Exactly two pulses

Use a synchronized four-tick window and unordered pulses with two signs and four phases. When two offsets coincide, combine them either by addition modulo three or by the sign of their exact sum. In both tests the final offset acts on the background by modular addition. With a known background, 32 of 36 scenarios decode uniquely. The four choices of phase for an opposite coincident pair produce one identical sequence of zero offsets. A same-sign coincident pair has opposite effective signs under the two collision rules. Two initially distinct phases never meet under stage rotation.

## One extra trit suffices to calibrate the background

Read an ordered middle triple for four ticks. At the first tick also read the opposite address of any one member. If their readings are p and q, the unknown background contributes b and -b, while the common offset u contributes twice. Hence p+q equals 2u modulo three, and u equals -(p+q) modulo three. Removing u from the first triple gives the full background word. Comparison with that word recovers all four offsets. Each possible background word labels exactly one of the seven global fields.

Without the extra reading, the 252 background-and-pair scenarios produce 152 singleton, 36 double and seven quadruple transcript classes. With it they give 224 singleton and seven quadruple classes. All eight triples and all three choices of opposite address give the same counts, under either collision rule. Thus one extra trit sample is optimal for attaining known-background performance **when retaining the original four triple readings**. Each remaining quadruple is a fully cancelled pair on a fixed background. Its four possible histories already coincide in the encoded state; no later observation of that state can recover the lost phase.

## Two routed cells

At the selected gate cross-connect the outgoing links of the two cycles to the successor stage in the other cell, retaining the pulse sign. A pulse from center A at tick zero reaches center B at tick four for both gates. The B middle-layer reading changes at tick two for the face gate and tick six for the corner gate. Return to center A occurs at tick eight. For each fixed gate, eight consecutive B readings distinguish all 112 choices of B background, sign and phase. A geometrically identified shared node would require its own update rule.

## Reproduce

Run from the root with assertions enabled:

    python -m validation.verify_active_center
    python -m validation.verify_two_pulse_bridge
    python -m validation.verify_pulse_calibration
