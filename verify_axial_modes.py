"""Gamma27. Integer certificate for centre and coherent antipodal-pair gains."""
from geometry.gamma27 import ADJACENCY, CENTER, laplacian


def require(test, label):
    if not test:
        raise ValueError(label)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def main():
    # Unnormalised even modes at eigenvalue 3.
    modes = [{x: 2-3*x[i]**2 for x in ADJACENCY} for i in range(3)]
    for i, f in enumerate(modes):
        require(laplacian(f) == {x: 3*y for x, y in f.items()}, "axial mode")
        for j, g in enumerate(modes):
            require(sum(f[x]*g[x] for x in f) == 54*(i == j), "Gram matrix")
    def sample(x):
        return tuple(f[x] for f in modes)

    centre = sample(CENTER)
    ports = [p for p in ADJACENCY[CENTER] if 1 in p]
    require(len(ports) == 3, "three axes")
    for p in ports:
        b = sample(p)
        require(b == sample(tuple(-x for x in p)), "even response")
        for q in ports:
            require(dot(b, sample(q)) == 9*(p == q), "orthogonal ports")
        # d is the negative contrast of one end. The unit coherent pair
        # contributes sqrt(2)*d. Equal incident norms, not equal site amplitudes.
        d = tuple(1-x for x in b)
        require(sum(b) == 3 and dot(d, centre) == 0, "contrast")
        require(dot(centre, centre) == 2*dot(d, d), "balanced gains")
        require(9*dot(centre, centre) == 2*54, "central gain")
        # Q for positive readouts after any sum-preserving orthogonal rotation.
        require(3*(dot(centre, centre)+2*dot(d, d)) == 2*sum(centre)**2, "cone")
        require(2*(dot(centre, centre)+dot(d, d)) == sum(centre)**2, "single end")
    print("Gamma27 PASS | 3 coherent pairs | Q=2/3 | one-end control Q=1/2")


if __name__ == "__main__":
    main()
