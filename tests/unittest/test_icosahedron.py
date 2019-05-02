#!/usr/bin/env python

import unittest

import numpy as np
from ase.build import bulk
from ase import Atoms
from wulffpack import Icosahedron
from wulffpack.core import Nanoparticle
from wulffpack.core.geometry import get_angle


class TestIcosahedron(unittest.TestCase):
    """Test of base class Icosahedron"""

    def __init__(self, *args, **kwargs):
        super(TestIcosahedron, self).__init__(*args, **kwargs)
        self.natoms = 500
        self.surface_energies = {(1, 1, 1): 1.2}
        self.twin_energy = 0.1
        self.lattice_parameter = 4.0
        self.chemical_symbol = 'Pd'

    def shortDescription(self):
        """Silences unittest from printing the docstrings in test cases."""
        return None

    def setUp(self):
        """Setup before each test."""
        self.particle = Icosahedron(surface_energies=self.surface_energies,
                                    twin_energy=self.twin_energy,
                                    natoms=self.natoms,
                                    chemical_symbol=self.chemical_symbol)

    def test_init(self):
        """Tests that initialization of tested class works."""
        particle = Icosahedron(surface_energies=self.surface_energies,
                               twin_energy=self.twin_energy)
        self.assertIsInstance(particle, Icosahedron)
        self.assertIsInstance(particle, Nanoparticle)
        self.assertEqual(particle._ngrains, 1)
        self.assertEqual(len(particle.forms), 3)

    def test_atoms(self):
        """Tests atoms property"""
        atoms = self.particle.atoms
        self.assertEqual(atoms.get_chemical_formula(), '{}561'.format(self.chemical_symbol))

    def test_get_two_fivefold_axes(self):
        """Tests function to get two fivefold axes"""
        fivefolds = self.particle._get_two_fivefold_axes()
        self.assertIsInstance(fivefolds, tuple)
        self.assertEqual(len(fivefolds), 2)
        for fivefold in fivefolds:
            self.assertIsInstance(fivefold, np.ndarray)
        self.assertAlmostEqual(get_angle(*fivefolds), 1.10714871779)