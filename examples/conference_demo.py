"""Hardware-free, synthetic reproducibility demonstration for conference reviewers.

Run from the repository root:
    python examples/conference_demo.py --out demo-output

No device connections, ultrasound control, or headphone playback occurs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from fus_auditory_masking import MaskingConfig, generate_mask, load_mask, save_mask


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("demo-output"))
    args = parser.parse_args()

    # Synthetic test values only. NOT a human-study stimulation protocol.
    config = MaskingConfig(
        stimulation_duration_s=0.75,
        pulse_repetition_frequency_hz=8.0,
        pulse_duration_ms=12.0,
        audio_carrier_hz=1200.0,
        sample_rate_hz=12000,
        random_seed=47,
        pre_mask_s=0.1,
        post_mask_s=0.1,
        headphones_calibrated=False,
    )
    first = generate_mask(config)
    repeated = generate_mask(config)
    np.testing.assert_array_equal(first.pcm16, repeated.pcm16)
    wav, metadata = save_mask(first, args.out / "synthetic_mask.wav")
    recovered = load_mask(wav)
    if recovered.audio_sha256 != first.audio_sha256:
        raise RuntimeError("Export/import integrity check failed")
    summary = {
        "hardware_or_headphones_used": False,
        "waveform_deterministic": True,
        "wav_sha256": first.audio_sha256,
        "metadata_file": str(metadata),
        "wav_file": str(wav),
        "expected_audio_gate_pulses": config.expected_pulses,
        "sample_rate_hz": config.sample_rate_hz,
        "total_samples": len(first.audio),
        "study_dose_verified": False,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
