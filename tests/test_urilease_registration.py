"""Verify `lease://` (`urilease`) capability pack registration in urisys."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from urisys.defaults import DEFAULT_PACKAGES
from urisys.markpact.platform_export import _SCHEME_ADAPTERS


def _load_pack_registry():
    path = Path(__file__).resolve().parents[1] / "scripts" / "pack_registry.py"
    spec = importlib.util.spec_from_file_location("urisys_pack_registry", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_urilease_scheme_and_adapter_mappings():
    assert DEFAULT_PACKAGES["lease"] == "urilease"
    assert _SCHEME_ADAPTERS["lease"] == "urilease"


def test_urilease_pack_registry_entry():
    reg = _load_pack_registry()
    specs = reg.pack_specs()
    assert "urilease" in specs
    assert "urilease" in reg.SIBLING_ONLY
    assert specs["urilease"].repo.name == "urilease"
