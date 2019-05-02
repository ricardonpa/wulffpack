import itertools
from typing import Union, Dict, List
import numpy as np
from ase import Atoms
from ase.build import bulk
from spglib import get_symmetry_dataset
from .geometry import get_vertex
from .facet import Facet
from .form import Form


class Nanoparticle():
    """
    Base class for Wulff constructions, useful for systems of
    (almost) any symmetry.

    The Wulff construction proceeds in 5 steps:

    1. The intersections between all inequivalent sets of three
       facets are then identified. Intersections whose projections
       on any facet is larger than the surface energy of that facet
       are discarded. All other intersections are saved in a list
       in the corresponding `Facet` object. For efficiency, not
       all triplets of three planes are checked, but symmetry is
       exploited as to reduce the number of intersections that
       are checked.
    2. Facets without intersections are discarded.
    3. Intersections that are exactly midway between to other
       intersections are removed (that may for example occur
       in the Winterbottom constrution).
    4. Coordinates are scaled such that the volume of the particle
       is correct.

    Parameters
    ----------
    forms
        List of forms belonging to the system at hand
    primitive_structure
        The structural unit implicitly carrying information about
        basis vectors etc. For cubic material, the conventional
        unit cell is preferred over the primitive one.
    natoms
        Used as a target number of atoms if an atomistic structure
        is requested. Together with `primitive_structure`, `natoms`
        also defines the volume of the particle.
    ngrains
        If only a part of a complete particle is to be constructed,
        for example a fifth of a decahedron, this should be reflected
        by this parameter.
    volume_scale
        Decahedral and icosahedral particle need to be strained to
        fill space. With this parameter, the volume is scaled such
        that the volume of the particle is correct *after* this
        straining.
    """
    def __init__(self, forms: List[Form],
                 primitive_structure: Atoms,
                 natoms: int,
                 ngrains: int = 1,
                 volume_scale: int = 1.0):
        self.natoms = natoms
        self._ngrains = ngrains
        self.volume = self.natoms * primitive_structure.get_volume() / len(primitive_structure)
        self.primitive_structure = primitive_structure
        self.forms = forms

        # Find all intersections between three planes
        for form_group in itertools.combinations_with_replacement(forms, r=3):
            form_i, form_j, form_k = form_group
            facet_i = form_i.facets[0]
            for facet_j, facet_k in itertools.product(form_j.facets, form_k.facets):
                try:
                    vertex = get_vertex(facet_i.normal,
                                        facet_j.normal,
                                        facet_k.normal,
                                        [facet_i.energy,
                                         facet_j.energy,
                                         facet_k.energy])
                except np.linalg.LinAlgError:
                    continue

                # Check if vertex is "outside" any plane
                for facet in self._yield_facets():
                    if np.dot(vertex, facet.normal) > facet.energy + 1e-5:
                        break
                else:
                    # Then we have found a vertex that should be saved
                    # Get vertex in scaled coordinates
                    scaled_vertex = np.linalg.solve(primitive_structure.cell.T, vertex)

                    handled_forms = []
                    for form, facet in zip(form_group, [facet_i, facet_j, facet_k]):
                        if form.miller_indices in handled_forms:
                            continue  # Only need each form once
                        scaled_vertex_representative = np.linalg.solve(
                            facet.symmetries[0], scaled_vertex)
                        for facet_sym in form.facets:
                            for R in facet_sym.symmetries:
                                new_scaled_vertex = np.dot(R, scaled_vertex_representative)
                                facet_sym.add_vertex(np.dot(primitive_structure.cell.T,
                                                            new_scaled_vertex))
                        handled_forms.append(form.miller_indices)

        # Delete facets without vertices
        to_pop = []
        for i, form in enumerate(self.forms):
            if not form.facets[0].vertices:
                to_pop.append(i)
        for i in reversed(to_pop):
            self.forms.pop(i)

        # Remove vertices that are on the line between two other vertices
        # (relevant in the Winterbottom case)
        for facet in self._yield_facets():
            facet.remove_redundant_vertices()

        # Scale everyting such that the volume matches the specified one
        current_volume = 0
        for form in self.forms:
            current_volume += form.volume
        current_volume *= self._ngrains
        scale = (self.volume / (current_volume * volume_scale)) ** (1 / 3)
        for facet in self._yield_facets():
            for i, vertex in enumerate(facet.vertices):
                facet.vertices[i] = scale * vertex

    @property
    def _twin_form(self) -> Form:
        """Returns the twin form if there is one, otherwise None."""
        for form in self.forms:
            if form.parent_miller_indices == 'twin':
                return form
        return None

    def make_plot(self, ax, alpha: float = 0.85, linewidth: float = 0.8, colors=None):
        """
        Plot a particle in an axis object. This function can be used to
        make customized plots of particles.

        Parameters
        ----------
        ax : matplotlib Axes3DSubplot
            An axis object with 3d projection
        alpha
            Opacity of the faces
        linewidth
            Thickness of lines between faces
        colors
            Allows custom colors for facets of all or a subset of forms,
            example `{(1, 1, 1): '#FF0000'}`

        Examples
        --------
        TODO: Import statements

        In the following example, three different particles will be
        plotted in the same figure::

            fig = plt.figure()

            ax = fig.add_subplot(131, projection='3d')
            particle = SingleCrystal(surface_energies)
            particle.make_plot(ax)

            ax = fig.add_subplot(132, projection='3d')
            particle = Decahedron(surface_energies)
            particle.make_plot(ax)

            ax = fig.add_subplot(133, projection='3d')
            particle = Icosahedron(surface_energies)
            particle.make_plot(ax)

            plt.subplots_adjust(top=1, bottom=0, left=0,
                                right=1, wspace=0, hspace=0)
            plt.show()

        """
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection

        # Standardize color dict
        if colors is None:
            colors = {}
        else:
            new_colors = {}
            for form, color in colors.items():
                if isinstance(form, tuple):
                    new_colors[tuple(sorted([abs(i) for i in form]))] = color
                else:
                    new_colors[form] = color
            colors = new_colors

        default_colors = ['#4f81f1',
                          '#f8c73b',
                          '#2CA02C',
                          '#D62728',
                          '#E377C2',
                          '#8C564B',
                          '#7F7F7F',
                          '#9467BD',
                          '#BCBD22',
                          '#17BECF',
                          '#AEC7E8',
                          '#FFBB78',
                          '#98DF8A',
                          '#FF9896',
                          '#C5B0D5',
                          '#C49C94',
                          '#F7B6D2',
                          '#C7C7C7',
                          '#DBDB8D',
                          '#9EDAE5']

        mins = [1e9, 1e9, 1e9]
        maxs = [-1e9, -1e9, -1e9]
        poly3d = []

        used_forms = []
        for form in self.forms:
            if form.parent_miller_indices == 'twin':
                continue

            # Determine color
            if form.parent_miller_indices in colors:
                color = colors[form.parent_miller_indices]
            else:
                color = default_colors[0]
                colors[form.parent_miller_indices] = color
                default_colors.pop(0)

            # Save the used forms to be able to make a legend
            # (the colors dict may contain forms that are not present
            # if it was supplied by the user)
            if form.parent_miller_indices not in used_forms:
                used_forms.append(form.parent_miller_indices)

            # Plot all facets in the form
            for facet in form.facets:
                poly3d = [facet.ordered_vertices]

                # Facets
                collection = Poly3DCollection(poly3d, alpha=alpha)
                collection.set_facecolor(color)
                ax.add_collection3d(collection)

                # Lines
                ax.add_collection3d(Line3DCollection(poly3d, colors='k', linewidths=linewidth))

                # Find proper ranges for the axes
                for vertex in facet.ordered_vertices:
                    for i, v in enumerate(vertex):
                        if v > maxs[i]:
                            maxs[i] = v
                        if v < mins[i]:
                            mins[i] = v

        # Plot fake lines to make a legend
        for form in used_forms:
            if isinstance(form, tuple):
                label = '{{{}{}{}}}'.format(*form)
            else:
                label = form
            ax.plot([0, 0], [0, 0], color=colors[form], linewidth=8.0, label=label)

        # Fiddle with the layout
        extent = max(maxs) - min(mins)
        bounds = [min(mins) + 0.15 * extent, max(maxs) - 0.15 * extent]
        ax.set_xlim(*bounds)
        ax.set_ylim(*bounds)
        ax.set_zlim(*bounds)
        ax.set_aspect(1.0)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_zticks([])
        ax.axis('off')

    def show(self, alpha: float = 0.85, linewidth: float = 0.8, colors: dict = None):
        """
        Use matplotlib to show a rendition of the particle.

        Parameters
        ----------
        alpha
            Opacity of the faces
        linewidth
            Thickness of lines between faces
        colors
            Allows custom colors for facets of all or a subset of forms,
            example `{(1, 1, 1): '#FF0000'}`
        """
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d import Axes3D
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        self.make_plot(ax, alpha=alpha, linewidth=linewidth, colors=colors)
        plt.subplots_adjust(left=0, bottom=0, right=1, top=1)
        fig.legend(frameon=False)
        plt.axis('off')
        plt.show()

    def _yield_facets(self, only_original_grains=False) -> Facet:
        """Generate all facets that are included in the facets dictionary."""
        for form in self.forms:
            for facet in form.facets:
                if only_original_grains and not facet.original_grain:
                    continue
                yield facet

    @property
    def surface_area(self) -> float:
        """
        Returns total surface area of the particle (not including
        twin boundaries).
        """
        area = 0
        for form in self.forms:
            if form.parent_miller_indices != 'twin':
                area += form.area
        return self._ngrains * area

    @property
    def surface_energy(self) -> float:
        """
        The total surface energy of the particle (including twin boundaries).
        """
        E = 0
        for form in self.forms:
            E += form.surface_energy
        return self._ngrains * E

    @property
    def facet_proportions(self) -> Dict[tuple, float]:
        """
        Returns a dict specifying fraction of each form
        (not including twin boundaries).
        """
        surface_fractions = {}
        total_area = 0
        for form in self.forms:
            if form.parent_miller_indices == 'twin':
                continue
            area = form.area
            total_area += area
            surface_fractions[form.parent_miller_indices] = \
                surface_fractions.get(form.parent_miller_indices, 0) + area
        for form in surface_fractions:
            surface_fractions[form] = surface_fractions[form] / total_area
        return surface_fractions

    def get_area_of_form(self, form: Union[tuple, str]) -> float:
        """
        Calculates the total area of a specified form.

        Parameters
        ----------
        form
            The form to check for (normally a tuple with Miller
            indices, but can also be `'twin'` or `'interface'`)
        """
        form_target = form
        for form in self.forms:
            if form.parent_miller_indices == form_target:
                return form.area

    def _duplicate_particle(self, symmetries):
        """
        Duplicate the particle by applying symmetry operations.

        Useful for making an icosahedron from a single tetrahedron for example.

        Parameters
        ----------
        symmetries : list of NumPy arrays
            Each array a symmetry operation (operating on Cartesian coordinates)
            that should create a duplicate.
        """
        for form in self.forms:
            new_facets = []
            for facet in form.facets:
                for R in symmetries:
                    new_facet = Facet(normal=np.dot(R, facet.normal),
                                      energy=facet.energy,
                                      symmetry=None,
                                      original_grain=False)
                    for vertex in facet.vertices:
                        new_facet.add_vertex(np.dot(R, vertex))

                    new_facets.append(new_facet)
            for facet in new_facets:
                form.facets.append(facet)

    def translate_particle(self, translation: np.ndarray):
        """
        Translate the particle.

        Parameters
        ----------
        translation : list of 3 floats
            Translation vector
        """
        for facet in self._yield_facets():
            for i, vertex in enumerate(facet.vertices):
                facet.vertices[i] = vertex - translation

    def rotate_particle(self, rotation: np.ndarray, tol: float = 1e-5):
        """
        Rotate the particle.

        Parameters
        ----------
        rotation
            Rotation matrix
        tol
            Numerical tolerance
        """
        if abs(np.linalg.det(rotation) - 1.0) > tol:
            raise ValueError('Provided matrix is not a rotation matrix '
                             '(its determinant does not equal 1).')
        for facet in self._yield_facets():
            for i, vertex in enumerate(facet.vertices):
                facet.vertices[i] = np.dot(rotation, vertex)
            facet.normal = np.dot(rotation, facet.normal)
        self.primitive_structure.cell = np.dot(rotation, self.primitive_structure.cell.T).T
        for atom in self.primitive_structure:
            atom.position = np.dot(rotation, atom.position)

    def _get_atoms(self) -> Atoms:
        """
        Returns an ASE Atoms object the atoms of which are all
        within the facets. In polycrystalline particles, only
        one grain will be returned.
        """
        # Find max and min in x, y and z to bound the volume
        # where there may be atoms
        # (using scaled coordinates relative to the origin)
        mins = [1e9, 1e9, 1e9]
        maxs = [-1e9, -1e9, -1e9]
        for facet in self._yield_facets(only_original_grains=True):
            if facet.original_vertices:
                vertices = facet.original_vertices
            else:
                vertices = facet.vertices
            for vertex in vertices:
                scaled_vertex = np.linalg.solve(self.primitive_structure.cell.T, vertex)
                for i, v in enumerate(scaled_vertex):
                    if v < mins[i]:
                        mins[i] = v
                    if v > maxs[i]:
                        maxs[i] = v

        # Prepare an unnecessarily large atoms object
        mins = [int(i) - 1 for i in mins]
        maxs = [int(np.ceil(i)) + 1 for i in maxs]
        repeat = [int(np.ceil(i)) - int(j) for i, j in zip(maxs, mins)]
        atoms = self.primitive_structure.repeat(repeat)
        atoms.translate(np.dot(self.primitive_structure.cell.T, mins))

        # Loop over all scaled coordinates and check whether
        # they are within all facets
        to_delete = []
        for atom in atoms:
            for facet in self._yield_facets(only_original_grains=True):
                if np.dot(atom.position, facet.normal) > facet.distance_from_origin + 1e-5:
                    to_delete.append(atom.index)
                    break
        del atoms[to_delete]
        atoms.set_pbc(False)
        atoms.set_cell([0., 0., 0.])
        return atoms


