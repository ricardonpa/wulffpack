import numpy as np
import pytest
from ase.build import bulk
from wulffpack import SingleCrystal


def test_wurtzite_fails():
    surface_energies = {
        (0, 0, 0, 1): 1,
        (1, 0, -1, 0): 2,
        (1, 1, -2, 0): 3,
    }
    prim = bulk('ZnSe', crystalstructure='wurtzite', a=4.0, c=6.6, u=0.37)
    with pytest.raises(ValueError) as excinfo:
        SingleCrystal(surface_energies, primitive_structure=prim, tol=1e-5)
        msg = str(excinfo)
        assert 'orthogonal' in msg
        assert 'closed shape' in msg
        assert 'Please review your input.' in msg


def test_wurtzite_passes():
    surface_energies = {
        (0, 0, 0, 1): 1,
        (0, 0, 0, -1): 1,
        (1, 0, -1, 0): 2,
        (1, 1, -2, 0): 3,
    }
    prim = bulk('ZnSe', crystalstructure='wurtzite', a=4.0, c=6.6, u=0.37)
    particle = SingleCrystal(surface_energies, primitive_structure=prim, tol=1e-5)
    assert np.isclose(particle.area, 4875.43351040801)
    assert np.isclose(particle.surface_energy, 7313.150265612016)
    reference_fractions = {(0, 0, 0, 1): 0.25, (0, 0, 0, -1): 0.25, (1, 0, -1, 0): 0.5}
    for facet, fraction in particle.facet_fractions.items():
        assert np.isclose(fraction, reference_fractions[facet])
