"""Explicit, protocol-independent auditory masking configuration."""

from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class MaskingConfig:
    """Require the researcher to supply every study-specific timing value."""

    stimulation_duration_s: float
    pulse_repetition_frequency_hz: float
    pulse_duration_ms: float
    audio_carrier_hz: float
    sample_rate_hz: int
    random_seed: int
    pre_mask_s: float = 0.0
    post_mask_s: float = 0.0
    matching_gain: float = 0.4
    background_gain: float = 0.3
    master_gain: float = 0.8
    headphones_calibrated: bool = False

    @property
    def pulse_repetition_interval_ms(self):
        return 1000.0 / self.pulse_repetition_frequency_hz

    @property
    def duty_cycle(self):
        return self.pulse_duration_ms / self.pulse_repetition_interval_ms

    @property
    def total_duration_s(self):
        return self.pre_mask_s + self.stimulation_duration_s + self.post_mask_s

    @property
    def expected_pulses(self):
        return int(round(self.stimulation_duration_s * self.pulse_repetition_frequency_hz))

    def validate(self):
        values = {
            "stimulation duration": self.stimulation_duration_s,
            "pulse repetition frequency": self.pulse_repetition_frequency_hz,
            "pulse duration": self.pulse_duration_ms,
            "audible carrier frequency": self.audio_carrier_hz,
        }
        for label, value in values.items():
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"The {label} must be finite and positive.")
        if not isinstance(self.sample_rate_hz, int) or self.sample_rate_hz < 8000:
            raise ValueError("The sample rate must be an integer of at least 8000 Hz.")
        if self.audio_carrier_hz >= self.sample_rate_hz / 2:
            raise ValueError("The audible carrier must remain below the Nyquist frequency.")
        if self.pulse_duration_ms > self.pulse_repetition_interval_ms:
            raise ValueError("Pulse duration cannot exceed the pulse repetition interval.")
        if self.pre_mask_s < 0 or self.post_mask_s < 0:
            raise ValueError("Masking margins cannot be negative.")
        for gain in (self.matching_gain, self.background_gain, self.master_gain):
            if not math.isfinite(gain) or not 0 <= gain <= 1:
                raise ValueError("All digital gains must be between zero and one.")
        if not isinstance(self.random_seed, int) or not 0 <= self.random_seed < 2**32:
            raise ValueError("The random seed must fit an unsigned 32-bit integer.")
        return self

    def to_dict(self):
        return asdict(self)
