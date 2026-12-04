:type: source_record
:author: Bertrand Russell
:year: 1897
:card_image: foundations_of_geometry/ch_03/sec_a2/0149.g1.svg
:media_style: vector
:description: Russell's expanded Trinity Fellowship dissertation tracing the history of non-Euclidean metageometry (Lobatchewsky, Bolyai, Riemann, Helmholtz, Klein, Cayley) and deducing the a priori axioms of projective and metrical space.

.. _sources-foundations-of-geometry:

=========================================================
An Essay on the Foundations of Geometry — Sources & Build
=========================================================

.. rubric:: Source Provenance & Semantic Assembly — :doc:`Read An Essay on the Foundations of Geometry </foundations_of_geometry/index>`

The Journey
-----------

*An Essay on the Foundations of Geometry* (Cambridge University Press, 1897) is compiled directly from archival 300-DPI page scans of the Harvard College Library Farrar Fund first-edition witness (``anessayonfounda01russgoog``) paired with the verbatim Project Gutenberg #52091 transcription, preserving every printed page break, all 209 numbered sections, and all 201 authorial footnotes.

Semantic Assembly & Graphics
----------------------------

* **Folio-First Assembly** — Every archival leaf under ``resources/foundations_of_geometry/folios/`` pairs its scan PNG with a page-aligned transcription (``.rst``), philological decision log (``.notes.rst``), and graphics manifest (``.json``) reviewable side-by-side in ``publish folio``. ``publish assemble`` compiles the complete folder-per-unit codex (EN · Summary · Notes) deterministically without inline ``.. folio::`` prose breaks.
* **Ink-to-Vector Calibration** — All nine 1897 geometric diagrams are cropped from the archival scans (``<NNNN>.g1.png``) and calibrated as interactive 5-layer ``.euclid-graphic`` vector SVGs (``<NNNN>.g1.svg``) wired directly to the treatise text via ``:g:`` bindings.

.. include:: _stats.rst.inc

Specimen Pages
--------------

* :doc:`Projective Coordinates and the Complete Quadrilateral </foundations_of_geometry/ch_03/sec_a2/index>` — Figures 6–8 (pp. 123–125) including von Staudt's complete quadrilateral construction with interactive ``:g:`` highlights.
* :doc:`Second Period: The Metrical Period </foundations_of_geometry/ch_01/sec_02/index>` — Riemann's geodesic manifold (Fig. 1, p. 21) and Beltrami's pseudosphere.
* :doc:`Deduction of the Projective Axioms </foundations_of_geometry/ch_03/sec_a4/index>` — Multi-page Footnote 144 (pp. 144–146) with calibrated Fig. 9 (p. 145).

Primary Witnesses
-----------------

.. source-directory::
   :sort: year
