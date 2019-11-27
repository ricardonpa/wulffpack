from wulffpack import (SingleCrystal,
                       Decahedron,
                       Icosahedron)
from ase.build import bulk

# Specify parameters
lattice_parameter = 4.0
chemical_symbol = 'Au'
natoms = 1000
prim = bulk(chemical_symbol,
            crystalstructure='fcc',
            a=lattice_parameter)
surface_energies = {(1, 0, 0): 1.1,
                    (1, 1, 1): 1.}
twin_energy = 0.03

# Create one particle per type
oh = SingleCrystal(surface_energies,
                   primitive_structure=prim,
                   natoms=natoms)
dh = Decahedron(surface_energies,
                twin_energy=twin_energy,
                natoms=natoms,
                lattice_parameter=lattice_parameter,
                chemical_symbol=chemical_symbol)
ih = Icosahedron(surface_energies,
                 twin_energy=twin_energy,
                 natoms=natoms,
                 lattice_parameter=lattice_parameter,
                 chemical_symbol=chemical_symbol)

# Compare volumes
print('Volume (sanity check):')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    volume = particle.volume
    print('{}: {:.2f}'.format(name, volume))
print()

# Compare areas
print('Total surface area (excluding twin boundaries):')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    area = particle.area
    print('{}: {:.2f}'.format(name, area))
print()

# Compare fractions of {100} facets
print('Fraction of {100} facets:')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    fraction = particle.facet_fractions.get((1, 0, 0), 0.)
    print('{}: {:.4f}'.format(name, fraction))
print()

# Compare total surface energies
print('Total surface energy (including twin energy):')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    energy = particle.surface_energy
    print('{}: {:.2f}'.format(name, energy))
print()

# Compare average surface energies
print('Average surface energy (excluding twin energy):')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    energy = particle.average_surface_energy
    print('{}: {:.4f}'.format(name, energy))
print()

# Compare edge length and number of corners
print('Number of corners and total edge length:')
for name, particle in zip(['Oh', 'Dh', 'Ih'], [oh, dh, ih]):
    ncorners = particle.number_of_corners
    edge_length = particle.edge_length
    print('{}: {} corners, edge length: {:.2f}'.format(name,
                                                       ncorners,
                                                       edge_length))
