#!/usr/bin/env python

import unittest

import numpy as np
from ase.build import bulk
from ase import Atoms
from wulffpack.core import (Nanoparticle,
                            Form,
                            Facet)
from wulffpack.core.geometry import (get_primitive_with_symmetries,
                                     is_array_in_arrays,
                                     where_is_array_in_arrays)
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


class TestGeometry(unittest.TestCase):
    """Test of geometry module"""

    def shortDescription(self):
        """Silences unittest from printing the docstrings in test cases."""
        return None


    def test_get_primitive_with_symmetries(self):
        """Tests get primitive with symmetries function"""
        # FCC, cubic cell
        prim = bulk('Ni', a=3.9, crystalstructure='fcc', cubic=True)
        prim, symmetries = get_primitive_with_symmetries(prim)
        self.assertIsInstance(prim, Atoms)
        self.assertIsInstance(symmetries, list)
        self.assertEqual(len(prim), 4)
        self.assertEqual(len(symmetries), 48)
        self.assertIsInstance(symmetries[0], np.ndarray)

        # FCC, primitive cell
        prim = bulk('Ag', a=4.2, crystalstructure='fcc')
        prim, symmetries = get_primitive_with_symmetries(prim)
        self.assertIsInstance(prim, Atoms)
        self.assertIsInstance(symmetries, list)
        self.assertEqual(len(prim), 4)
        self.assertEqual(len(symmetries), 48)
        self.assertIsInstance(symmetries[0], np.ndarray)

        # BCC
        prim = bulk('Au', a=3.0, crystalstructure='bcc')
        prim, symmetries = get_primitive_with_symmetries(prim)
        self.assertIsInstance(prim, Atoms)
        self.assertIsInstance(symmetries, list)
        self.assertEqual(len(prim), 2)
        self.assertEqual(len(symmetries), 48)
        self.assertIsInstance(symmetries[0], np.ndarray)

        # SC
        prim = bulk('Au', a=3.0, crystalstructure='sc')
        prim, symmetries = get_primitive_with_symmetries(prim)
        self.assertIsInstance(prim, Atoms)
        self.assertIsInstance(symmetries, list)
        self.assertEqual(len(prim), 1)
        self.assertEqual(len(symmetries), 48)
        self.assertIsInstance(symmetries[0], np.ndarray)

        # Something else
        prim = bulk('Au', a=4.0, crystalstructure='sc')
        prim.set_cell(np.array([[1.2, 0.1, 0.], [0., 1., 0.], [0., 0., 1.]]))
        prim, symmetries = get_primitive_with_symmetries(prim)
        self.assertIsInstance(prim, Atoms)
        self.assertIsInstance(symmetries, list)
        self.assertEqual(len(prim), 1)
        self.assertEqual(len(symmetries), 4)
        self.assertIsInstance(symmetries[0], np.ndarray)

    def test_is_array_in_arrays(self):
        """Tests check whether array is in list of arrays"""
        arrays = [np.array([0.0, 1.2, 1.3]),
                  np.array([0.1, 1.1, 1.5])]
        self.assertTrue(is_array_in_arrays(arrays[0], arrays))
        self.assertFalse(is_array_in_arrays(np.array([0.0, 0.1, 0.1]), arrays))

    def test_where_is_array_in_array(self):
        """Tests search for array in list of arrays"""
        arrays = [np.array([0.2, 0.1, 0.2]),
                  np.array([0.3, 0.0, -1.0]),
                  np.array([0.0, 0.1, 0.2])]
        self.assertEqual(where_is_array_in_arrays(np.array([0.3, 0.0, -1.0]), arrays), 1)
        self.assertEqual(where_is_array_in_arrays(np.array([0.5, 0.5, -0.5]), arrays), -1)