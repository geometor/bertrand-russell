:date: 26.334-095000
:author: phi ARCHITECT
:type: log
:categories: codex, polish
:tags: folios, summary, audit, bertrand-russell

==============================================================
Wave 2 Codex Purity & Footer-Bar Folio Provenance (v0.1.4)
==============================================================

Completed Wave 2 Book Codex purity and footer-bar folio provenance upgrades across both treatises (*An Essay on the Foundations of Geometry*, 1897, and *The Principles of Mathematics*, 1903):

- Removed the 2 duplicate ``.. toctree::`` directives colliding with ``.. collection::`` in ``docsrc/foundations_of_geometry/index.rst`` and ``docsrc/principles_of_mathematics/index.rst``.
- Migrated all 348 inline ``.. folio::`` directives across 43 section tracks into frontmatter ``:folio:`` / ``:folios:`` metadata (307/307 primary-source folio badges resolved cleanly).
- Authored all 19 missing ``summary.rst`` (``:layout: book``) synopses covering both Book Roots and all 17 chapter containers across Codex I and Codex II.
- Updated ``tests/test_codex.py`` for the canonical English-first folder-per-unit layout and bumped ``geometor.bertrand_russell`` to ``0.1.4``.
