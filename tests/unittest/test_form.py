#!/usr/bin/env python

import unittest

from ase.build import bulk
from wulffpack.core import Form

class TestForm(unittest.TestCase):
    """Test of class Form"""

    def __init__(self, *args, **kwargs):
        super(TestForm, self).__init__(*args, **kwargs)
        self.natoms = 300