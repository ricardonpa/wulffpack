.. _examples_compare_shapes:
.. highlight:: python
.. index::
   single: Examples; Compare shapes

Compare shapes
==============

It is sometimes of interest to compare nanoparticles of different structural
motifs. This example illustrates how truncated octahedral, decahedral, and
icosahedral particles constructed based on the same surface energies can be
compared with :program:`WulffPack`.

Preparations
------------

Before creating the particles, some parameters should be chosen (the values
here are arbitrary). For simplicity, we will only consider {111} and {100}
facets, but :program:`WulffPack` can handle an arbitrary number of facets
(although the code may take a long time to run).

.. literalinclude:: ../../../examples/compare_shapes.py
   :end-before: # Create one particle per type

We then create three particles, one of every kind.

.. literalinclude:: ../../../examples/compare_shapes.py
   :start-after: # Create one particle per type
   :end-before: # Compare volumes

Volume
------

We may now compare the three particles. For peace of mind, we first check that
they have the same volume. In :program:`WulffPack`, the volume is determined
from the specified number of atoms and the primitive structure together. It
does not take into account that the specified number of atoms may be
inadequate to create the specified shape.

.. literalinclude:: ../../../examples/compare_shapes.py
   :start-after: # Compare volumes
   :end-before: # Compare areas

This snippet produces the following output:

::

  Volume (sanity check):
  Oh: 16000.00
  Dh: 16000.00
  Ih: 16000.00

Area
----

We may now turn to something more interesting: the surface area. The syntax is
the same as for the volume:

.. literalinclude:: ../../../examples/compare_shapes.py
   :start-after: # Compare areas
   :end-before: # Compare fractions

::

  Total surface area (excluding twin boundaries):
  Oh: 3352.57
  Dh: 3273.83
  Ih: 3268.94

As one might have expected, the surface area of the nearly spherical
icosahedron is the smallest.

Fraction of a specified facet
-----------------------------

It can also be of interest to compare how large fraction of the area that is,
say, {100}:

.. literalinclude:: ../../../examples/compare_shapes.py
   :start-after: # Compare fractions
   :end-before: # Compare total surface energies

::

  Fraction of {100} facets:
  Oh: 0.2775
  Dh: 0.2392
  Ih: 0.0000

The truncated octahedron has the largest fraction of {100} facets, which is
the primary reason decahedra and icosahedra are often energetically favorable
for small nanoparticles made of FCC metals, for which the {111} energy is
typically lower than {100}.

Surface energy
--------------

We may finally compare the total surface energy of the three particles, this
time including the energy of the twin boundaries in the decahedral and
icosahedral particles:

.. literalinclude:: ../../../examples/compare_shapes.py
   :start-after: # Compare total surface energies

::

  Total surface energy (including twin energy):
  Oh: 3445.60
  Dh: 3371.09
  Ih: 3314.74

The output indicates that the icosahedron is the most stable shape, followed
by the decahedron. Note, however, that this model only includes surface
energies (including twin boundary energies) and no contributions from, e.g.,
strain. Inclusion of strain energy will always make icosahedra and decahedra
unfavorable for large enough sizes.

Source code
-----------

.. container:: toggle

    .. container:: header

       The complete source code is available in
       ``examples/basic_usage.py``

    .. literalinclude:: ../../../examples/compare_shapes.py



