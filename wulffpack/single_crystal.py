from .core import BaseParticle
from .core.geometry import get_symmetries
from .core.form import setup_forms
from ase import Atoms
from ase.build import bulk
from spglib import standardize_cell


class SingleCrystal(BaseParticle):
    """
    A `SingleCrystal` object is a Wulff construction of a single
    crystalline particle, i.e., a standard Wulff construction.

    Parameters
    ----------
    surface_energies
        A dictionary with surface energies, where keys are
        Miller indices and values surface energies (per area)
        in a unit of choice, such as J/m^2.
    primitive_structure
        Primitive cell to implicitly define the space group as
        well as the atomic structure used if an atomic structure
        is requested. By default, an Au FCC structure is used.
    natoms
        Together with `primitive_structure`, this parameter
        defines the volume of the particle. If an atomic structure
        is requested, the number of atoms will as closely as possible
        match this value.
    tol
        Numerical tolerance parameter.

    Example
    -------
    The following example illustrates some possible uses of a
    `SingleCrystal` object::

        from wulffpack import SingleCrystal
        from ase.build import bulk
        from ase.io import write

        surface_energies = {(1, 1, 0): 1.0, (1, 0, 0): 1.08}
        prim = bulk('W', a=3.16, crystalstructure='bcc')
        particle = SingleCrystal(surface_energies, prim)
        particle.view()
        write('single_crystal.xyz', particle.atoms) # Writes atomic structure to file

    """

    def __init__(self, surface_energies: dict,
                 primitive_structure: Atoms = None,
                 natoms: int = 1000,
                 tol: float = 1e-5):
        if primitive_structure is None:
            primitive_structure = bulk('Au', crystalstructure='fcc', a=4.0)

        cell, scaled_positions, atomic_numbers = standardize_cell(primitive_structure)
        primitive_structure = Atoms(atomic_numbers,
                                    scaled_positions=scaled_positions,
                                    cell=cell,
                                    pbc=True)

        symmetries = get_symmetries(primitive_structure)
        forms = setup_forms(surface_energies,
                            primitive_structure.cell.T,
                            symmetries,
                            symmetries)
        super().__init__(forms=forms,
                         primitive_structure=primitive_structure,
                         natoms=natoms,
                         tol=tol)

    @property
    def atoms(self):
        """
        Returns an ASE Atoms object
        """
        return self._get_atoms()
