"""Deterministic source-first Book Codex assembler for Russell's *Foundations of Geometry* (1897).

Assembles 100% of ``docsrc/foundations_of_geometry/`` directly from
``resources/foundations_of_geometry/`` on every ``publish assemble`` invocation:

- Book Root and 6 Chapter ``.. collection::`` container pages compiled declaratively from
  ``structure_map.json["collections"]`` via ``sync_collection_containers``
- Book Root and 6 Chapter analytical summaries compiled from ``summaries/``
- All 26 treatise leaf units across 3 synchronized tracks:

  - ``index.rst`` (de-paginated verbatim 1897 Cambridge first-edition prose compiled directly
    from ``folios/<NNNN>.rst`` across 203 printed pages [pp. v–vi, 1–201], with mid-page section
    slicing, seamless cross-folio paragraph & Footnote 144 merging, balanced unit footnotes,
    co-located calibrated ``.euclid-graphic`` SVGs, and interactive ``:g:`` wiring)
  - ``summary.rst`` (analytical summary compiled from ``summaries/<ch>/<sec>.rst``)
  - ``notes.rst`` (editorial commentary from ``notes/<ch>/<sec>.rst`` plus deterministic
    **Archival Provenance** colophon rendered via ``render_provenance_colophon``)

Usage::

    python -m geometor.bertrand_russell.assemble --check
    python -m geometor.bertrand_russell.assemble
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        render_provenance_colophon,
        sync_collection_containers,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        render_provenance_colophon,
        sync_collection_containers,
    )

EDITION_SLUG = "foundations_of_geometry"
BOOK_DOCSRC = "foundations_of_geometry"
POM_DOCSRC = "principles_of_mathematics"
GH_ORG = "geometor"
GH_REPO = "bertrand-russell"
GH_BRANCH = "main"
IA_BASE_URL = "https://archive.org/details/anessayonfounda01russgoog"

_FOLIO_META_LINE_RE = re.compile(
    r"^:(?:folio|page|section|language|book|title|unit|kind|status|signature):(?:\s|$)"
)
_SOURCE_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_DIRECTIVE_START_RE = re.compile(r"^\.\.\s+[a-zA-Z0-9_-]+::")
_FOOTNOTE_DEF_RE = re.compile(r"^\.\.\s+\[#([A-Za-z0-9_]+)\]")
_INLINE_FOLIO_DIRECTIVE_RE = re.compile(r"^\.\.\s+folio::\b")
_ANCHOR_LINE_RE = re.compile(r"^\.\.\s+_([^:]+):\s*$")
_HEADING_UNDERLINE_RE = re.compile(r"^[=\-~^\"+#*`]{3,}$")
_TRANSITION_RE = re.compile(r"^-{4,}$")
_SEC_START_RE = re.compile(r"^\*\*(\d+)\.\*\*")
_HYPHEN_END_RE = re.compile(r"([A-Za-z\u00C0-\u024F])-\s*$")
_TERMINAL_PUNCT_RE = re.compile(r"[.?!:]$")
_TRAILING_CLOSERS_RE = re.compile(r"(\s*\[#[A-Za-z0-9_]+\]_|\*|\)|\]|\"|\u201d|')+\s*$")
_LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
_CHAPTER_OPEN_RUBRIC_RE = re.compile(
    r"^\.\.\s+rubric::\s*(?:PREFACE\.|INTRODUCTION\.|CHAPTER\s+[IVX]+\.|Section\s+[AB]\.)",
    re.IGNORECASE,
)

__all__ = [
    "BOOK_DOCSRC",
    "EDITION_SLUG",
    "assemble_all",
    "assemble_edition",
    "compile_unit_en_body",
    "default_repo_root",
    "main",
]


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/bertrand-russell`` repository."""
    return Path(__file__).resolve().parents[3]


def _write_if_changed(path: Path, content: str, *, write: bool) -> bool:
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    changed = existing != content
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return changed


def _write_bytes_if_changed(path: Path, data: bytes, *, write: bool) -> bool:
    existing = path.read_bytes() if path.is_file() else None
    changed = existing != data
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return changed


def _rst_heading(title: str, char: str) -> str:
    clean = " ".join(title.splitlines()).strip()
    return f"{clean}\n{char * max(len(clean), 4)}"