def _setup_forms(surface_energies: Dict,
                 cell: np.ndarray,
                 symmetries_restricted: List[np.ndarray],
                 symmetries_full: List[np.ndarray],
                 twin_boundary: Union[List, tuple]=None,
                 interface: Union[List, tuple]=None) -> Dict:
    """
    Create an adapted dictionary of surface energies based on
    the symmetries specified.

    This function is relevant for polycrystalline particles, the crystal
    structure of which possess higher symmetry than the grains they are made
    from. A decahedron, for example, is made of five FCC grains. FCC, being a
    cubic crystal lattice, has 48 symmetry elements, but the grain is one of
    five and has much fewer symmetry elements. This means that there are
    multiple facets that would belong to the {111} form had not the symmetry
    been broken. In the decahedral case, there are thus three inequivalent
    families of facets that in the cubic case would all have been equivalent
    facets belonging to the {111} form. These three families are, respectively,
    the twin facets, the usually large facets "on top and underneath" the
    particle as well as the re-entrance facets (the "notches"). All of these
    will get their own key in the dictionary, describing a representative
    member of the form.

    Parameters
    ----------
    surface_energies
        keys are either tuples with three integer (describing a form in the
        cubic case) or the string `'twin'`, values are corresponding surface
        energies
    cell
        the basis vectors as rows
    symmetries_restricted
        the matrices for the symmetry elements in the broken symmetry
    symmetry_full
        the matrices for the symmetry elements in the case of full symmetry
        (for example the 48 symmetry elements of the m-3m point group)
    twin_boundary : tuple
        Miller index for a twin boundary if there is one
    interface : tuple of three elements
        Miller index for an interface (to a substrate for example)

    Returns
    -------
    dictionary
        keys are tuples describing the form (for each inequivalent form in the
        broken symmetry case) with three integer, values are corresponding
        surface energies
    """
    reciprocal_cell = np.linalg.inv(cell)
    forms = []
    for form, energy in surface_energies.items():
        inequivalent_normals = []
        if form == 'twin':
            if twin_boundary:
                forms.append(Form(miller_indices=twin_boundary,
                                  energy=energy / 2,
                                  reciprocal_cell=reciprocal_cell,
                                  symmetries=symmetries_restricted,
                                  parent_miller_indices=form))
        elif form == 'interface':
            if interface:
                forms.append(Form(miller_indices=interface,
                                  energy=energy,
                                  reciprocal_cell=reciprocal_cell,
                                  symmetries=symmetries_restricted,
                                  parent_miller_indices=form))
        else:
            normal = np.dot(reciprocal_cell.T, form)
            for R_r in symmetries_full:
                transformed_normal = tuple(np.dot(R_r, normal))

                for R_f in symmetries_restricted:
                    if array_is_in_arrays(np.dot(R_f, transformed_normal),
                                          inequivalent_normals):
                        break
                else:
                    miller = np.linalg.solve(reciprocal_cell.T, transformed_normal)
                    rounded_miller = np.round(miller)
                    assert np.allclose(miller, rounded_miller)
                    rounded_miller = tuple(int(i) for i in rounded_miller)
                    forms.append(Form(miller_indices=rounded_miller,
                                      energy=energy,
                                      reciprocal_cell=reciprocal_cell,
                                      symmetries=symmetries_restricted,
                                      parent_miller_indices=form))
                    inequivalent_normals.append(transformed_normal)
    return forms


