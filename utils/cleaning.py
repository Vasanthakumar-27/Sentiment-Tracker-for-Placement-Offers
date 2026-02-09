"""Compatibility wrapper for the legacy ``utils.cleaning`` import path.

This module bridges the previous ``utils.cleaning`` location to the new
implementation that lives in ``clean/cleaning.py``. Importing and re-exporting
the helpers here allows existing code to keep working without changes.
"""

from __future__ import annotations

import importlib.util
import types
from pathlib import Path


def _load_clean_module() -> types.ModuleType:
	"""Load ``clean/cleaning.py`` as a module object."""

	module_path = Path(__file__).resolve().parent.parent / "clean" / "cleaning.py"
	if not module_path.exists():
		raise ImportError(
			"Expected cleaning module at 'clean/cleaning.py' but the file was not found."
		)

	spec = importlib.util.spec_from_file_location("placement.clean.cleaning", module_path)
	if spec is None or spec.loader is None:
		raise ImportError("Unable to create an import specification for clean.cleaning")

	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


_clean_module = _load_clean_module()

# Re-export the public helpers expected by callers of utils.cleaning
load_dataset = _clean_module.load_dataset
clean_dataframe = _clean_module.clean_dataframe
process_and_save = _clean_module.process_and_save

__all__ = ["load_dataset", "clean_dataframe", "process_and_save"]