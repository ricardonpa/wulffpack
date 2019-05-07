from wulffpack import (SingleCrystal,
                       Decahedron)
from ase.build import bulk
from ase.io import write

# Show a regular Wulff construction, cubic crystal
prim = bulk('Au', crystalstructure='fcc', a=4.0)
surface_energies = {(1, 0, 0): 1.1,
                    (1, 1, 1): 1.,
                    (1, 1, 0): 1.15,
                    (2, 1, 1): 1.14}
particle = SingleCrystal(surface_energies,
                         primitive_structure=prim)
particle.show()

# Wulff construction for hcp crystal
prim = bulk('Co', crystalstructure='hcp')
surface_energies = {(1, 0, 0): 1.1,
                    (0, 0, 1): 1.0,
                    (1, 1, 0): 1.0}
particle = SingleCrystal(surface_energies,
                         primitive_structure=prim)
particle.show()

# Wulff construction for decahedron
surface_energies = {(1, 0, 0): 1.1,
                    (1, 1, 1): 1.,
                    (1, 1, 0): 1.15}
particle = Decahedron(surface_energies,
                      twin_energy=0.04,
                      lattice_parameter=3.9,
                      chemical_symbol='Pd')
write('decahedron.xyz', particle.atoms)
