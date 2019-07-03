#!/usr/bin/env python

import unittest

import numpy as np
from ase.build import bulk
from wulffpack import SingleCrystal
from wulffpack.core import BaseParticle


class TestSingleCrystal(unittest.TestCase):
    """Test of class SingleCrystal"""

    def __init__(self, *args, **kwargs):
        super(TestSingleCrystal, self).__init__(*args, **kwargs)
        self.natoms = 230
        self.surface_energies = {(1, 1, 1): 1.0,
                                 (1, 0, 0): 2 / np.sqrt(3),  # should lead to RTO
                                 (2, 1, 1): 1.7}
        self.chemical_symbol = 'Pd'
        self.prim = bulk(self.chemical_symbol,
                         crystalstructure='fcc',
                         a=3.9)

    def shortDescription(self):
        """Silences unittest from printing the docstrings in test cases."""
        return None

    def setUp(self):
        """Setup before each test."""
        self.particle = SingleCrystal(surface_energies=self.surface_energies,
                                      primitive_structure=self.prim,
                                      natoms=self.natoms)

    def test_init(self):
        """Tests that initialization of tested class works."""
        particle = SingleCrystal(surface_energies=self.surface_energies,
                                 primitive_structure=self.prim,
                                 natoms=self.natoms)
        self.assertIsInstance(particle, SingleCrystal)
        self.assertIsInstance(particle, BaseParticle)
        self.assertEqual(len(particle.forms), 2)

        proportions = particle.facet_proportions
        self.assertAlmostEqual(proportions[(1, 1, 1)], 0.77599076)
        self.assertAlmostEqual(proportions[(1, 0, 0)], 0.22400924)

        particle = SingleCrystal(surface_energies=self.surface_energies)
        self.assertIsInstance(particle, SingleCrystal)
        self.assertIsInstance(particle, BaseParticle)
        self.assertEqual(len(particle.forms), 2)

    def test_volume(self):
        """Tests the volume property"""
        target_volume = self.prim.get_volume() * self.natoms / len(self.prim)
        self.assertAlmostEqual(self.particle.volume, target_volume)

    def test_facet_proportions(self):
        """Tests facet proportions properties"""
        proportions = self.particle.facet_proportions
        self.assertAlmostEqual(proportions[(1, 1, 1)], 0.77599076)
        self.assertAlmostEqual(proportions[(1, 0, 0)], 0.22400924)

    def test_average_surface_energy(self):
        """Tests average surface energy property"""
        target = 0.77599076 * 1.0 + 0.22400924 * 2 / np.sqrt(3)
        self.assertAlmostEqual(self.particle.average_surface_energy, target)

    def test_atoms(self):
        """Tests atoms property"""
        atoms = self.particle.atoms
        self.assertEqual(atoms.get_chemical_formula(), '{}201'.format(self.chemical_symbol))
