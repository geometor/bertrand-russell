"""Verification suite for geometor.bertrand_russell Dual Book Codex & Concordance."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from geometor.bertrand_russell import (
    __version__,
    apparatus_slug,
    find_concordance_by_corpus,
    find_concordance_by_section,
    load_apparatus_registries,
    load_concordance,
    load_sources_manifest,
    verify_source_checksums,
)
from geometor.bertrand_russell.commentary import EFG_APPARATUS, POM_APPARATUS
from geometor.bertrand_russell.compile_codex import EFG_CHAPTER_SPECS, POM_CHAPTER_SPECS
from geometor.bertrand_russell.diagrams import DIAGRAM_SPECS, FOLIO_DIAGRAM_SPECS

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCSRC = REPO_ROOT / "docsrc"


def _strip_rst_inline_markup(text: str) -> str:
    """Normalize compiled RST text to plain prose for verbatim substring comparison."""
    s = text
    s = re.sub(r":(?:ref|cite|person|term|g|eq|just):`([^`<]+?)\s*<[^>]+>`", r"\1", s)
    s = re.sub(r"\s*\[#[A-Za-z0-9_]+\]_", "", s)
    s = s.replace(r"\ ", "")
    s = s.replace("**", "").replace("*", "").replace("$", "")
    return re.sub(r"\s+", " ", s).strip()


def test_package_version_and_source_checksums() -> None:
    """All archived 1897 and 1903 primary source files match SHA-256 checksums and byte counts."""
    assert __version__ == "0.2.1"
    manifest = load_sources_manifest(REPO_ROOT)
    assert len(manifest.get("works", [])) == 2
    verification = verify_source_checksums(REPO_ROOT)
    assert len(verification) == 5
    assert all(ok for _path, ok in verification), f"Checksum mismatch: {verification}"


def test_pom_1903_codex_completeness_and_public_domain_scope() -> None:
    """Codex I covers all 11 canonical chapters, all 96 sections, and omits the 1937 introduction."""
    pom_dir = DOCSRC / "principles_of_mathematics"
    assert (pom_dir / "index.rst").is_file()
    assert (pom_dir / "summary.rst").is_file()
    assert len(POM_CHAPTER_SPECS) == 11
    assert len(POM_APPARATUS) >= 11

    en_texts: list[str] = []
    for spec in POM_CHAPTER_SPECS:
        stem = spec["stem"]
        unit_dir = pom_dir / stem
        assert (unit_dir / "summary.rst").is_file(), f"Missing PoM chapter summary: {unit_dir}"
        sec_dirs = sorted(d for d in unit_dir.iterdir() if d.is_dir() and (d / "index.rst").is_file())
        assert len(sec_dirs) >= 1, f"No section directories in {unit_dir}"
        for sec_dir in sec_dirs:
            for track_file in ("index.rst", "summary.rst", "notes.rst"):
                track_path = sec_dir / track_file
                assert track_path.is_file(), f"Missing PoM track file: {track_path}"
            content = (sec_dir / "index.rst").read_text(encoding="utf-8")
            assert ".. code-block:: python" not in content
            assert "Introduction to the Second Edition" not in content
            assert "1937" not in content
            en_texts.append(content)

    combined_en = "\n".join(en_texts)
    expected_sections = list(range(1, 11)) + list(range(351, 437))
    assert len(expected_sections) == 96
    for sec in expected_sections:
        matches = re.findall(rf"^\.\. _pom-{sec}:$", combined_en, flags=re.MULTILINE)
        assert len(matches) == 1, f"Expected unique anchor .. _pom-{sec}:, got {len(matches)}"

    ch47_en = "\n".join(
        p.read_text(encoding="utf-8")
        for p in sorted((pom_dir / "ch_47").glob("*/index.rst"))
    )
    for page_num in (404, 405, 406, 407):
        assert f".. _pom-p{page_num}:" in ch47_en


def test_efg_1897_codex_completeness_and_footnotes() -> None:
    """Codex II covers all 6 canonical chapters, all 209 sections, and balanced footnotes."""
    efg_dir = DOCSRC / "foundations_of_geometry"
    assert (efg_dir / "index.rst").is_file()
    assert (efg_dir / "summary.rst").is_file()
    assert len(EFG_CHAPTER_SPECS) == 6
    assert len(EFG_APPARATUS) >= 6

    en_texts: list[str] = []
    total_fn_defs = 0
    for spec in EFG_CHAPTER_SPECS:
        stem = spec["stem"]
        unit_dir = efg_dir / stem
        assert (unit_dir / "summary.rst").is_file(), f"Missing EFG chapter summary: {unit_dir}"
        sec_dirs = sorted(d for d in unit_dir.iterdir() if d.is_dir() and (d / "index.rst").is_file())
        assert len(sec_dirs) >= 1, f"No section directories in {unit_dir}"
        for sec_dir in sec_dirs:
            for track_file in ("index.rst", "summary.rst", "notes.rst"):
                track_path = sec_dir / track_file
                assert track_path.is_file(), f"Missing EFG track file: {track_path}"
            sec_en = sec_dir / "index.rst"
            en_content = sec_en.read_text(encoding="utf-8")
            assert ".. code-block:: python" not in en_content
            en_texts.append(en_content)

            fn_refs = set(re.findall(r"\[#(efg_fn\d+)\]_", en_content))
            fn_defs = set(re.findall(r"^\.\. \[#(efg_fn\d+)\]", en_content, flags=re.MULTILINE))
            assert fn_refs == fn_defs, f"Footnote mismatch in {sec_en}: diff={fn_refs ^ fn_defs}"
            total_fn_defs += len(fn_defs)

    assert total_fn_defs >= 170

    combined_en = "\n".join(en_texts)
    for sec in range(1, 210):
        matches = re.findall(rf"^\.\. _efg-{sec}:$", combined_en, flags=re.MULTILINE)
        assert len(matches) == 1, f"Expected unique anchor .. _efg-{sec}:, got {len(matches)}"


def test_verbatim_passages_and_concordance_excerpts() -> None:
    """Canonical passages in both codices and all concordance 1903 excerpts match verbatim."""
    pom_ch1 = _strip_rst_inline_markup(
        "\n".join(
            p.read_text(encoding="utf-8")
            for p in sorted((DOCSRC / "principles_of_mathematics" / "ch_01").glob("*/index.rst"))
        )
    )
    assert "Pure Mathematics is the class of all propositions of the form" in pom_ch1

    pom_ch47 = _strip_rst_inline_markup(
        "\n".join(
            p.read_text(encoding="utf-8")
            for p in sorted((DOCSRC / "principles_of_mathematics" / "ch_47").glob("*/index.rst"))
        )
    )
    for phrase in (
        "There is no evidence whatever that the circles which we are told to construct intersect",
        "strikes every intelligent child as a juggle",
        "can no more change its position than the leopard can change his spots",
        "column of mercury in a thermometer",
        "most fatally vicious circle if we attempt to define metrical properties by rigidity",
        "This is, in fact, the exact assumption which is concealed in the method of superposition.",
    ):
        assert phrase in pom_ch47, f"Missing canonical PoM Ch. XLVII phrase: {phrase}"

    efg_ch3a = _strip_rst_inline_markup(
        (DOCSRC / "foundations_of_geometry" / "ch_03" / "sec_a2" / "index.rst").read_text(
            encoding="utf-8"
        )
    )
    assert "Given any three points A, B, D in one straight line, the quadrilateral construction" in efg_ch3a

    efg_ch3b = _strip_rst_inline_markup(
        (DOCSRC / "foundations_of_geometry" / "ch_03" / "sec_b2" / "index.rst").read_text(
            encoding="utf-8"
        )
    )
    assert "Spatial magnitudes can be moved from place to place without distortion" in efg_ch3b

    entries = load_concordance(REPO_ROOT)
    assert len(entries) == 10
    for entry in entries:
        stem = entry.russell_1903.chapter
        chapter_rst = "\n".join(
            p.read_text(encoding="utf-8")
            for p in sorted((DOCSRC / "principles_of_mathematics" / stem).glob("*/index.rst"))
        )
        normalized_chapter = _strip_rst_inline_markup(chapter_rst)
        normalized_excerpt = re.sub(r"\s+", " ", entry.russell_1903.verbatim_excerpt).strip()
        assert normalized_excerpt in normalized_chapter, (
            f"Concordance excerpt for {entry.id} not found verbatim in {stem}"
        )


def test_svg_diagrams_well_formed_and_embedded() -> None:
    """All 9 calibrated .euclid-graphic SVGs parse cleanly and are co-located/embedded in Codex II."""
    diag_dir = DOCSRC / "_static" / "diagrams"
    assert len(DIAGRAM_SPECS) == 9
    assert len(FOLIO_DIAGRAM_SPECS) == 9

    efg_dir = DOCSRC / "foundations_of_geometry"
    efg_all_rst = "\n".join(
        p.read_text(encoding="utf-8")
        for p in sorted(efg_dir.rglob("*/index.rst"))
    )
    colocated_svgs = {p.name: p for p in efg_dir.rglob("*.g1.svg")}

    for fid, (folio_svg, static_svg, _builder_fn) in FOLIO_DIAGRAM_SPECS.items():
        # Verify static mirror
        static_path = diag_dir / static_svg
        assert static_path.is_file(), f"Missing static diagram SVG: {static_path}"
        # Verify co-located unit SVG synced from resources/foundations_of_geometry/folios/
        assert folio_svg in colocated_svgs, f"Missing co-located SVG {folio_svg} under docsrc/"
        raw_svg = colocated_svgs[folio_svg].read_text(encoding="utf-8")
        assert len(raw_svg) > 400
        assert "<script" not in raw_svg.lower()
        root = ET.fromstring(raw_svg)
        assert root.tag.endswith("svg")
        assert root.attrib.get("viewBox")
        assert "euclid-graphic" in root.attrib.get("class", "")
        assert root.attrib.get("data-coord-space") == "pixel"
        assert root.attrib.get("data-folio") == fid
        assert f".. picture:: {folio_svg}" in efg_all_rst, f"SVG {folio_svg} not embedded via .. picture::"


def test_concordance_queries_and_apparatus_role_integrity() -> None:
    """All :cite:, :person:, :term:, and :ref: roles across docsrc/ resolve without orphans."""
    hoenen_entries = find_concordance_by_corpus("geometor/hoenen", REPO_ROOT)
    euclid_entries = find_concordance_by_corpus("geometor/euclid", REPO_ROOT)
    pappus_entries = find_concordance_by_corpus("geometor/pappus", REPO_ROOT)
    assert len(hoenen_entries) >= 6
    assert len(euclid_entries) >= 2
    assert len(pappus_entries) >= 1

    sec390_entries = find_concordance_by_section("1903", "390", REPO_ROOT)
    assert len(sec390_entries) >= 2

    regs = load_apparatus_registries(REPO_ROOT)
    citations = regs["citations"]
    persons = regs["persons"]
    glossary = regs["glossary"]

    bib_dir = DOCSRC / "bibliography"
    if bib_dir.is_dir():
        bib_rst = "\n".join(p.read_text(encoding="utf-8") for p in sorted(bib_dir.glob("*.rst")))
    else:
        bib_rst = (DOCSRC / "bibliography.rst").read_text(encoding="utf-8")
    pers_rst = "\n".join(p.read_text(encoding="utf-8") for p in sorted((DOCSRC / "people").glob("*.rst")))
    glos_rst = (DOCSRC / "glossary.rst").read_text(encoding="utf-8")

    all_rst_files = [
        p for p in sorted(DOCSRC.rglob("*.rst")) if "modules/api/" not in p.as_posix()
    ]
    assert len(all_rst_files) >= 65

    defined_labels: set[str] = set()
    for rst_file in all_rst_files:
        txt = rst_file.read_text(encoding="utf-8")
        for lbl in re.findall(r"^\.\. _([A-Za-z0-9_.-]+):$", txt, flags=re.MULTILINE):
            defined_labels.add(lbl.lower())

    euclid_inv_labels: set[str] = set()
    euclid_inv = REPO_ROOT.parent / "euclid" / "docs" / "objects.inv"
    if euclid_inv.is_file():
        import zlib
        with euclid_inv.open("rb") as fh:
            for _ in range(4):
                fh.readline()
            for ln in zlib.decompress(fh.read()).decode("utf-8").splitlines():
                if " std:label " in ln:
                    euclid_inv_labels.add(ln.split()[0].lower())

    role_re = re.compile(r":(cite|person|term|ref):`([^`]+)`")
    for rst_file in all_rst_files:
        txt = rst_file.read_text(encoding="utf-8")
        for role, body in role_re.findall(txt):
            m_target = re.search(r"<([^>]+)>\s*$", body)
            target = m_target.group(1).strip() if m_target else body.strip()
            if role == "cite":
                assert target in citations, f"Unregistered :cite: `{target}` in {rst_file}"
                assert f".. _cite-{apparatus_slug(target)}:" in bib_rst
            elif role == "person":
                assert target in persons, f"Unregistered :person: `{target}` in {rst_file}"
                assert f".. _person-{apparatus_slug(target)}:" in pers_rst
            elif role == "term":
                assert target in glossary, f"Unregistered :term: `{target}` in {rst_file}"
                assert f".. _term-{apparatus_slug(target)}:" in glos_rst
            elif role == "ref":
                low = target.lower()
                if low.startswith("euclid:"):
                    if euclid_inv_labels:
                        assert low.split(":", 1)[1] in euclid_inv_labels, (
                            f"Unresolved Euclid InterSphinx :ref: `{target}` in {rst_file}"
                        )
                else:
                    assert low in defined_labels, (
                        f"Unresolved :ref: `{target}` in {rst_file}"
                    )
