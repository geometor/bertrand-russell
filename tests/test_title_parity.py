"""Primary-source title parity, heading hygiene, and provenance colophon tests for both books."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCSRC = REPO_ROOT / "docsrc"
DOC_EFG = DOCSRC / "foundations_of_geometry"
DOC_POM = DOCSRC / "principles_of_mathematics"

EXPECTED_EFG_TITLES: dict[str, str] = {
    "index.rst": "An Essay on the Foundations of Geometry",
    "preface/index.rst": "Preface and Dedication",
    "preface/sec_01/index.rst": "Preface and Dedication",
    "introduction/index.rst": (
        "Introduction: Our Problem Defined by Its Relations to Logic, Psychology and Mathematics"
    ),
    "introduction/sec_01/index.rst": "Introduction (§§ 1–4)",
    "introduction/sec_02/index.rst": "Introduction (§§ 5–8)",
    "introduction/sec_03/index.rst": "Forecast of the Work",
    "ch_01/index.rst": "Chapter I: A Short History of Metageometry",
    "ch_01/sec_01/index.rst": "First Period",
    "ch_01/sec_02/index.rst": "Second Period",
    "ch_01/sec_03/index.rst": "Third Period",
    "ch_01/sec_04/index.rst": "A Short History of Metageometry (§§ 46–50)",
    "ch_02/index.rst": (
        "Chapter II: Critical Account of Some Previous Philosophical Theories of Geometry"
    ),
    "ch_02/sec_01_kant/index.rst": "Kant",
    "ch_02/sec_02_riemann/index.rst": "Riemann",
    "ch_02/sec_03_helmholtz/index.rst": "Helmholtz",
    "ch_02/sec_04_erdmann/index.rst": "Erdmann",
    "ch_02/sec_05_lotze/index.rst": "Lotze",
    "ch_02/sec_06_delboeuf/index.rst": "Delbœuf",
    "ch_03/index.rst": "Chapter III: The Axioms of Projective and Metrical Geometry",
    "ch_03/sec_a1/index.rst": "Section A: The Axioms of Projective Geometry (§§ 102–110)",
    "ch_03/sec_a2/index.rst": "Section A: The Axioms of Projective Geometry (§§ 111–114)",
    "ch_03/sec_a3/index.rst": "Section A: The Axioms of Projective Geometry (§§ 115–122)",
    "ch_03/sec_a4/index.rst": "Section A: The Axioms of Projective Geometry (§§ 123–140)",
    "ch_03/sec_b1/index.rst": "Section B: The Axioms of Metrical Geometry (§§ 141–142)",
    "ch_03/sec_b2/index.rst": "I. The Axiom of Free Mobility",
    "ch_03/sec_b3/index.rst": "II. The Axiom of Dimensions",
    "ch_03/sec_b4/index.rst": "III. The Axiom of Distance",
    "ch_04/index.rst": "Chapter IV: Philosophical Consequences",
    "ch_04/sec_01/index.rst": "Philosophical Consequences (§§ 180–193)",
    "ch_04/sec_02/index.rst": "Philosophical Consequences (§§ 194–200)",
    "ch_04/sec_03/index.rst": "Philosophical Consequences (§§ 201–208)",
    "ch_04/sec_04/index.rst": "Conclusion",
}

EXPECTED_POM_TITLES: dict[str, str] = {
    "index.rst": "The Principles of Mathematics",
    "preface/index.rst": "Preface",
    "preface/sec_01/index.rst": "Preface",
    "ch_01/index.rst": "Chapter I: Definition of Pure Mathematics",
    "ch_01/sec_01/index.rst": "Definition of Pure Mathematics (§§ 1–5)",
    "ch_01/sec_02/index.rst": "Definition of Pure Mathematics (§§ 6–10)",
    "ch_44/index.rst": "Chapter XLIV: Dimensions and Complex Numbers",
    "ch_44/sec_01/index.rst": "Dimensions and Complex Numbers (§§ 351–355)",
    "ch_44/sec_02/index.rst": "Dimensions and Complex Numbers (§§ 356–360)",
    "ch_45/index.rst": "Chapter XLV: Projective Geometry",
    "ch_45/sec_01/index.rst": "Projective Geometry (§§ 361–366)",
    "ch_45/sec_02/index.rst": "Projective Geometry (§§ 367–373)",
    "ch_46/index.rst": "Chapter XLVI: Descriptive Geometry",
    "ch_46/sec_01/index.rst": "Descriptive Geometry (§§ 374–380)",
    "ch_46/sec_02/index.rst": "Descriptive Geometry (§§ 381–387)",
    "ch_47/index.rst": "Chapter XLVII: Metrical Geometry",
    "ch_47/sec_01/index.rst": "Metrical Geometry (§§ 388–391)",
    "ch_47/sec_02/index.rst": "Metrical Geometry (§§ 392–399)",
    "ch_47/sec_03/index.rst": "Metrical Geometry (§§ 400–404)",
    "ch_48/index.rst": "Chapter XLVIII: Relation of Metrical to Projective and Descriptive Geometry",
    "ch_48/sec_01/index.rst": (
        "Relation of Metrical to Projective and Descriptive Geometry (§§ 405–411)"
    ),
    "ch_49/index.rst": "Chapter XLIX: Definitions of Various Spaces",
    "ch_49/sec_01/index.rst": "Definitions of Various Spaces (§§ 412–415)",
    "ch_50/index.rst": "Chapter L: The Continuity of Space",
    "ch_50/sec_01/index.rst": "The Continuity of Space (§§ 416–422)",
    "ch_51/index.rst": "Chapter LI: Logical Arguments Against Points",
    "ch_51/sec_01/index.rst": "Logical Arguments Against Points (§§ 423–431)",
    "ch_52/index.rst": "Chapter LII: Kant's Theory of Space",
    "ch_52/sec_01/index.rst": "Kant's Theory of Space (§§ 432–436)",
}

_UNDERLINE_RE = re.compile(r"^[=\-~^\"+#*`]{3,}$")
_BIB_TAG_RE = re.compile(r"\((?:1897|1903|1st\s+Ed\.|pp?\.\s*\d+)")
_ALL_CAPS_WORD_RE = re.compile(r"\b[A-Z]{4,}\b")
_ROMAN_NUMERALS = frozenset({"XLIV", "XLV", "XLVI", "XLVII", "XLVIII", "XLIX", "VIII", "XIII"})


def _extract_h1(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    for i in range(len(lines) - 1):
        title = lines[i].strip()
        ul = lines[i + 1].strip()
        if title and not _UNDERLINE_RE.match(title) and re.match(r"^={3,}$", ul):
            return title
    raise AssertionError(f"Missing H1 heading in {path}")


def test_efg_1897_primary_source_title_and_boundary_parity() -> None:
    """Every 1897 EFG container, unit, summary, and notes H1 matches Russell's Cambridge 1897 edition."""
    actual_index_paths = sorted(p.relative_to(DOC_EFG).as_posix() for p in DOC_EFG.rglob("index.rst"))
    assert actual_index_paths == sorted(EXPECTED_EFG_TITLES.keys())

    for rel, expected in EXPECTED_EFG_TITLES.items():
        idx_path = DOC_EFG / rel
        assert _extract_h1(idx_path) == expected
        sum_path = idx_path.parent / "summary.rst"
        assert sum_path.is_file()
        assert _extract_h1(sum_path) == f"Summary — {expected}"
        notes_path = idx_path.parent / "notes.rst"
        if notes_path.is_file():
            assert _extract_h1(notes_path) == f"Critical Notes — {expected}"

    # Verify authentic 1897 Chapter II and Chapter III.B section boundaries
    expected_boundaries = {
        "ch_02/sec_01_kant/index.rst": (51, 59),
        "ch_02/sec_02_riemann/index.rst": (60, 65),
        "ch_02/sec_03_helmholtz/index.rst": (66, 73),
        "ch_02/sec_04_erdmann/index.rst": (74, 84),
        "ch_02/sec_05_lotze/index.rst": (85, 97),
        "ch_02/sec_06_delboeuf/index.rst": (98, 101),
        "ch_03/sec_b1/index.rst": (141, 142),
        "ch_03/sec_b2/index.rst": (143, 157),
    }
    for rel, (first_sec, last_sec) in expected_boundaries.items():
        txt = (DOC_EFG / rel).read_text(encoding="utf-8")
        secs = [int(m) for m in re.findall(r"^\.\. _efg-(\d+):$", txt, flags=re.MULTILINE)]
        assert secs == list(range(first_sec, last_sec + 1)), (
            f"Section boundary mismatch in {rel}: expected {first_sec}..{last_sec}, got {secs}"
        )


