from __future__ import annotations

import hashlib
import json
from typing import Any, Dict


def _canonicalize(value: Any) -> Any:
	"""Normalize values to ensure deterministic hashing."""
	if isinstance(value, str):
		return value.strip().lower()
	return value


def generate_record_id(project_name: str, registry: str, vintage: int, quantity: int) -> str:
	"""Generate a deterministic ID from the required fields.

	We purposefully exclude optional fields (e.g., serial_number) to keep the
	business ID tied to the canonical identity of the credit lot as per spec.
	"""
	payload: Dict[str, Any] = {
		"project_name": _canonicalize(project_name),
		"registry": _canonicalize(registry),
		"vintage": int(vintage),
		"quantity": int(quantity),
	}
	canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
	digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
	# Keep reasonably short but collision-resistant id
	return f"rec_{digest[:32]}"



