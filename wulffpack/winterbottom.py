import numpy as np
from .core.nanoparticle import (Nanoparticle,
                                _setup_forms,
                                _get_primitive_with_symmetries)
from .core.geometry import (break_symmetry,
                            get_angle,
                            get_rotation_matrix)


class Winterbottom(Nanoparticle):

    def __init__(self, surface_energies,
                 interface_direction,
                 interface_energy,
                 primitive_structure,
                 natoms=1000):

        prim, cubic_symmetries = _get_primitive_with_symmetries(primitive_structure)

        symmetries = break_symmetry(cubic_symmetries,
                                    [interface_direction])

        surface_energies = surface_energies.copy()
        surface_energies['interface'] = interface_energy
        forms = _setup_forms(surface_energies,
                             prim.cell,
                             symmetries,
                             cubic_symmetries,
                             interface=interface_direction)

        super().__init__(forms=forms,
                         primitive_structure=prim,
                         natoms=natoms)

        # Rotate particle such that the interface aligns with the plane z=0
        target = (0, 0, -1)
        rotation_axis = np.cross(interface_direction, target)
        angle = get_angle(interface_direction, target)
        R = get_rotation_matrix(angle, rotation_axis.astype(float))
        self.rotate_particle(R)

    @property
    def atoms(self):
        """
        Returns an ASE Atoms object
        """
        return self._get_atoms()
