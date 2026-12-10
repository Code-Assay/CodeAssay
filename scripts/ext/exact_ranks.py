"""Ties for rank tests and rank correlations.

A rank test and a rank correlation use only the order and the ties of their values. The values that the
analysis scripts rank are whole counts, ratios of whole counts, or sums, means and differences of such
ratios. In floating point, two equal values of this kind can come out as numbers that differ in their last
digits, and a rank function then gives them different ranks. Where a script has the whole counts or exact
fractions at hand, it ranks those. The functions below are for the other places.

`codes` returns whole numbers that have the order of the values and in which values closer than TOL,
relative to their size, are tied. Rounding error of the ranked values is below 1e-12. Two different exact
values lie much further apart than TOL, since they are ratios with denominators of at most a few thousand or
sums and differences of such ratios over the same cells. `signed_codes` does the same for a signed-rank test:
a difference closer to zero than TOL becomes 0, and every other difference becomes the code of its size
with its sign.

The functions compute no result. They only prepare values for a rank function.
"""
from __future__ import annotations

import numpy as np

TOL = 1e-9


def codes(values) -> np.ndarray:
    """Whole numbers with the order of the values. Values closer than TOL (relative to their size, and absolute
    for sizes below 1) get the same number. NaN is not allowed."""
    v = np.asarray(values, dtype=float)
    if np.isnan(v).any():
        raise ValueError("codes: a value is missing")
    flat = v.ravel()
    order = np.argsort(flat, kind="stable")
    s = flat[order]
    step = np.ones(len(s), dtype=np.int64)
    if len(s):
        step[0] = 0
        step[1:] = np.diff(s) > TOL * np.maximum(1.0, np.abs(s[1:]))
    out = np.empty(len(s), dtype=np.int64)
    out[order] = np.cumsum(step)
    return out.reshape(v.shape)


def signed_codes(differences) -> np.ndarray:
    """Whole numbers for a signed-rank test: 0 for a difference that is zero within TOL, and for every other
    difference the code of its size (from 1) with its sign."""
    d = np.asarray(differences, dtype=float)
    if np.isnan(d).any():
        raise ValueError("signed_codes: a value is missing")
    size = np.abs(d)
    zero = size <= TOL * max(1.0, float(size.max()) if size.size else 1.0)
    out = np.zeros(d.shape, dtype=np.int64)
    if (~zero).any():
        out[~zero] = (codes(size[~zero]) + 1) * np.sign(d[~zero]).astype(np.int64)
    return out
