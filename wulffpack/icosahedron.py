from typing import Dict
import numpy as np
from ase import Atoms
from ase.build import bulk
from .core.nanoparticle import (Nanoparticle,
                                _setup_forms,
                                _get_primitive_with_symmetries)
from .core.geometry import (get_angle,
                            get_rotation_matrix,
                            break_symmetry)


class Icosahedron(Nanoparticle):
    """
    An `Icosahedron` object is a generalized Wulff construction
    of a icosahedral particle.

    Parameters
    ----------
    surface_energies
        A dictionary with surface energies, where keys are
        Miller indices and values surface energies (per area)
        in a unit of choice, such as J/m^2.
    twin_energy
        Energy per area for twin boundaries.
    natoms
        Together with `primitive_structure`, this parameter
        defines the volume of the particle. If an atomic structure
        is requested, the number of atoms will as closely as possible
        match this value.
    lattice_paramter
        Lattice parameter (side length of the conventional cubic FCC cell).
    chemical_symbol
        The chemical symbol to be used if atomic structure is returned.
    complete
        If False, create only one of the twenty tetrahedra.

    Example
    -------
    The following example illustrates some possible uses of an
    `Icosahedron` object::

        from wulffpack import Icosahedron
        from ase.io import write

        surface_energies = {(1, 1, 1): 1.0, (1, 1, 0): 1.14}
        particle = Icosahedron(surface_energies, twin_energy=0.05)
        particle.show()
        write('icosahedron.xyz', particle.atoms) # Writes atomic structure

    """

    def __init__(self,
                 surface_energies: Dict[tuple, float],
                 twin_energy: float,
                 natoms: int = 1000,
                 lattice_parameter: float = 4.0,
                 chemical_symbol: str = 'Au',
                 complete: bool = True):

        prim = bulk(chemical_symbol, crystalstructure='fcc', a=lattice_parameter)
        prim, cubic_symmetries = _get_primitive_with_symmetries(prim)

        symmetries = break_symmetry(cubic_symmetries, [(1, 1, 1)])
        surface_energies['twin'] = twin_energy

        forms = _setup_forms(surface_energies,
                             prim.cell,
                             symmetries,
                             cubic_symmetries,
                             twin_boundary=(-1, -1, 1))

        super().__init__(forms=forms,
                         primitive_structure=prim,
                         natoms=natoms,
                         ngrains=20,
                         volume_scale=get_icosahedral_scale_factor()**2)

        if complete:
            self._complete_icosahedron()

    def _complete_icosahedron(self):
        """
        Duplicate a single tetrahedron to form a complete icosahedron.
        """
        if self._ngrains != 20:
            return None

        # Translate such that tip of the tetrahedron is in the origin
        min_proj = 1e12
        for vertex in self._twin_form.facets[0].vertices:
            proj = np.dot(vertex, (1, 1, 1))
            if proj < min_proj:
                min_proj = proj
                translation = vertex
        self.translate_particle(translation)

        # Back up the vertices in a separate list
        # (that list is useful if creating an Atoms object)
        for facet in self._yield_facets():
            facet.single_grain_vertices = facet.vertices.copy()

        # Increase the distance from 111 to fill space
        middle = np.array([1., 1., 1.])
        middle /= np.linalg.norm(middle)
        for facet in self._yield_facets():
            for i, vertex in enumerate(facet.vertices):
                if np.allclose(vertex, [0, 0, 0]):
                    continue
                dist = vertex - np.dot(vertex, middle) * middle
                facet.vertices[i] = vertex + (get_icosahedral_scale_factor() - 1) * dist
            # Tilt the normal
            previous_normal = facet.normal
            facet.normal = np.cross(facet.vertices[1] - facet.vertices[0],
                                    facet.vertices[2] - facet.vertices[0])
            if get_angle(facet.normal, previous_normal) > np.pi / 2:
                facet.normal *= -1
            facet.normal /= np.linalg.norm(facet.normal)

        # Make 20 grains
        fivefold_1, fivefold_2 = self.get_two_fivefold_axes()
        symmetries = get_symmetry_operations(fivefold_1, fivefold_2)
        self._duplicate_particle(symmetries)
        self._ngrains = 1

    @property
    def atoms(self):
        """
        Returns an ASE Atoms object
        """
        atoms = self._get_atoms()

        # Handle fivefold axes and twin faces separately
        # (they will be duplicated otherwise)
        max_projections_twin = [-1e9, -1e9, -1e9]
        twin_normals = [self._twin_form.facets[i].normal for i in range(3)]

        # Find max projections onto twin directions
        for atom in atoms:
            for i, normal in enumerate(twin_normals):
                projection = np.dot(normal, atom.position)
                if projection > max_projections_twin[i]:
                    max_projections_twin[i] = projection

        # Now identify all atoms that are
        # close to the maximum projection
        fivefold_atoms = Atoms()
        twin_indices = [set(), set(), set()]
        for atom in atoms:
            for i, normal in enumerate(twin_normals):
                projection = np.dot(normal, atom.position)
                if abs(projection - max_projections_twin[i]) < 1e-5:
                    twin_indices[i].add(atom.index)

        # Since they should not be duplicated we will remove them from
        # the atoms object eventually
        to_remove = list(twin_indices[0].union(*twin_indices[1:]))

        # Identify the central atom
        central_atom = list(twin_indices[0].intersection(*twin_indices[1:]))
        if central_atom:
            assert len(central_atom) == 1
            for twin in twin_indices:
                twin.remove(central_atom[0])
            central_atom = atoms[central_atom[0]]

        # Identify the fivefold axes
        fivefold_axes = []
        fivefold_atoms = []
        for i in range(3):
            fivefold_axes.append(twin_indices[i].intersection(twin_indices[(i + 1) % 3]))
        for fivefold_axis in fivefold_axes:
            fivefold_atoms.append(atoms[list(fivefold_axis)])
            for ind in fivefold_axis:
                for i in range(3):
                    twin_indices[i].discard(ind)
        twin_atoms = []
        for twin in twin_indices:
            twin_atoms.append(atoms[list(twin)])
        del atoms[to_remove]
        tetrahedron_atoms = atoms.copy()

        # Increase the distance from 111 for each vertex to fill space
        middle = np.array([1., 1., 1.])
        middle /= np.linalg.norm(middle)
        for atoms in [tetrahedron_atoms, *twin_atoms, *fivefold_atoms]:
            for atom in atoms:
                if np.allclose(atom.position, [0, 0, 0]):
                    continue
                dist = atom.position - np.dot(atom.position, middle) * middle
                atom.position = atom.position + (get_icosahedral_scale_factor() - 1) * dist

        # Make 20 grains
        fivefold_1, fivefold_2 = self.get_two_fivefold_axes()
        symmetries = self.get_all_symmetry_operations(fivefold_1, fivefold_2)
        new_positions = []

        # Add the "bulk" of each tetrahedron
        tetrahedra = [np.array([1., 1., 1])]
        new_positions += _get_unique_coordinates(symmetries, tetrahedra, tetrahedron_atoms)

        # Add the atoms on the 30 twin boundaries
        # TODO: First element of twin_atoms seems to
        # always work but this should be checked.
        twins = [(fivefold_1 + fivefold_2) / 2]
        new_positions += _get_unique_coordinates(symmetries, twins, twin_atoms[0])

        # Add the atoms along the fivefold axes
        # TODO: Last element of fivefold_atoms seems to
        # always work but this should be checked.
        fivefolds = [np.array(fivefold_1)]
        new_positions += _get_unique_coordinates(symmetries, fivefolds, fivefold_atoms[2])

        atoms = Atoms('{}{}'.format(self.primitive_structure[0].symbol,
                                    len(new_positions)),
                      positions=new_positions)
        atoms.append(central_atom)
        return atoms

    def get_two_fivefold_axes(self):
        # Identify two fivefold axes as the two vertices which
        # are the furthest away from (1, 1, 1) (which is
        # in the middle of the face)
        vertices = np.array(self._twin_form.facets[0].vertices)
        for i, vertex in enumerate(vertices):
            if np.allclose(vertex, [0, 0, 0]):
                vertices = np.delete(vertices, i, 0)
                break
        direction = np.array([1, 1, 1])
        angles = [get_angle(v, direction) for v in vertices]
        angles, ids = zip(*sorted(zip(angles, list(range(len(angles))))))
        return vertices[ids[-1]], vertices[ids[-2]]

    def get_all_symmetry_operations(self, fivefold_1, fivefold_2):
        # Identify two fivefold axes as the two vertices which
        # are the furthest away from (1, 1, 1) (which is
        # in the middle of the face)
        vertices = np.array(self._twin_form.facets[0].vertices)
        for i, vertex in enumerate(vertices):
            if np.allclose(vertex, [0, 0, 0]):
                vertices = np.delete(vertices, i, 0)
                break
        direction = np.array([1, 1, 1])
        angles = [get_angle(v, direction) for v in vertices]
        angles, ids = zip(*sorted(zip(angles, list(range(len(angles))))))
        fivefold_1 = vertices[ids[-1]]
        fivefold_2 = vertices[ids[-2]]

        # Construct symmetry operations to complete the particle
        R1 = get_rotation_matrix(1 * 2 * np.pi / 5, fivefold_1)
        R2 = get_rotation_matrix(3 * 2 * np.pi / 5, fivefold_2)
        symmetries = [np.eye(3)]

        while len(symmetries) < 60:
            for S in symmetries:
                for R in [R1, R2]:
                    S_new = np.dot(R, S)
                    for S in symmetries:
                        if np.allclose(S_new, S):
                            break
                    else:
                        symmetries.append(S_new)
                        if len(symmetries) == 60:
                            break
        assert len(symmetries) == 60

        return symmetries


