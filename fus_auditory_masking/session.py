"""Generic active and sham orchestration without hardware interfaces."""

from dataclasses import dataclass
import time

from .audit import record_event
from .citation import SOFTWARE_CITATION, SOFTWARE_DOI
from .masking import generate_mask


@dataclass(frozen=True)
class SessionResult:
    condition: str
    audio_sha256: str
    expected_pulses: int

    def to_dict(self, reveal_condition=False):
        return {
            "condition": self.condition if reveal_condition else "masked",
            "audio_sha256": self.audio_sha256,
            "expected_pulses": self.expected_pulses,
            "software_doi": SOFTWARE_DOI,
            "software_citation": SOFTWARE_CITATION,
        }


class MaskedSession:
    """Coordinate a caller-supplied action; never validate ultrasound delivery."""

    def __init__(self, config, player, sleeper=None):
        self.config = config.validate()
        self.player = player
        self.sleeper = sleeper or time.sleep

    def run(self, condition, active_callback=None, mask=None, *, log_path=None):
        """Optionally save timestamped JSONL events without disclosing condition.

        The callback returning only confirms software control returned, not that
        an ultrasound sequence executed or delivered its intended exposure.
        """
        if condition not in ("active", "sham"):
            raise ValueError("The session condition must be active or sham.")
        if not self.config.headphones_calibrated:
            raise ValueError("Headphone output must be calibrated and approved.")
        if condition == "active" and not callable(active_callback):
            raise ValueError("Active sessions require an approved caller-supplied callback.")

        mask = mask if mask is not None else generate_mask(self.config)
        if mask.config != self.config:
            raise ValueError("The masking waveform does not match this session configuration.")

        def log(event, **details):
            return record_event(log_path, event, audio_sha256=mask.audio_sha256,
                                expected_audio_pulses=self.config.expected_pulses, **details)

        # Log before playback: an unusable audit location must not silently
        # produce an unaudited session when the caller explicitly requested logging.
        log("session_started")
        playback_started = False
        try:
            self.player.check_output(mask.sample_rate_hz)
            log("audio_output_checked")
            self.player.play(mask)
            playback_started = True
            log("mask_started")

            if self.config.pre_mask_s:
                self.sleeper(self.config.pre_mask_s)
            log("stimulation_window_started")
            if condition == "active":
                log("callback_dispatched")
                active_callback()
                log("callback_returned", delivery_verified=False)
            else:
                self.sleeper(self.config.stimulation_duration_s)
                log("stimulation_window_elapsed", delivery_verified=False)

            self.player.wait()
            log("mask_playback_finished")
        except BaseException as exc:
            # Preserve the original failure even if audit writing or stop fails.
            try:
                log("session_failed", error_type=type(exc).__name__)
            except BaseException:
                pass
            if playback_started:
                try:
                    self.player.stop()
                except BaseException:
                    pass
            raise

        log("session_complete", meaning="audio_workflow_only", delivery_verified=False)
        return SessionResult(condition, mask.audio_sha256, self.config.expected_pulses)
