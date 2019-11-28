---
title: 'WulffPack: A Python package for Wulff constructions'
tags:
  - Python
  - Wulff construction
  - nanoparticles
  - decahedron
  - icosahedron
  - Winterbottom
authors:
  - name: J. Magnus Rahm
    orcid: 
    affiliation: 1
  - name: Paul Erhart
    orcid:
    affiliation: 1
affiliations:
 - name: Department of Physics, Chalmers University of Technology, Gothenburg, Sweden
   index: 1
date: 27 November 2019
bibliography: paper.bib

---

# Summary

Nanoparticles have attracted continued interest in academia and industry over
the last few decades due to their remarkable properties that differ from the
same materials in bulk. These properties are dependent on not only the size of
the nanoparticles but also their shape. It is thus of great importance for
nanoscientists to be able to predict the shape of nanoparticles of different
materials and in different environments.

In the continuum limit, the equilibrium shape of nanoparticles can be
determined with the so-called Wulff construction [@Wul01]. Wulff's theorem
states that the distance from the center of the nanoparticle to a facet is
proportional to the surface energy of that facet. The equilbibrium shape,
often referred to as the Wulff shape, can thus be determined provided that the
orientation-dependent surface energy is known.

The Wulff construction has been generalized to nanoparticles of icosahedral and
decahedral geometry [@Mar83] as well as nanoparticles on surfaces (so-called
Winterbottom constructions [@Win67]). Several software packages exist that solve
the Wulff construction and/or some of its generalizations [@ZucChaDah12;
@RooMcCCar98; @PinDavJai13] but a user-friendly implementation including the
relevant generalizations has been lacking.

``WulffPack`` is a Python package that carries out the Wulff construction and
its generalizations using an efficient algorithm based on calculation of the
convex hull [@BarDobDob96] of the vertices of the dual of the Wulff polyhedron
[@RooMcCCar98; @VirGomOli19]. The user provides surface energies and crystal
symmetry and ``WulffPack`` returns a versatile object that, at its core,
contains the coordinates of the Wulff shape. Extraction of symmetry operations
is handled internally with ``spglib`` [@TogTan18]. ``WulffPack`` includes
functionality for visualizing the constructed shapes using ``Matplotlib``
[@Hun07] (Fig. 1). There are also functions for analyzing the constructed shape,
most notably in terms of area fraction of symmetrically inequivalent facets.
This quantity is important in applications where properties of the material are
facet-dependent, such as in catalysis. Finally, using the Atomic Simulation
Environment [@LarMorBlo17], an atomistic representation of the Wulff shape can
also be extracted.

An extensive user guide including a documentation of the API is available at
[`http://wulffpack.materialsmodeling.org/`](http://wulffpack.materialsmodeling.org/).

![Truncated octahedron (left), decahedron (middle) and icosahedron (right), as
visualized in ``WulffPack``.](particles.png)

# Acknowledgements

This work was funded by the Knut and Alice Wallenberg Foundation and the Swedish
Research Council. Computer time allocations by the Swedish National
Infrastructure for Computing at NSC (Linköping) and PDC (Stockholm) are
gratefully acknowledged.

# References