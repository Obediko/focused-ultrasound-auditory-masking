"""Generic active and sham orchestration without hardware interfaces."""

from dataclasses import dataclass
import time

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
    """Coordinate an approved caller-supplied action with matched masking."""

    def __init__(self, config, player, sleeper=None):
        self.config = config.validate()
        self.player = player
        self.sleeper = sleeper or time.sleep

    def run(self, condition, active_callback=None, mask=None):
        if condition not in ("active", "sham"):
            raise ValueError("The session condition must be active or sham.")
        if not self.config.headphones_calibrated:
            raise ValueError("Headphone output must be calibrated and approved.")
        if condition == "active" and not callable(active_callback):
            raise ValueError("Active sessions require an approved caller-supplied callback.")

        mask = mask or generate_mask(self.config)
        if mask.config != self.config:
            raise ValueError("The masking waveform does not match this session configuration.")

        self.player.check_output(mask.sample_rate_hz)
        self.player.play(mask)
        try:
            if self.config.pre_mask_s:
                self.sleeper(self.config.pre_mask_s)
            if condition == "active":
                active_callback()
            else:
                self.sleeper(self.config.stimulation_duration_s)
            self.player.wait()
        except BaseException:
            self.player.stop()
            raise

        return SessionResult(condition, mask.audio_sha256, self.config.expected_pulses)
