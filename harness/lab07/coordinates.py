"""E04 trial. Flat row-major affine matrices operating on column vectors."""
from fractions import Fraction
from math import fsum, isfinite
from numbers import Real


def _values(values, n):
    if len(values) != n or any(isinstance(x, bool) or not isinstance(x, Real)
                               or not isfinite(x) for x in values):
        raise ValueError(f"expected {n} finite real numbers")
    return [float(x) for x in values]


def _matrix(a):
    m = _values(a, 16)
    if m[12:] != [0, 0, 0, 1]:
        raise ValueError("requires affine last row")
    return m


def multiply(a, b):
    """Compose two transforms: apply b first, then a."""
    a, b = _matrix(a), _matrix(b)
    return _matrix([fsum(a[i+k] * b[4*k+j] for k in range(4))
                    for i in range(0, 16, 4) for j in range(4)])


def point(a, v):
    a, p = _matrix(a), _values(v, 3) + [1.0]
    return _values([fsum(a[i+k] * p[k] for k in range(4))
                    for i in (0, 4, 8)], 3)


def inverse(a):
    """Invert stored binary64 coefficients exactly before conversion back to float."""
    m = _matrix(a)
    rows = [[Fraction(x) for x in m[i*4:i*4+4]] +
            [Fraction(i == j) for j in range(4)] for i in range(4)]
    for i in range(4):
        pivot = next((j for j in range(i, 4) if rows[j][i]), None)
        if pivot is None:
            raise ValueError("singular affine transform")
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [x / rows[i][i] for x in rows[i]]
        for j in range(4):
            if j != i:
                rows[j] = [x - rows[j][i] * y for x, y in zip(rows[j], rows[i])]
    return _matrix([float(x) for row in rows for x in row[4:]])


def source_matrix(metres_per_unit, axes, origin):
    """Signed, one-based source axes in canonical X,Y,Z order. Origin in source units."""
    scale, = _values([metres_per_unit], 1)
    if scale <= 0 or any(type(x) is not int for x in axes) or sorted(map(abs, axes)) != [1, 2, 3]:
        raise ValueError("need a positive scale and signed axis permutation")
    offset = _values(origin, 3)
    out = [0.0] * 16
    for i, axis in enumerate(axes):
        j = abs(axis) - 1
        coefficient = scale if axis > 0 else -scale
        out[i*4+j] = coefficient
        out[i*4+3] = -coefficient * offset[j]
    out[15] = 1.0
    return _matrix(out)


def to_canonical(v, metres_per_unit, axes, origin):
    """Rebase before scaling to reduce cancellation on large site coordinates."""
    delta = [x - y for x, y in zip(_values(v, 3), _values(origin, 3))]
    return point(source_matrix(metres_per_unit, axes, [0, 0, 0]), delta)


def to_source(v, metres_per_unit, axes, origin):
    basis = source_matrix(metres_per_unit, axes, [0, 0, 0])
    delta = point(inverse(basis), v)
    return _values([x + y for x, y in zip(delta, _values(origin, 3))], 3)
