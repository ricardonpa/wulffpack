import numpy as np
from .facet import Facet
from typing import List


class Form():
    """
    A `Form` object contains all facets that are equivalent by the
    symmetry of the system under consideration. For a cubic system,
    this means that the form with Miller indices {100} with contain
    the facets with normals [100], [-100], [010] etc.

    Parameters
    ----------
    miller_indices
        Miller indices for a representative member of the form.
    energy
        The surface energy per area for a facet in this form.
    reciprocal_cell
        The reciprocal cell, with the basis vectors as rows.
    symmetries
        Symmetry elements of the system. If symmetry is broken
        by, e.g., the presence of an interface, this list
        should only contain the symmetries surviving.
    parent_miller_indices
        If symmetry is broken, it may still be of interest to
        know what its form would be had not the symmetry been
        broken. This attribute contains the Miller indices for
        a representative of such a form.
    tag
        Can be used to mark a form as, e.g., a twin form
    """

    def __init__(self, miller_indices: tuple,
                 energy: float,
                 reciprocal_cell: np.ndarray,
                 symmetries: List[np.ndarray],
                 parent_miller_indices: tuple,
                 tag: str = None):
        self.miller_indices = miller_indices
        self.energy = energy
        self.parent_miller_indices = parent_miller_indices
        self.tag = tag

        # Create all facets belonging to this form
        self.facets = []
        used_normals = []
        normal = np.dot(reciprocal_cell.T, self.miller_indices)
        for R in symmetries:
            new_normal = tuple(np.dot(R, normal))
            array_index = _where_is_array_in_arrays(new_normal, used_normals)
            if array_index == -1:
                # Then we found a new facet
                self.facets.append(Facet(normal=new_normal,
                                         energy=energy,
                                         symmetry=R))
                used_normals.append(new_normal)
            else:
                # If the facet was already there, save instead the
                # symmetry operation that took us there
                facet = self.facets[array_index]
                assert np.allclose(facet.normal, new_normal / np.linalg.norm(new_normal))
                facet.symmetries.append(R)

    @property
    def area(self) -> float:
        """Return the total area of the facets in this form."""
        return len(self.facets) * self.facets[0].area

    @property
    def surface_energy(self) -> float:
        """Return the total surface energy of the facets in this form."""
        return len(self.facets) * self.facets[0].surface_energy

    @property
    def volume(self) -> float:
        """
        Return the total volume formed by pyramids formed by each
        facet and the origin."""
        return len(self.facets) * self.facets[0].get_volume()


def _where_is_array_in_arrays(array: np.ndarray, arrays: List[np.ndarray]) -> int:
    """
    Returns the index of an array in a list of arrays.

    array
        Array to search for
    arrays
        List of arrays to search within
    """
    for i, array_comp in enumerate(arrays):
        if np.allclose(array, array_comp):
            return i
    return -1