def _get_primitive_with_symmetries(primitive_structure: Atoms) -> (Atoms, List[np.ndarray]):
    """
    Get symmetry operations of the point group. For fcc and bcc,
    we make a cubic cell because everyone expects that Miller
    indices refer to the conventional cell.

    TODO: What about other cubic structures?

    Parameters
    ----------
    primitive_structure
        The primitive structure for which the symmetry operations
        is to be extracted

    Returns
    -------
    ASE Atoms
        If a primitive fcc or bcc cell was provided, the
        conventional cell is returned, otherwise the same
        primitive structure as was provided as argument is
        returned.
    symmmetries : list of NumPy arrays
        The symmetry operations of the point group in matrix format.
    """
    symmetry_data = get_symmetry_dataset(primitive_structure)
    if symmetry_data['pointgroup'] == 'm-3m' and len(primitive_structure) == 1:
        spacegroup = symmetry_data['number']
        if spacegroup == 225:  # fcc
            primitive_structure = bulk(
                primitive_structure[0].symbol,
                crystalstructure='fcc',
                a=(4 * primitive_structure.get_volume())**(1 / 3.),
                cubic=True)
            symmetry_data = get_symmetry_dataset(primitive_structure)
        elif spacegroup == 229:  # bcc
            primitive_structure = bulk(
                primitive_structure[0].symbol,
                crystalstructure='bcc',
                a=(2 * primitive_structure.get_volume())**(1 / 3.),
                cubic=True)
            symmetry_data = get_symmetry_dataset(primitive_structure)
    symmetries = []
    for R, T in zip(symmetry_data['rotations'], symmetry_data['translations']):
        if np.allclose(T, [0, 0, 0]):
            symmetries.append(R)
    return primitive_structure, symmetries


def array_is_in_arrays(array: np.ndarray, arrays: List[np.ndarray]) -> bool:
    """
    Checks whether an array exists (True) or not (False) in a list
    of arrays.

    Parameters
    ----------
    array
        Array to be searched for
    arrays
        List of arrays to search among
    """
    for array_comp in arrays:
        if np.allclose(array, array_comp):
            return True
    return False