def get_symmetry_operations(fivefold_1, fivefold_2):
    # Construct symmetry operations to complete the particle
    symmetries = []
    inversion = - np.eye(3)
    symmetries.append(inversion)
    down = get_rotation_matrix(2 * 2 * np.pi / 5, fivefold_1)
    symmetries.append(down)
    symmetries.append(np.dot(inversion, down))
    for i in range(1, 5):
        R = get_rotation_matrix(i * 2 * np.pi / 5, fivefold_2)
        symmetries.append(R)
        symmetries.append(np.dot(inversion, R))
        symmetries.append(np.dot(R, down))
        symmetries.append(np.dot(inversion, np.dot(R, down)))
    assert len(symmetries) == 19
    return symmetries


def _get_unique_coordinates(symmetries, symmetrical_elements, atoms):
    unique_coordinates = [atom.position for atom in atoms]
    for R in symmetries:
        element = np.dot(R, symmetrical_elements[0])
        if is_axis_in_axes(element, symmetrical_elements):
            continue
        else:
            symmetrical_elements.append(element)
        for atom in atoms:
            unique_coordinates.append(np.dot(R, atom.position))
    return unique_coordinates


def get_icosahedral_scale_factor():
    k = (5 + np.sqrt(5)) / 8
    return np.sqrt(2 / (3 * k - 1))


def is_axis_in_axes(axis, axes):
    for axis_comp in axes:
        if np.allclose(axis, axis_comp):
            return True
    return False
