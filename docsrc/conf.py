import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_WORKSPACE_ROOT = _REPO_ROOT.parent
if str(_REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "src"))

from photon_platform.publish.global_conf import *

import geometor.bertrand_russell as module

version = module.__version__

org = "geometor"
org_name = "GEOMETOR"

repo = "bertrand-russell"
repo_name = "bertrand-russell"

setup_globals(org, org_name, repo, repo_name)

site_title = "Bertrand Russell"
project = site_title
html_title = f"{site_title} • {org_name}"
author = "Bertrand Russell • Digital Edition GEOMETOR"
copyright = "1897, 1903 Cambridge University Press • Digital Edition GEOMETOR"

# Exclude top-level AutoAPI index included directly inside docsrc/modules/index.rst
_pkg_api_index = "modules/api/geometor/bertrand_russell/index.rst"
if _pkg_api_index not in exclude_patterns:
    exclude_patterns.append(_pkg_api_index)

# Register local sister inventories (offline-first); prune unreachable remote-only entries
for _sister in (
    "euclid",
    "elements",
    "hilbert",
    "klein",
    "poincare",
    "pasch",
    "hoenen",
    "proclus",
    "plato",
    "aristotle",
    "aquinas",
    "pappus",
):
    _inv = (_WORKSPACE_ROOT / _sister / "docs" / "objects.inv").resolve()
    if _inv.is_file():
        intersphinx_mapping[_sister] = (
            f"https://geometor.github.io/{_sister}",
            (str(_inv), None),
        )

intersphinx_mapping = {
    name: target
    for name, target in intersphinx_mapping.items()
    if isinstance(target, tuple) and len(target) == 2 and target[1] is not None
}
