"""Scholarly Book Codex and cross-corpus concordance for Bertrand Russell's treatises on geometry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from geometor.bertrand_russell.compile_codex import compile_all
from geometor.bertrand_russell.concordance import (
    ConcordanceEntry,
    ExternalLocus,
    RussellLocus,
    apparatus_slug,
    find_concordance_by_corpus,
    find_concordance_by_section,
    get_repo_root,
    load_apparatus_registries,
    load_concordance,
    load_sources_manifest,
    verify_source_checksums,
)
from geometor.bertrand_russell.diagrams import generate_all_diagrams, write_folio_svgs

__version__ = "0.2.2"

if TYPE_CHECKING:
    from geometor.bertrand_russell.assemble import assemble_all, assemble_edition

_LAZY_ASSEMBLE_EXPORTS = frozenset({"assemble_all", "assemble_edition"})


def __getattr__(name: str) -> object:
    """Lazily load build-time assembler exports without importing publish at package init."""
    if name in _LAZY_ASSEMBLE_EXPORTS:
        from geometor.bertrand_russell import assemble

        return getattr(assemble, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "ConcordanceEntry",
    "ExternalLocus",
    "RussellLocus",
    "__version__",
    "apparatus_slug",
    "assemble_all",
    "assemble_edition",
    "compile_all",
    "find_concordance_by_corpus",
    "find_concordance_by_section",
    "generate_all_diagrams",
    "get_repo_root",
    "load_apparatus_registries",
    "load_concordance",
    "load_sources_manifest",
    "verify_source_checksums",
    "write_folio_svgs",
]