def _format_frontmatter(fields: list[tuple[str, str]]) -> str:
    return "\n".join(f":{k}: {v}" for k, v in fields if v)


def _split_source_meta_and_body(text: str) -> tuple[dict[str, str], str]:
    """Split leading RST frontmatter field lines from body."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        m = _SOURCE_META_LINE_RE.match(s)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def _extract_leading_anchors(body: str) -> tuple[list[str], str]:
    """Extract leading ``.. _anchor:`` lines from ``body``."""
    lines = body.splitlines()
    anchors: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        m = _ANCHOR_LINE_RE.match(s)
        if m:
            anchors.append(m.group(1).strip())
            i += 1
            continue
        break
    return anchors, "\n".join(lines[i:]).strip()


def _dedupe_anchors(anchors: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for anc in anchors:
        clean = anc.strip().lstrip("_").rstrip(":")
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def _strip_inline_folio_directives(body: str) -> str:
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if _INLINE_FOLIO_DIRECTIVE_RE.match(lines[i].strip()):
            i += 1
            while i < n:
                nxt = lines[i]
                if not nxt.strip():
                    i += 1
                    break
                if nxt.startswith((" ", "\t")):
                    i += 1
                    continue
                break
            continue
        out.append(lines[i])
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _parse_folio_file(folio_path: Path) -> tuple[dict[str, str], list[str], list[str]]:
    """Parse ``<NNNN>.rst`` into ``(meta, body_blocks, footnote_section_blocks)``."""
    raw = folio_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        if _FOLIO_META_LINE_RE.match(s):
            k, v = s[1:].split(":", 1)
            meta[k.strip()] = v.strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1

    rest_lines = lines[i:]
    # Split body vs footnote area at first standalone `----` transition
    body_lines: list[str] = []
    fn_lines: list[str] = []
    in_fn = False
    for ln in rest_lines:
        if not in_fn and _TRANSITION_RE.match(ln.strip()):
            in_fn = True
            continue
        if in_fn:
            fn_lines.append(ln)
        else:
            body_lines.append(ln)

    return meta, _split_rst_blocks(body_lines), _split_rst_blocks(fn_lines)


def _split_rst_blocks(lines: list[str]) -> list[str]:
    """Indentation-aware RST block splitter keeping multi-line directives & footnotes intact."""
    blocks: list[str] = []
    n = len(lines)
    i = 0
    while i < n:
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        first = lines[i]
        if _DIRECTIVE_START_RE.match(first) or _FOOTNOTE_DEF_RE.match(first):
            start = i
            i += 1
            while i < n:
                if lines[i].strip() and not lines[i].startswith((" ", "\t")):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
        else:
            start = i
            i += 1
            while i < n and lines[i].strip():
                if _DIRECTIVE_START_RE.match(lines[i]) or _FOOTNOTE_DEF_RE.match(lines[i]):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
    return blocks


def _is_heading_block(block: str) -> bool:
    ls = [ln.rstrip() for ln in block.strip().splitlines() if ln.strip()]
    if len(ls) == 2 and _HEADING_UNDERLINE_RE.match(ls[1].strip()):
        return True
    return bool(
        len(ls) == 3
        and _HEADING_UNDERLINE_RE.match(ls[0].strip())
        and _HEADING_UNDERLINE_RE.match(ls[2].strip())
    )


def _is_structural_block(block: str, *, allow_sec_start: bool = False) -> bool:
    s = block.strip()
    if not s or _is_heading_block(s):
        return True
    if _TRANSITION_RE.match(s) or s == "* * *":
        return True
    # Centered / indented display equations or poetry
    first_raw = block.splitlines()[0]
    if first_raw.startswith("   "):
        return True
    first = s.splitlines()[0].lstrip()
    if _DIRECTIVE_START_RE.match(first) or first.startswith(("| ", "+-", ".. _", ".. [")):
        return True
    if not allow_sec_start and _SEC_START_RE.match(first):
        return True
    return bool(_LIST_ITEM_RE.match(first))


def _join_prose(prev: str, nxt: str) -> str:
    """Join continuation prose across a folio boundary, healing hyphenated and split-italic breaks."""
    p = prev.rstrip()
    n = nxt.strip()
    # Heal split italic across folio boundary (e.g. p. 172 -> p. 173: `*...the*` + `*two points.*`)
    if p.endswith("*") and not p.endswith("**") and n.startswith("*") and not n.startswith("**"):
        return p[:-1] + " " + n[1:]
    if _HYPHEN_END_RE.search(p):
        return _HYPHEN_END_RE.sub(r"\1", p) + n
    return p + " " + n


def _should_merge_prose(prev: str, nxt: str) -> bool:
    if _is_structural_block(prev, allow_sec_start=True) or _is_structural_block(nxt, allow_sec_start=False):
        return False
    if _HYPHEN_END_RE.search(prev):
        return True
    tail = _TRAILING_CLOSERS_RE.sub("", prev.strip())
    return bool(tail and not _TERMINAL_PUNCT_RE.search(tail))


def _indent_block(block: str, prefix: str = "   ") -> str:
    return "\n".join(f"{prefix}{ln}" if ln.strip() else "" for ln in block.splitlines())


def _merge_footnotes(raw_fn_sections: list[list[str]]) -> dict[str, str]:
    """Assemble per-folio footnote blocks, seamlessly merging multi-folio Footnote 144."""
    defs: dict[str, list[str]] = {}
    fn144_cont_blocks: list[str] = []
    fn144_end_blocks: list[str] = []

    for section in raw_fn_sections:
        mode = "normal"
        for blk in section:
            s = blk.strip()
            if s.startswith(".. rubric:: Footnote 144 (continued)"):
                mode = "fn144_cont"
                continue
            if s.startswith(".. rubric:: Footnote 144 (concluded)"):
                mode = "fn144_end"
                continue
            if mode == "fn144_cont":
                fn144_cont_blocks.append(s)
                continue
            if mode == "fn144_end":
                fn144_end_blocks.append(s)
                continue
            m = _FOOTNOTE_DEF_RE.match(s)
            if m:
                fn_id = m.group(1)
                defs[fn_id] = [s]

    # Merge Footnote 144's p. 144 + p. 145 (with 0169.g1.svg) + p. 146 fragments cleanly
    if "efg_fn144" in defs and (fn144_cont_blocks or fn144_end_blocks):
        base_def = defs["efg_fn144"][0]
        merged_paras: list[str] = [base_def]
        pending_pre_fig = ""
        for idx_c, blk in enumerate(fn144_cont_blocks):
            if idx_c == 0 and not blk.startswith(".. "):
                merged_paras[0] = f"{merged_paras[0].rstrip()} {blk.lstrip()}"
            elif blk.startswith(".. picture::"):
                merged_paras.append(_indent_block(blk))
            elif idx_c + 1 < len(fn144_cont_blocks) and fn144_cont_blocks[idx_c + 1].startswith(".. picture::"):
                # Hold mid-sentence lead-in before Fig. 9 so the sentence stays unbroken right after the picture
                pending_pre_fig = blk.rstrip()
            elif pending_pre_fig:
                merged_paras.append(_indent_block(f"{pending_pre_fig} {blk.lstrip()}"))
                pending_pre_fig = ""
            else:
                merged_paras.append(_indent_block(blk))
        if pending_pre_fig:
            merged_paras.append(_indent_block(pending_pre_fig))
        for idx_e, blk in enumerate(fn144_end_blocks):
            if idx_e == 0 and merged_paras and not merged_paras[-1].lstrip().startswith(".. "):
                merged_paras[-1] = f"{merged_paras[-1].rstrip()} {blk.lstrip()}"
            else:
                merged_paras.append(_indent_block(blk))
        defs["efg_fn144"] = ["\n\n".join(merged_paras)]

    return {k: "\n\n".join(v) for k, v in defs.items()}


def _slice_unit_folio_blocks(
    blocks: list[str],
    *,
    sec_first: int | None,
    sec_last: int | None,
    is_first_folio: bool,
    is_last_folio: bool,
) -> tuple[list[str], bool]:
    """Slice a folio's body blocks to the section range ``[sec_first, sec_last]``.

    Returns ``(sliced_blocks, starts_at_folio_top)`` so page anchors are emitted only once.
    """
    start_idx = 0
    end_idx = len(blocks)
    starts_at_top = True

    if is_first_folio and sec_first is not None:
        for i, blk in enumerate(blocks):
            m = _SEC_START_RE.match(blk.strip())
            if m and int(m.group(1)) == sec_first:
                # Include any immediately preceding subheading rubric (e.g. "Second Period.", "Kant.")
                j = i
                while j > 0 and blocks[j - 1].strip().startswith(".. rubric::"):
                    j -= 1
                start_idx = j
                # If non-rubric prose preceded start_idx, this unit started mid-page (prev unit owns the page anchor)
                if any(not b.strip().startswith(".. rubric::") for b in blocks[:start_idx]):
                    starts_at_top = False
                break

    if is_last_folio and sec_last is not None:
        next_sec = sec_last + 1
        for i in range(start_idx, len(blocks)):
            m = _SEC_START_RE.match(blocks[i].strip())
            if m and int(m.group(1)) == next_sec:
                j = i
                while j > start_idx and blocks[j - 1].strip().startswith(".. rubric::"):
                    j -= 1
                end_idx = j
                break

    return blocks[start_idx:end_idx], starts_at_top


def compile_unit_en_body(
    unit: dict[str, Any],
    folios_dir: Path,
    toc_titles: dict[str, str],
    emitted_pages: set[str],
) -> str:
    """Compile de-paginated verbatim 1897 English RST body for one unit from ``folios/<NNNN>.rst``."""
    slug = str(unit["slug"])
    fids: list[str] = [str(f) for f in unit.get("folios") or []]
    sec_first: int | None = unit.get("sec_first")
    sec_last: int | None = unit.get("sec_last")

    assembled: list[str] = []
    fn_sections: list[list[str]] = []

    for idx, fid in enumerate(fids):
        folio_path = folios_dir / f"{fid}.rst"
        fmeta, body_blocks, fn_blocks = _parse_folio_file(folio_path)
        fn_sections.append(fn_blocks)
        page_label = str(fmeta.get("page") or "").strip()

        sliced, starts_at_top = _slice_unit_folio_blocks(
            body_blocks,
            sec_first=sec_first,
            sec_last=sec_last,
            is_first_folio=(idx == 0),
            is_last_folio=(idx == len(fids) - 1),
        )
        # Drop redundant chapter-opener rubrics (already rendered by unit H1/rubric)
        filtered: list[str] = []
        for blk in sliced:
            if _CHAPTER_OPEN_RUBRIC_RE.match(blk.strip()):
                continue
            filtered.append(blk)

        if not filtered:
            continue

        # Determine whether to emit page anchor `.. _efg-p<page>:` for this folio
        emit_page_anchor: str | None = None
        if (
            page_label
            and page_label.isdigit()
            and page_label not in emitted_pages
            and (idx > 0 or starts_at_top)
        ):
            emit_page_anchor = f".. _efg-p{page_label}:"
            emitted_pages.add(page_label)

        # Merge first block seamlessly with previous folio's trailing paragraph if sentence continues
        if assembled and _should_merge_prose(assembled[-1], filtered[0]):
            if emit_page_anchor:
                # Insert page anchor right before the merged paragraph (or keep unbroken paragraph)
                # Place anchor right before the paragraph containing the page break (matches legacy PoM/EFG)
                assembled.insert(len(assembled) - 1, emit_page_anchor)
                emit_page_anchor = None
            assembled[-1] = _join_prose(assembled[-1], filtered[0])
            filtered = filtered[1:]

        for bi, blk in enumerate(filtered):
            if bi == 0 and emit_page_anchor and not _SEC_START_RE.match(blk.strip()):
                # If this block opens a new section, place section anchor/heading first, then page anchor
                assembled.append(emit_page_anchor)
                emit_page_anchor = None

            m_sec = _SEC_START_RE.match(blk.strip())
            if m_sec:
                sec_num = m_sec.group(1)
                sec_title = toc_titles.get(sec_num, f"Section {sec_num}")
                assembled.append(f".. _efg-{sec_num}:")
                assembled.append(_rst_heading(f"§ {sec_num}. {sec_title}", "-"))
                if emit_page_anchor:
                    assembled.append(emit_page_anchor)
                    emit_page_anchor = None

            assembled.append(blk)

        if emit_page_anchor:
            assembled.append(emit_page_anchor)

    body_text = "\n\n".join(assembled).strip()

    # Collect and balance all footnotes referenced in this unit's body
    fn_map = _merge_footnotes(fn_sections)
    ref_order: list[str] = []
    for fn_id in re.findall(r"\[#(efg_fn\d+)\]_", body_text):
        if fn_id not in ref_order:
            ref_order.append(fn_id)

    if ref_order:
        fn_out = [".. rubric:: Footnotes"]
        for fn_id in ref_order:
            if fn_id in fn_map:
                fn_out.append(fn_map[fn_id])
        body_text = f"{body_text}\n\n" + "\n\n".join(fn_out)

    # Sanity check for preface unit (no sections, clean prose)
    _ = slug
    return body_text.strip()


def _render_provenance_colophon(
    folios: list[str],
    folio_map_entries: dict[str, Any],
    *,
    repo_root: Path,
    folios_dir: Path,
    unit_slug: str,
) -> str:
    """Render compact Archival Provenance colophon for ``notes.rst`` via ``render_provenance_colophon``."""
    records = [
        FolioRecord(
            folio_id=fid,
            rst_path=folios_dir / f"{fid}.rst",
            png_path=folios_dir / f"{fid}.png",
            notes_path=folios_dir / f"{fid}.notes.rst",
            json_path=folios_dir / f"{fid}.json",
            page=str((folio_map_entries.get(fid) or {}).get("page") or ""),
        )
        for fid in folios
    ]
    witness = (
        "Primary witness: Bertrand A. W. Russell, *An Essay on the Foundations of Geometry* "
        "(Cambridge: At the University Press, 1897; Internet Archive "
        f"`anessayonfounda01russgoog <{IA_BASE_URL}>`__, Harvard College Library, Farrar Fund)."
    )
    colophon = render_provenance_colophon(
        records,
        repo_root=repo_root,
        gh_org=GH_ORG,
        gh_repo=GH_REPO,
        gh_branch=GH_BRANCH,
        unit_rel_docsrc=f"{BOOK_DOCSRC}/{unit_slug}",
    )
    return f"{witness}\n\n{colophon}".strip() + "\n"


def _sync_pom_provenance_colophons(
    repo_root: Path,
    *,
    write: bool,
) -> list[str]:
    """Ensure every ``principles_of_mathematics`` unit ``notes.rst`` ends with a ``render_provenance_colophon`` block."""
    pom_dir = repo_root / "docsrc" / POM_DOCSRC
    pom_src = repo_root / "resources" / "bertrand_russell" / "sources" / "pom_1903_extract.html"
    pom_toc_path = repo_root / "resources" / "bertrand_russell" / "sources" / "pom_1903_toc.json"
    if not pom_dir.is_dir() or not pom_src.is_file():
        return []

    pom_toc: dict[str, Any] = (
        json.loads(pom_toc_path.read_text(encoding="utf-8")) if pom_toc_path.is_file() else {}
    )
    changed: list[str] = []
    for notes_path in sorted(pom_dir.glob("*/*/notes.rst")):
        unit_dir = notes_path.parent
        idx_path = unit_dir / "index.rst"
        if not idx_path.is_file():
            continue
        idx_text = idx_path.read_text(encoding="utf-8")
        idx_meta, _idx_body = _split_source_meta_and_body(idx_text)
        raw_folios = [f.strip() for f in (idx_meta.get("folios") or "").split(",") if f.strip()]
        if not raw_folios and idx_meta.get("folio"):
            raw_folios = [idx_meta["folio"].strip()]

        records: list[FolioRecord] = []
        for fid in raw_folios:
            m_sec = re.search(r"(\d+)$", fid)
            page = ""
            if m_sec and m_sec.group(1) in pom_toc:
                page = str(pom_toc[m_sec.group(1)].get("page") or "")
            records.append(
                FolioRecord(
                    folio_id=fid,
                    rst_path=pom_src,
                    png_path=None,
                    notes_path=None,
                    json_path=None,
                    page=page,
                )
            )
        # Ensure multi-page end-page coverage from `.. _pom-p<N>:` anchors when present
        page_anchors = re.findall(r"^\.\. _pom-p(\d+|[ivxlcdm]+):$", idx_text, flags=re.MULTILINE)
        if records and not any(r.page for r in records) and page_anchors:
            if len(page_anchors) == 1:
                records[0].page = page_anchors[0]
            else:
                records.append(
                    FolioRecord(
                        folio_id="",
                        rst_path=pom_src,
                        png_path=None,
                        notes_path=None,
                        json_path=None,
                        page=page_anchors[-1],
                    )
                )
                records[0].page = page_anchors[0]
        elif records and page_anchors and page_anchors[-1].isdigit():
            last_pg = page_anchors[-1]
            if records[-1].page and int(last_pg) > int(records[-1].page):
                records[-1].page = last_pg

        unit_rel = unit_dir.relative_to(repo_root / "docsrc").as_posix()
        colophon = render_provenance_colophon(
            records,
            repo_root=repo_root,
            gh_org=GH_ORG,
            gh_repo=GH_REPO,
            gh_branch=GH_BRANCH,
            unit_rel_docsrc=unit_rel,
        )
        witness = (
            "Primary witness: Bertrand Russell, *The Principles of Mathematics*, Vol. I "
            "(Cambridge: At the University Press, 1903)."
        )
        raw_notes = notes_path.read_text(encoding="utf-8")
        base_notes = re.split(
            r"\n+(?:Primary witness:|\.\.\s+container::\s+provenance-colophon)",
            raw_notes,
        )[0].rstrip()
        rendered = f"{base_notes}\n\n{witness}\n\n{colophon.strip()}\n"
        if _write_if_changed(notes_path, rendered, write=write):
            changed.append(f"{unit_rel}/notes.rst")
    return changed


def _sync_unit_svgs(
    folios: list[str],
    folios_dir: Path,
    unit_dir: Path,
    *,
    write: bool,
) -> list[str]:
    """Copy calibrated ``<NNNN>.g1.svg`` files for ``folios`` into ``unit_dir`` (omitting routine PNGs)."""
    changed: list[str] = []
    for fid in folios:
        jpath = folios_dir / f"{fid}.json"
        if not jpath.is_file():
            continue
        data = json.loads(jpath.read_text(encoding="utf-8"))
        for gfx in data.get("graphics") or []:
            svg_name = str(gfx.get("svg_file") or gfx.get("svg") or "").strip()
            if svg_name:
                src_svg = folios_dir / svg_name
                if src_svg.is_file() and _write_bytes_if_changed(
                    unit_dir / svg_name, src_svg.read_bytes(), write=write
                ):
                    changed.append(svg_name)
            # Prune superseded routine diagram PNGs in unit_dir when publish_png is False
            png_name = str(gfx.get("file") or "").strip()
            if png_name and not bool(gfx.get("publish_png", False)):
                stale_png = unit_dir / png_name
                if stale_png.is_file():
                    if write:
                        stale_png.unlink()
                    changed.append(f"pruned:{png_name}")
    return changed


def _render_summary_file(
    src_path: Path,
    *,
    folios_csv: str = "",
    folio_first: str = "",
) -> str:
    """Compile a summary track from ``resources/foundations_of_geometry/summaries/``."""
    meta, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
    anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)

    fm_fields: list[tuple[str, str]] = [
        ("layout", meta.get("layout", "book")),
        ("type", meta.get("type", "summary")),
    ]
    for opt_k in ("title", "canonical_id", "excerpt"):
        if meta.get(opt_k):
            fm_fields.append((opt_k, meta[opt_k]))
    if folio_first:
        fm_fields.append(("folio", folio_first))
    if folios_csv:
        fm_fields.append(("folios", folios_csv))

    parts = [_format_frontmatter(fm_fields)]
    if anchors:
        parts.append("\n".join(f".. _{a}:" for a in _dedupe_anchors(anchors)))
    parts.append(body)
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def _render_notes_file(
    src_path: Path,
    *,
    folios: list[str],
    folio_map_entries: dict[str, Any],
    repo_root: Path,
    folios_dir: Path,
    unit_slug: str,
) -> str:
    """Compile a unit ``notes.rst`` combining editorial commentary and archival provenance colophon."""
    meta, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
    anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    body = re.split(
        r"\n+(?:Archival Folio Provenance\n-+|Folio Audit Trail[^\n]*\n-+|Primary witness:|\.\.\s+container::\s+provenance-colophon)",
        body,
    )[0].strip()

    fm_fields: list[tuple[str, str]] = [
        ("type", meta.get("type", "notes")),
        ("layout", meta.get("layout", "book")),
    ]
    if folios:
        fm_fields.append(("folio", folios[0]))
        fm_fields.append(("folios", ", ".join(folios)))

    prov = _render_provenance_colophon(
        folios,
        folio_map_entries,
        repo_root=repo_root,
        folios_dir=folios_dir,
        unit_slug=unit_slug,
    )
    parts = [_format_frontmatter(fm_fields)]
    if anchors:
        parts.append("\n".join(f".. _{a}:" for a in _dedupe_anchors(anchors)))
    parts.append(body)
    parts.append(prov.strip())
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def assemble_edition(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble ``docsrc/foundations_of_geometry/`` deterministically from archival folios."""
    do_write = bool(write) and not bool(check)
    root = Path(repo_root).expanduser().resolve() if repo_root else default_repo_root()
    ed_dir = root / "resources" / EDITION_SLUG
    folios_dir = ed_dir / "folios"
    book_docsrc = root / "docsrc" / BOOK_DOCSRC

    smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
    fmap_raw = json.loads((ed_dir / "folio_map.json").read_text(encoding="utf-8"))
    folio_map_entries: dict[str, Any] = (
        fmap_raw.get("folios") if isinstance(fmap_raw.get("folios"), dict) else fmap_raw
    )
    toc_titles: dict[str, str] = dict(smap.get("toc_titles") or {})

    audit = audit_edition_structure(ed_dir)
    containers: list[dict[str, Any]] = list(smap.get("collections") or [])
    smap_units: list[dict[str, Any]] = list(smap.get("units") or [])

    diffs: list[str] = []
    written_files: list[str] = []

    # 1. Sync Book Root & 6 Chapter .. collection:: containers
    coll_results = sync_collection_containers(book_docsrc, containers, write=do_write)
    for cr in coll_results:
        if cr.get("changed"):
            rel_c = str(cr.get("path") or "index.rst")
            diffs.append(rel_c)
            if do_write:
                written_files.append(rel_c)

    # 2. Sync Book Root & 6 Chapter container summaries
    root_sum_src = ed_dir / "summaries" / "index.rst"
    if root_sum_src.is_file():
        rendered_root_sum = _render_summary_file(root_sum_src)
        if _write_if_changed(book_docsrc / "summary.rst", rendered_root_sum, write=do_write):
            diffs.append("summary.rst")
            if do_write:
                written_files.append("summary.rst")

    seen_chapters: set[str] = set()
    for u in smap_units:
        ch = str(u["chapter"])
        if ch in seen_chapters:
            continue
        seen_chapters.add(ch)
        ch_sum_src = ed_dir / "summaries" / ch / "index.rst"
        if ch_sum_src.is_file():
            rendered_ch_sum = _render_summary_file(ch_sum_src)
            rel_cs = f"{ch}/summary.rst"
            if _write_if_changed(book_docsrc / rel_cs, rendered_ch_sum, write=do_write):
                diffs.append(rel_cs)
                if do_write:
                    written_files.append(rel_cs)

    # 3. Compile all 26 leaf units in canonical book order
    emitted_pages: set[str] = set()
    units_out: list[dict[str, Any]] = []

    for umeta in smap_units:
        slug = str(umeta["slug"])
        ch = str(umeta["chapter"])
        sec_dir_name = str(umeta["section_dir"])
        unit_dir = book_docsrc / slug
        folios: list[str] = [str(f) for f in umeta.get("folios") or []]
        folios_csv = ", ".join(folios)
        folio_first = folios[0] if folios else ""
        pages_str = str(umeta.get("pages") or "")
        page_first = str(umeta.get("page_first") or "")
        order_val = int(umeta.get("order") or 1)
        canon_id = str(umeta.get("canonical_id") or slug)
        title = str(umeta.get("title") or canon_id)
        rubric = str(umeta.get("rubric") or "")
        excerpt = str(umeta.get("excerpt") or "")
        anchors = _dedupe_anchors(list(umeta.get("anchors") or []))

        changed_files: list[str] = []

        # Sync co-located calibrated .euclid-graphic SVGs for this unit
        changed_files.extend(_sync_unit_svgs(folios, folios_dir, unit_dir, write=do_write))

        # Track 1: Primary English text compiled from folios/<NNNN>.rst -> index.rst
        en_body = compile_unit_en_body(umeta, folios_dir, toc_titles, emitted_pages)
        en_fm = _format_frontmatter(
            [
                ("layout", "book"),
                ("type", "section"),
                ("order", str(order_val)),
                ("canonical_id", canon_id),
                ("folio", folio_first),
                ("folios", folios_csv),
                ("page", page_first),
                ("title", title),
                ("excerpt", excerpt),
            ]
        )
        en_parts: list[str] = [en_fm]
        if anchors:
            en_parts.append("\n".join(f".. _{a}:" for a in anchors))
        en_parts.append(_rst_heading(title, "="))
        if rubric:
            en_parts.append(f".. rubric:: {rubric}")
        en_parts.append(en_body)
        rendered_en = "\n\n".join(p for p in en_parts if p).rstrip() + "\n"
        if _write_if_changed(unit_dir / "index.rst", rendered_en, write=do_write):
            changed_files.append("index.rst")

        # Track 2: Analytical Summary -> summary.rst
        sum_src = ed_dir / "summaries" / ch / f"{sec_dir_name}.rst"
        if sum_src.is_file():
            rendered_sum = _render_summary_file(
                sum_src,
                folios_csv=folios_csv,
                folio_first=folio_first,
            )
            if _write_if_changed(unit_dir / "summary.rst", rendered_sum, write=do_write):
                changed_files.append("summary.rst")

        # Track 3: Critical Notes + Archival Provenance colophon -> notes.rst
        not_src = ed_dir / "notes" / ch / f"{sec_dir_name}.rst"
        if not_src.is_file():
            rendered_not = _render_notes_file(
                not_src,
                folios=folios,
                folio_map_entries=folio_map_entries,
                repo_root=root,
                folios_dir=folios_dir,
                unit_slug=slug,
            )
            if _write_if_changed(unit_dir / "notes.rst", rendered_not, write=do_write):
                changed_files.append("notes.rst")

        for cf in changed_files:
            rel_u = f"{slug}/{cf}"
            diffs.append(rel_u)
            if do_write:
                written_files.append(rel_u)

        units_out.append(
            {
                "unit": slug,
                "canonical_id": canon_id,
                "folios": folios,
                "pages": pages_str,
                "changed_files": changed_files,
            }
        )

    # 4. Sync Archival Provenance colophons on Principles of Mathematics notes.rst (when present)
    pom_changed = _sync_pom_provenance_colophons(root, write=do_write)
    for rel_p in pom_changed:
        diffs.append(rel_p)
        if do_write:
            written_files.append(rel_p)

    audit_ok = bool(audit.get("ok"))
    return {
        "edition": EDITION_SLUG,
        "audit": audit,
        "audit_ok": audit_ok,
        "ok": audit_ok and (do_write or not diffs),
        "collections": coll_results,
        "collections_count": len(coll_results),
        "units": units_out,
        "units_count": len(units_out),
        "diffs": [] if do_write else diffs,
        "written": written_files,
    }


def assemble_all(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble all source-backed editions in ``geometor/bertrand-russell``."""
    return assemble_edition(repo_root=repo_root, write=write, check=check)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for ``python -m geometor.bertrand_russell.assemble``."""
    parser = argparse.ArgumentParser(
        description="Assemble docsrc/foundations_of_geometry/ deterministically from archival folios.",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Path to repository root (default: auto-detected).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and check for diffs without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit compact JSON assembly report.",
    )
    args = parser.parse_args(argv)
    res = assemble_edition(args.repo, write=not args.check, check=args.check)
    if args.as_json:
        print(json.dumps(res, indent=2, default=str))
    else:
        mode = "CHECK" if args.check else "ASSEMBLED"
        audit = res["audit"]
        print(
            f"[{mode}] bertrand-russell:{EDITION_SLUG}: "
            f"{audit['content_folios']}/{audit['total_scans']} content folios, "
            f"units={res['units_count']}, diffs={len(res['diffs'])}, audit_ok={res['audit_ok']}"
        )
        for d in res["diffs"][:15]:
            print(f"  ! diff -> {d}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
