#!/usr/bin/env python

import unittest

import numpy as np
from ase.build import bulk
from ase import Atoms
from wulffpack.core import (Nanoparticle,
                            Form,
                            Facet)
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

class TestNanoparticle(unittest.TestCase):
    """Test of base class Nanoparticle"""

    def __init__(self, *args, **kwargs):
        super(TestNanoparticle, self).__init__(*args, **kwargs)
        self.prim = bulk('Au', crystalstructure='fcc', a=4.0, cubic=True)
        self.natoms = 300
        self.ngrains = 2

        # Will form a cube
        self.reciprocal_cell = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        self.symmetries = [np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
                      np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]]),
                      np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1]]),
                      np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]),
                      np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]]),
                      np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])]

    def shortDescription(self):
        """Silences unittest from printing the docstrings in test cases."""
        return None

    def setUp(self):
        """Setup before each test."""
        forms = [Form((1, 0, 0), 1.1, self.reciprocal_cell, self.symmetries, (1, 0, 0))]
        self.particle = Nanoparticle(forms, self.prim, self.natoms,
                                     self.ngrains)

    def test_init(self):
        """Tests that initialization of tested class works."""
        forms = [Form((1, 0, 0), 1.1, self.reciprocal_cell, self.symmetries, (1, 0, 0))]
        particle = Nanoparticle(forms, self.prim, self.natoms,
                                self.ngrains)
        self.assertIsInstance(particle, Nanoparticle)
        self.assertEqual(particle.natoms, self.natoms)
        self.assertEqual(particle._ngrains, self.ngrains)

        target_volume = self.prim.get_volume() / len(self.prim) * self.natoms
        self.assertAlmostEqual(particle.volume, target_volume)

        self.assertIsInstance(particle.primitive_structure, Atoms)

        self.assertEqual(len(particle.forms), 1)
        self.assertIsInstance(particle.forms[0], Form)

        # It should be a cube, simple to check areas
        for facet in particle.forms[0].facets:
            self.assertEqual(len(facet.vertices), 4)
            self.assertAlmostEqual(facet.area, (target_volume / self.ngrains) ** (2/3.))


    def test_twin_form(self):
        """Tests twin form property"""
        self.assertEqual(self.particle._twin_form, None)
        self.particle.forms[0].parent_miller_indices = 'twin'
        self.assertIsInstance(self.particle._twin_form, Form)

    def test_make_plot(self):
        """Tests that the make_plot functionality does not break"""
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        self.particle.make_plot(ax)
        self.assertIsInstance(ax, Axes3D)

        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        self.particle.make_plot(ax, colors={(1, 0, 0): (0, 1, 0)})
        self.assertIsInstance(ax, Axes3D)

        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        self.particle.forms[0].parent_miller_indices = 'twin'
        self.particle.make_plot(ax, colors={(1, 0, 0): (0, 1, 0)})
        self.assertIsInstance(ax, Axes3D)

    def test_yield_facets(self):
        """Tests yield facets functionality"""
        count = 0
        for facet in self.particle._yield_facets():
            count += 1
            self.assertIsInstance(facet, Facet)
        self.assertEqual(count, 6)
