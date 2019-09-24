.. raw:: html

  <p>
  <a href="https://gitlab.com/materials-modeling/wulffpack/commits/master"><img alt="pipeline status" src="https://gitlab.com/materials-modeling/wulffpack/badges/master/pipeline.svg" /></a>
  <a href="https://materials-modeling.gitlab.io/wulffpack/coverage"><img alt="coverage report" src="https://gitlab.com/materials-modeling/wulffpack/badges/master/coverage.svg" /></a>
  </p>

WulffPack – a package for Wulff constructions
=============================================

WulffPack is a Python package for making Wulff constructions, typically for
finding equilibrium shapes of nanoparticles. WulffPack constructs both
continuum models and atomistic structures for further modeling with, e.g.,
molecular dynamics or electronic structure methods.

.. code-block:: python
   
    surface_energies = {(1, 1, 1): 1.0, (1, 0, 0): 1.2}
    particle = SingleCrystal(surface_energies)
    particle.view()
    write('atoms.xyz', particle)

WulffPack constructs the regular, single crystalline Wulff shape as well as
decahedra, icosahedra, and particles in contact with a flat interface
(Winterbottom construction). Any crystal symmetry can be handled.
Resulting shapes are conveniently visualized with
`matplotlib <https://matplotlib.org/>`_.

.. figure:: _static/particles.png
   :alt: Three particles

   Three equilibrium shapes created by WulffPack: truncated octahedron (left),
   truncated decahedron (middle), and truncated icosahedron (right). The
   figure was created with the code in :ref:`this example <subplots>`.

Wulff constructions in a web application
----------------------------------------

**WulffPack** provides the backbone of 
`a web application in the Virtual Materials Lab
<https://vml.materialsmodeling.org/wulff_construction>`_,
in which Wulff constructions for cubic crystals can be created very easily.


.. toctree::
   :maxdepth: 2
   :caption: Contents:

   installation
   background
   examples/index
   moduleref/index
   bibliography

Indices and tables
------------------

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`

.. figure:: _static/winterbottom_blender.jpg
    :alt: Winterbottom construction visualized with Blender
    
    A :class:`Winterbottom construction <wulffpack.Winterbottom>` visualized
    with `Blender <https://docs.blender.org>`__.