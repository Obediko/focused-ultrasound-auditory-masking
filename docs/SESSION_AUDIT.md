# Session audit logs (public, hardware-independent package)

This package now supports optional **append-only JSON Lines event logging** via
`MaskedSession.run(..., log_path=...)`. Its purpose is to record masking
workflow events without recording participant names, local equipment identifiers,
or active/sham allocation.

```python
from pathlib import Path
from fus_auditory_masking import MaskedSession

# Assumes an already-validated config and a caller-provided playback adapter.
session = MaskedSession(config, player)
result = session.run("sham", mask=frozen_mask,
                     log_path=Path("local-logs/session.jsonl"))
```

The example is illustrative: `player`, `config` and `frozen_mask`
must be supplied by the caller. The package does not provide a manufacturer
hardware interface or an approved headphone-calibration procedure.

Every event includes a UTC timestamp, monotonic clock reading, event name,
masked condition, SHA-256 digest of the *generated audio PCM16 samples*,
expected **audio** pulse count, and `hardware_output_verified=false`.
Events include: `session_started`, `audio_output_checked`,
`mask_started`, `stimulation_window_started`, `callback_dispatched`,
`callback_returned` (when applicable), `stimulation_window_elapsed`
(sham), `mask_playback_finished`, `session_failed` and
`session_complete` (audio workflow only).

A returned callback, successful log entry, or completed playback does **not**
establish that ultrasound was emitted, that its dose matched the protocol,
or that a physical device has disconnected. The public package intentionally
does not represent any of these as independently verified.

If a log path is explicitly requested and the first write fails, the session
stops before playback. Later audit failures propagate unless a primary
execution error has already occurred, in which case that original error is
preserved. The log may be incomplete on abrupt process termination or power
loss; it is not a tamper-proof clinical record.

**No sound-generation code, carrier frequency, gains, pulse timing, or
manufacturer driver is changed by the audit addition.**

## Version provenance

This is a post-1.0.0 GitHub enhancement. The earlier published Zenodo
version 1.0.0 DOI is retained for historical citation, but does not imply
that this feature is already part of that deposited archive. Cite a specific
commit or issue a new release for conference reproducibility.

The laboratory wrapper's local 19-test patch is not synchronized to public
GitHub; this feature is a hardware-independent adaptation of its event-logging
approach, **not** a byte-identical copy of those local patches.