def test_pom_1903_primary_source_title_parity() -> None:
    """Every 1903 PoM container, unit, summary, and notes H1 matches Russell's Cambridge 1903 edition."""
    actual_index_paths = sorted(p.relative_to(DOC_POM).as_posix() for p in DOC_POM.rglob("index.rst"))
    assert actual_index_paths == sorted(EXPECTED_POM_TITLES.keys())

    for rel, expected in EXPECTED_POM_TITLES.items():
        idx_path = DOC_POM / rel
        assert _extract_h1(idx_path) == expected
        sum_path = idx_path.parent / "summary.rst"
        assert sum_path.is_file()
        assert _extract_h1(sum_path) == f"Summary — {expected}"
        notes_path = idx_path.parent / "notes.rst"
        if notes_path.is_file():
            assert _extract_h1(notes_path) == f"Critical Notes — {expected}"


def test_heading_hygiene_and_provenance_colophons_across_both_books() -> None:
    """Enforce clean underlines, zero math/tags/ALL-CAPS in headings, provenance colophons, and no _stats.rst.inc."""
    for book_dir in (DOC_EFG, DOC_POM):
        for rst_file in sorted(book_dir.rglob("*.rst")):
            txt = rst_file.read_text(encoding="utf-8")
            lines = txt.splitlines()
            for i in range(len(lines) - 1):
                title = lines[i].strip()
                ul = lines[i + 1].strip()
                if title and not _UNDERLINE_RE.match(title) and _UNDERLINE_RE.match(ul):
                    assert len(ul) >= len(title), f"Short underline in {rst_file}:{i + 1}: {title!r}"
                    assert ":math:" not in title and "$" not in title, (
                        f"Math markup in heading {rst_file}:{i + 1}: {title!r}"
                    )
                    if ul[0] == "=":
                        assert not _BIB_TAG_RE.search(title), (
                            f"Bibliographic/page tag in H1 {rst_file}: {title!r}"
                        )
                        caps = [w for w in _ALL_CAPS_WORD_RE.findall(title) if w not in _ROMAN_NUMERALS]
                        assert not caps, f"ALL-CAPS word(s) {caps} in H1 {rst_file}: {title!r}"

        notes_files = sorted(book_dir.rglob("notes.rst"))
        assert len(notes_files) >= 17
        for nf in notes_files:
            ntxt = nf.read_text(encoding="utf-8")
            assert ".. container:: provenance-colophon" in ntxt, f"Missing provenance-colophon in {nf}"
            assert ".. list-table::" not in ntxt, f"Legacy provenance list-table found in {nf}"
            assert "Archival Folio Provenance" not in ntxt, f"Legacy provenance heading in {nf}"

    # Preserve docsrc/sources/ cleanup with zero _stats.rst.inc files
    assert list((DOCSRC / "sources").rglob("_stats.rst.inc")) == []
