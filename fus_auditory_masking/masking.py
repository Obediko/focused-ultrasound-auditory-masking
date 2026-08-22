"""Reproducible stereo masking audio without study-specific presets."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from .citation import SOFTWARE_AUTHORS, SOFTWARE_CITATION, SOFTWARE_DOI, SOFTWARE_TITLE
from .config import MaskingConfig


@dataclass(frozen=True)
class GeneratedMask:
    audio: np.ndarray
    sample_rate_hz: int
    config: MaskingConfig

    @property
    def pcm16(self):
        return np.rint(np.clip(self.audio, -1.0, 1.0) * 32767).astype(np.int16)

    @property
    def audio_sha256(self):
        return hashlib.sha256(self.pcm16.tobytes()).hexdigest()

    def metadata(self):
        return {
            "software_title": SOFTWARE_TITLE,
            "software_authors": list(SOFTWARE_AUTHORS),
            "software_doi": SOFTWARE_DOI,
            "software_citation": SOFTWARE_CITATION,
            "sample_rate_hz": self.sample_rate_hz,
            "channels": 2,
            "samples": len(self.audio),
            "audio_sha256": self.audio_sha256,
            "expected_pulses": self.config.expected_pulses,
            "config": self.config.to_dict(),
        }


def generate_mask(config):
    """Generate reproducible audio for researcher-supplied pulse timing."""

    config = config.validate()
    samples = round(config.total_duration_s * config.sample_rate_hz)
    time_s = np.arange(samples) / config.sample_rate_hz
    active_time_s = time_s - config.pre_mask_s
    active_window = (active_time_s >= 0) & (
        active_time_s < config.stimulation_duration_s
    )
    phase = np.mod(active_time_s, 1 / config.pulse_repetition_frequency_hz)
    pulse_gate = active_window & (phase < config.pulse_duration_ms / 1000)
    carrier = np.sin(2 * np.pi * config.audio_carrier_hz * time_s)
    matching = config.matching_gain * pulse_gate * carrier
    generator = np.random.default_rng(config.random_seed)
    background = config.background_gain * generator.normal(0, 0.15, size=samples)
    mono = np.clip(config.master_gain * (matching + background), -1, 1)
    stereo = np.column_stack((mono, mono)).astype(np.float32)
    if not np.isfinite(stereo).all() or not np.any(stereo):
        raise ValueError("Generated masking audio must be finite and non-silent.")
    return GeneratedMask(stereo, config.sample_rate_hz, config)


def save_mask(mask, destination):
    """Write a WAV file and integrity-checked JSON metadata."""

    wav_path = Path(destination).with_suffix(".wav")
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(wav_path), mask.sample_rate_hz, mask.pcm16)
    metadata_path = wav_path.with_suffix(".json")
    metadata_path.write_text(json.dumps(mask.metadata(), indent=2) + "\n", encoding="utf-8")
    return wav_path, metadata_path


def load_mask(source):
    """Verify a previously exported waveform against its metadata."""

    wav_path = Path(source)
    metadata = json.loads(wav_path.with_suffix(".json").read_text(encoding="utf-8"))
    sample_rate, audio = wavfile.read(str(wav_path))
    if audio.dtype != np.int16:
        raise ValueError("The masking waveform must contain signed 16-bit audio.")
    actual_hash = hashlib.sha256(np.ascontiguousarray(audio).tobytes()).hexdigest()
    if actual_hash != metadata.get("audio_sha256"):
        raise ValueError("The masking waveform failed SHA-256 verification.")
    if sample_rate != metadata.get("sample_rate_hz"):
        raise ValueError("The masking sample rate does not match its metadata.")
    config = MaskingConfig(**metadata["config"]).validate()
    return GeneratedMask(audio.astype(np.float32) / 32767, sample_rate, config)
