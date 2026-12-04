# GEMINI.md — `geometor/bertrand-russell`

## 1. Purpose & Scope

`geometor/bertrand-russell` (`geometor.bertrand_russell`) is the authoritative **GEOMETOR** primary-source archive, multi-track Book Codex (`:layout: book`), Ink-to-Vector `.euclid-graphic` SVG diagram engine, and cross-corpus concordance for the foundational geometric treatises of **Bertrand Russell (1872–1970)**:

1. **Codex I — *The Principles of Mathematics* (1903, 1st ed., Cambridge University Press)**:
   - Verbatim 1903 Preface (pp. v–ix), Part I Chapter I (*Definition of Pure Mathematics*, §§ 1–10, pp. 3–9), and Part VI (*Space*, Chapters XLIV–LII, §§ 351–436, pp. 371–461) — **96 numbered sections** across 11 chapter units (`index.rst`, `summary.rst`, `notes.rst`).
   - Preserves exact page-break anchors (`.. _pom-p404:` through `.. _pom-p407:`, etc.) and section anchors (`.. _pom-1:` .. `.. _pom-436:`), including the locus classicus in **Chapter XLVII (§§ 389–391, pp. 404–407)** on Euclid `I.1` circle intersection, `I.4` superposition, the mercury thermometer paradox, and the three-part congruence postulate.
   - **Public-Domain Constraint**: Strictly excludes Russell's 1937 George Allen & Unwin second-edition introduction.
2. **Codex II — *An Essay on the Foundations of Geometry* (1897, 1st ed., Cambridge University Press)**:
   - Unabridged source-first Book Codex backed by **229 archival 300-DPI scans** (`0003.png`–`0231.png`, Harvard College Library Farrar Fund copy, Internet Archive `anessayonfounda01russgoog`) under `resources/foundations_of_geometry/folios/`, with 100% per-folio `<NNNN>.rst` transcriptions, `<NNNN>.notes.rst` logs, `<NNNN>.json` manifests, `folio_map.json`, and `structure_map.json`.
   - Compiles deterministically via `publish assemble` into the Book Root, 6 chapter containers, and 26 3-track leaf units covering Preface, Dedication, Introduction, Chapters I–IV (**§§ 1–209**, pp. 1–201), all **201 authorial footnotes**, and **9 Ink-to-Vector calibrated `.euclid-graphic` SVGs** (`0045.g1.svg`..`0169.g1.svg`) with folio-level interactive `:g:` wiring.

> **Strict Authorial Isolation**: Never confuse **Bertrand Russell (1872–1970)** (`geometor/bertrand-russell`) with Walter Russell (`walter-russell`).

---

## 2. Key Python Modules (`src/geometor/bertrand_russell/`)

- `assemble.py`: Deterministic source-first Book Codex assembler (`assemble_edition()`, `assemble_all()`, CLI `geometor-bertrand-russell-assemble` / `publish assemble`) compiling 100% of `docsrc/foundations_of_geometry/` directly from `resources/foundations_of_geometry/` (collections, 26 units, co-located calibrated SVGs, balanced footnotes with multi-page Footnote 144 merging, Archival Folio Provenance tables, and live `docsrc/sources/**/_stats.rst.inc` metrics).
- `diagrams.py`: Calibrated 5-layer `.euclid-graphic` SVG generator (`write_folio_svgs()`, `generate_all_diagrams()`) producing all 9 geometric figures from the 1897 *Essay* (`0045.g1.svg`..`0169.g1.svg` and `docsrc/_static/diagrams/efg-fig-01-p021.svg`..`efg-fig-09-p145.svg`), calibrated directly in pixel coordinates against the archival scan crops (`>= 96.5%`–`100%` stroke-to-ink overlap).
- `concordance.py`: Dataclasses (`SourceRecord`, `RussellLocus`, `ExternalTarget`, `ConcordanceEntry`), SHA-256 primary-source integrity verifier (`verify_source_checksums()`), cross-corpus concordance search/lookup helpers (`find_concordance_by_section()`, `find_concordance_by_corpus()`), and JSON registry loaders.
- `commentary.py`: Structured scholarly apparatus (`POM_APPARATUS` and `EFG_APPARATUS`) supplying executive summaries, argumentative flowcharts, key theses, and cross-corpus critical notes.
- `compile_codex.py`: Deterministic HTML-to-RST compiler (`compile_all()`, CLI `geometor-bertrand-russell`) for legacy source extraction and 1903 PoM apparatus registries.

---

## 3. Editorial & Technical Invariants

1. **Source-First Folio Layer (`resources/foundations_of_geometry/`)**:
   - Edit 1897 *Essay* prose, footnotes, and interactive `:g:` bindings strictly at the folio layer (`resources/foundations_of_geometry/folios/<NNNN>.rst`), editorial summaries/notes under `resources/foundations_of_geometry/{summaries,notes}/`, and container metadata in `structure_map.json`; regenerate `docsrc/foundations_of_geometry/` via `publish assemble`.
   - Keep frontmatter `:folio:` / `:folios:` badges in unit headers (footer-only rendering, zero inline `.. folio::` directives).
2. **Verbatim Primary Tracks (`index.rst`)**:
   - Historical prose must remain 100% verbatim to the 1897 and 1903 Cambridge University Press first editions.
   - Never embed `.. code-block:: python` or `.. py_file::` inside historical treatise tracks.
3. **Sphinx & `photon-platform/publish` Conventions**:
   - `global_conf.py` enforces fixed RST heading underline levels: `=` (H1), `-` (H2), `~` (H3), `^` (H4). Never skip a heading level.
   - Top-level `docsrc/{bibliography,people,glossary,sources}/` paired with `resources/{citations,persons,glossary}.json` power `:cite:`, `:person:`, and `:term:` hover-card links across both Book Codices.
4. **Verification Gate**:
   - Every change must pass `publish assemble --check`, `publish audit-book --strict`, `publish folio-links`, `ruff check src tests`, `pytest`, and `publish build` with zero warnings and zero errors.
