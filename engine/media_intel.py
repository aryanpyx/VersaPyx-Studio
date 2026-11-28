"""Import bridge for engine/media-intelligence/ directory."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_mod_path = Path(__file__).resolve().parent / "media-intelligence" / "indexer.py"
_spec = importlib.util.spec_from_file_location("engine_media_intelligence_indexer", _mod_path)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

classify_raw_footage_groups = _mod.classify_raw_footage_groups
extract_device_and_timestamp = _mod.extract_device_and_timestamp
sync_multicam_by_audio = _mod.sync_multicam_by_audio
SearchableMediaIndex = _mod.SearchableMediaIndex
