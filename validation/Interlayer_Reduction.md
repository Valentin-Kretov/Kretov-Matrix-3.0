# The 36 interlayer equations determine the shell field

Kretov Matrix 3.0 · Framework by Valentin Alexandrovich Kretov

Assign a scalar trit to each nonzero trit address. Impose exact integer balance on each of the 36 interlayer triples from the [layer enumeration](Shell_Triple_Layers.md). These equations imply all eight middle-layer balances and admit exactly the seven fields listed in [Layer observability](Layer_Observability.md).

Write the six inner values as a±, b±, c±, with the subscript selecting an address. Each (1,1,2) triple fixes its middle value to the negative sum of its two inner values. At the positive corner the three (1,2,3) equations then give the same value in three forms:

    b+ + c+ - a- = a+ + c+ - b- = a+ + b+ - c-

Consequently each opposite inner pair has the same exact sum H. For any corner, the same substitution gives its value as the sum of the three inner values on its chosen sides minus H. If H=1, each axis has a positive side and a zero side. The corner on all three positive sides would carry 2. If H=2, two positive inner values already force a middle value of -2. Sign reversal excludes the negative cases. Thus H=0. Substitution now gives the field ax+by+cz. Two nonzero coefficients would force a middle address to carry 2 by aligning its two signs. This leaves the zero field and the six signed coordinates, each of which satisfies every triple. This is a sufficient family of equations; its smallest equivalent subfamily is an open question here.

## Sampling at different ticks

For the existing balanced-pair automaton write the state as (e,v), the six edge pairs and the seven remaining pairs. Its update is (f(v),g(e)), with f(0)=g(0)=0. Reading the inner, middle and corner layers on consecutive ticks of the trajectory starting at (e,0) always returns zeros. The middle-time state is (0,g(e)). Enumerating all 729 choices of e gives 269 distinct such states. This supplies a lower bound for ambiguity of that transcript. It assumes the middle layer is assigned to the edge pairs. It does not impose simultaneous static balance on all three ticks.

Run the [finite check](verify_timed_shell.py) with python -m validation.verify_timed_shell.
