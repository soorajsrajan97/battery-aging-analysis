"""Turn MATLAB battery test files into plain Python cycles."""

import numpy as np
from scipy.io import loadmat


def load_mat_file(path):
    """Return one dict per cycle: {'cycle_type': str, 'data': {field: np.ndarray}}.

    Expects the NASA PCoE layout: one top-level struct holding a ``cycle``
    array, each cycle with a ``type`` and a ``data`` struct of measured signals.
    """
    mat = loadmat(str(path), squeeze_me=True, struct_as_record=False)
    variables = [key for key in mat if not key.startswith('__')]
    if len(variables) != 1:
        raise ValueError(f"{path}: expected exactly one variable, found {variables}")

    cycles = np.atleast_1d(getattr(mat[variables[0]], 'cycle'))
    return [
        {
            'cycle_type': str(cycle.type),
            'data': {
                name: _signal(getattr(cycle.data, name))
                for name in cycle.data._fieldnames
            },
        }
        for cycle in cycles
    ]


def _signal(values):
    """Cast to float, but keep complex impedance spectra complex."""
    values = np.atleast_1d(values)
    return values if np.iscomplexobj(values) else values.astype(float)
