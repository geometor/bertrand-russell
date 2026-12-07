=========
changelog
=========

0.2.2 (2026-12-07)
------------------

- **Fixed**: Lazy-load ``assemble_all`` / ``assemble_edition`` via PEP 562 ``__getattr__`` in ``geometor.bertrand_russell.__init__`` so importing ``geometor.bertrand_russell`` in Sphinx ``docsrc/conf.py`` on GitHub Actions does not eagerly pull in build-time ``photon_platform.publish.folio_assemble`` helpers.

0.2.1 (2026-12-06)
------------------

- **Publication-Grade Title & Structural Parity**: Verified all 26 units of *An Essay on the Foundations of Geometry* (1897) directly against the 300-DPI Harvard/IA scans (``0013``–``0223``) and all 17 units of *The Principles of Mathematics* (1903) against the 1903 TOC/witness, realigning Chapter II philosopher boundaries (``Kant`` §§ 51–59, ``Riemann`` §§ 60–65, ``Helmholtz`` §§ 66–73, ``Erdmann`` §§ 74–84, ``Lotze`` §§ 85–97, ``Delbœuf`` §§ 98–101) and moving ``§ 143`` under its printed heading ``I. The Axiom of Free Mobility``, fixing the Preface dedication excerpt (John McTaggart Ellis McTaggart), restoring Russell's authentic 1897 and 1903 chapter/section headings verbatim, and moving editorial synopses cleanly into ``:excerpt:`` cards and ``.. rubric::`` headers inside ``summary.rst`` and ``notes.rst``.
- **Provenance Colophon & Hygiene**: Upgraded ``src/geometor/bertrand_russell/assemble.py`` to use shared ``render_provenance_colophon`` across all 43 unit ``notes.rst`` files of both books, preserved clean ``docsrc/sources/`` without ``_stats.rst.inc``, removed ``:math:`` from summary headings, and added ``tests/test_title_parity.py``.
- **Verification**: Passed ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` errors/warnings), ``publish folio-links`` (758/758 badges resolved), ``pytest`` (12 passed), ``ruff`` (``0`` issues), title-parity validation (``0`` issues), and ``publish build --clean`` (``0`` warnings).

0.2.0 (2026-12-04)
------------------

- **added**: Integrated 229 archival 300-DPI first-edition page scans of *An Essay on the Foundations of Geometry* (Cambridge, 1897; Harvard College Library Farrar Fund copy, Internet Archive ``anessayonfounda01russgoog``) under ``resources/foundations_of_geometry/folios/`` (``0003.png``–``0231.png``), paired with 100% per-folio transcriptions (``<NNNN>.rst``), philological decision logs (``<NNNN>.notes.rst``), graphics manifests (``<NNNN>.json``), ``folio_map.json``, and 100%-classified ``structure_map.json``.
- **added**: Cropped all 9 geometric figures directly from the 1897 archival scans (``<NNNN>.g1.png``) and calibrated all 9 interactive 5-layer ``.euclid-graphic`` vector SVGs (``<NNNN>.g1.svg``, ``96.5%``–``100.0%`` stroke-to-ink overlap) with folio-level ``:g:`` interactive bindings (97 bindings across Figs. 3–9).
- **added**: Implemented deterministic source-first assembler ``geometor.bertrand_russell.assemble`` (``assemble_edition`` / ``assemble_all`` / ``publish assemble``) compiling 100% of ``docsrc/foundations_of_geometry/``—including Book Root and 6 chapter ``.. collection::`` containers, all 26 3-track leaf units, co-located calibrated SVGs, balanced 201 footnotes (with seamless multi-page Footnote 144 merging), and GitHub/Internet Archive provenance tables—verified by cold-rebuild ``tmp_path`` byte-for-byte parity tests in ``tests/test_assemble.py``.
- **changed**: Migrated ``foundations_of_geometry`` frontmatter ``:folio:`` / ``:folios:`` badges to 4-digit archival scan IDs (758/758 folio badges resolved, 0 ignored scans) and updated ``docsrc/sources/foundations_of_geometry/`` with the Harvard College Library witness record and live ``_stats.rst.inc`` assembly metrics.

0.1.5 (2026-12-01)
------------------

- **changed**: Refine Book Codex collection navigation (removing contrived manual TOCs while preserving authentic historical printed tables of contents), enrich collection cards with curated plain-text ``:excerpt:`` descriptions and representative ``:card_image:`` graphics, and wire Euclid references to canonical ``geometor/euclid`` InterSphinx records via ``publish v0.11.0``.

0.1.4 (2026-11-30)
------------------

- Removed duplicate ``.. toctree::`` blocks alongside ``.. collection::`` in ``docsrc/foundations_of_geometry/index.rst`` and ``docsrc/principles_of_mathematics/index.rst``.
- Migrated all 348 inline ``.. folio::`` directives across 43 section tracks into frontmatter ``:folio:`` / ``:folios:`` provenance metadata (307/307 folio badges resolved).
- Authored concise, scholarly ``summary.rst`` (``:layout: book``) files for both Book Roots and all 17 chapter containers (19 summaries total), reaching ``issues=0 | advisories=0`` under ``publish audit-book --strict``.
- Updated ``tests/test_codex.py`` to match the English-first folder-per-unit hierarchy (``*/index.rst``, ``*/summary.rst``, ``*/notes.rst``) and verify all container summaries.

0.1.3 (2026-11-14)
------------------

- Standardized top-level ``About`` page (``docsrc/about/index.rst`` promoted to top header ``:order: 10``) with the three-pillar GEOMETOR semantic-extraction mission and archival provenance; retired ``docsrc/mission/`` stubs cleanly into Home and ``About``.

0.1.2 (2026-11-14)
------------------

- **changed**: Standardized Book Title Page, top-level Header Navigation (``Book``, ``People``, ``Bibliography``, ``Usage``), Reader's Guide (``docsrc/usage/``), featured Author/Translator profiles in ``People``, and English structural terminology.

0.1.1 (2026-11-13)
------------------

- Curated and mapped primary-source folio links for 1897 *Essay on the Foundations of Geometry* and 1903 *Principles of Mathematics* (305/305 directives resolved).

0.1.0 (2026-11-11)
------------------

- Initial public-domain Dual Book Codex release of ``geometor-bertrand-russell``.
- **Codex I — *The Principles of Mathematics* (1903, 1st ed.)**: Compiled 11 3-track chapter units covering all 96 foundational and geometrical sections (1903 Preface, Part I Ch. I §§ 1–10, and Part VI *Space* Chs. XLIV–LII §§ 351–436, pp. 371–461), preserving original Cambridge pagination anchors and omitting the copyrighted 1937 second-edition introduction.
- **Codex II — *An Essay on the Foundations of Geometry* (1897, 1st ed.)**: Compiled 7 3-track chapter units covering all 209 numbered sections (§§ 1–209), all 171 author's footnotes, and 9 analytical SVG geometric diagrams.
- **Cross-Corpus Scholarly Apparatus**: Added 10-locus bidirectional concordance linking Russell (1897 & 1903) to ``geometor/hoenen`` (*De Noetica Geometriae*, 1954), ``geometor/euclid`` (Heath's *Euclid's Elements*, 1908), and ``geometor/pappus``, backed by verified SHA-256 source manifests and ``citations.json``, ``persons.json``, and ``glossary.json`` registries.
