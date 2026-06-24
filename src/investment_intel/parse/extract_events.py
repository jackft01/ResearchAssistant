"""Event extraction entry points.

External LLM-backed extraction lands here in a later milestone. For milestone 1,
this module only normalizes already-structured fixture payloads.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List

from investment_intel.parse.schemas import ExtractedEvent


def events_from_payloads(payloads: Iterable[Dict[str, Any]]) -> List[ExtractedEvent]:
    return [ExtractedEvent.from_dict(payload) for payload in payloads]
