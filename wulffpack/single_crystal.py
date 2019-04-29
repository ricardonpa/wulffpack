from .core.nanoparticle import (Nanoparticle,
                               _get_primitive_with_symmetries,
                               _setup_forms)
from ase.build import bulk


class SingleCrystal(Nanoparticle):

    def __init__(self, surface_energies,
                 primitive_structure=None,
                 natoms=1000):
        if primitive_structure is None:
            primitive_structure = bulk('Au', crystalstructure='fcc', a=4.0)
        prim, symmetries = _get_primitive_with_symmetries(primitive_structure)
        forms = _setup_forms(surface_energies,
                             prim.cell,
                             symmetries,
                             symmetries)
        super().__init__(forms=forms,
                         primitive_structure=prim,
                         natoms=natoms)

    @property
    def atoms(self):
        """
        Returns an ASE Atoms object
        """
        return self._get_atoms()
