"""Append-only, hardware-independent masking-session audit events.

Records workflow events, never physical ultrasound exposure or confirmation.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import time


def record_event(log_path, event, *, audio_sha256=None, expected_audio_pulses=None,
                 error_type=None, **details):
    """Append one JSONL record; omit condition allocations and personal identifiers."""
    if log_path is None:
        return None
    row = {
        "event": str(event),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "monotonic_s": time.perf_counter(),
        "condition": "masked",
        "hardware_output_verified": False,
    }
    if audio_sha256 is not None:
        row["audio_sha256"] = audio_sha256
    if expected_audio_pulses is not None:
        row["expected_audio_pulses"] = expected_audio_pulses
    if error_type is not None:
        row["error_type"] = error_type
    row.update(details)
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
    return row
