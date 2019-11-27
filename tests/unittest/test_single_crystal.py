#!/usr/bin/env python

import unittest

import numpy as np
from ase.build import bulk
from wulffpack import SingleCrystal
from wulffpack.core import BaseParticle
from matplotlib.colors import to_hex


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

        fractions = particle.facet_fractions
        self.assertAlmostEqual(fractions[(1, 1, 1)], 0.77599076)
        self.assertAlmostEqual(fractions[(1, 0, 0)], 0.22400924)

        particle = SingleCrystal(surface_energies=self.surface_energies)
        self.assertIsInstance(particle, SingleCrystal)
        self.assertIsInstance(particle, BaseParticle)
        self.assertEqual(len(particle.forms), 2)

    def test_volume(self):
        """Tests the volume property"""
        target_volume = self.prim.get_volume() * self.natoms / len(self.prim)
        self.assertAlmostEqual(self.particle.volume, target_volume)

    def test_facet_fractions(self):
        """Tests facet fractions properties"""
        fractions = self.particle.facet_fractions
        self.assertAlmostEqual(fractions[(1, 1, 1)], 0.77599076)
        self.assertAlmostEqual(fractions[(1, 0, 0)], 0.22400924)

    def test_average_surface_energy(self):
        """Tests average surface energy property"""
        target = 0.77599076 * 1.0 + 0.22400924 * 2 / np.sqrt(3)
        self.assertAlmostEqual(self.particle.average_surface_energy, target)

    def test_number_of_corners(self):
        """Tests number of corners property"""
        self.assertEqual(self.particle.number_of_corners, 24)

    def test_atoms(self):
        """Tests atoms property"""
        atoms = self.particle.atoms
        self.assertEqual(atoms.get_chemical_formula(), '{}201'.format(self.chemical_symbol))

    def test_get_continuous_color_scheme(self):
        """Tests that retrieval of a continuous color scheme works."""
        # Test default colors
        surface_energies = {(1, 1, 1): 1.0,
                            (1, 0, 0): 1.1,
                            (2, 1, 0): 1.05}
        particle = SingleCrystal(surface_energies=surface_energies)
        colors = particle.get_continuous_color_scheme()
        adapted_ret_val = {key: to_hex(val) for key, val in colors.items()}
        target_val = {(1, 1, 1): '#2980b9',
                      (1, 0, 0): '#ffe82c',
                      (2, 1, 0): '#ffa76d'}
        self.assertDictEqual(adapted_ret_val, target_val)

        # Test with normalize
        colors = particle.get_continuous_color_scheme(normalize=True)
        adapted_ret_val = {key: to_hex(val) for key, val in colors.items()}
        target_val = {(1, 0, 0): '#bbaa20',
                      (1, 1, 1): '#2e8fce',
                      (2, 1, 0): '#dc6c47'}
        self.assertDictEqual(adapted_ret_val, target_val)

        # Test with non-default colors
        base_colors = {(1, 1, 1): 'r'}
        colors = particle.get_continuous_color_scheme(base_colors=base_colors)
        adapted_ret_val = {key: to_hex(val) for key, val in colors.items()}
        target_val = {(1, 0, 0): '#ffe82c',
                      (1, 1, 1): '#ff0000',
                      (2, 1, 0): '#ffa76d'}
        self.assertDictEqual(adapted_ret_val, target_val)
