#!/usr/bin/env python

import unittest

from ase.build import bulk
from wulffpack.core import Nanoparticle
from wulffpack.core import Form

class TestNanoparticle(unittest.TestCase):
    """Test of base class Nanoparticle"""

    def __init__(self, *args, **kwargs):
        super(TestNanoparticle, self).__init__(*args, **kwargs)
        self.natoms = 300