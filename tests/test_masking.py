"""Hardware-free checks using synthetic, non-study timing values."""

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from fus_auditory_masking import (
    MaskedSession,
    MaskingConfig,
    SOFTWARE_AUTHORS,
    SOFTWARE_CITATION,
    SOFTWARE_DOI,
    generate_mask,
    load_mask,
    save_mask,
)


class DummyPlayer:
    def __init__(self):
        self.events = []

    def check_output(self, sample_rate_hz):
        self.events.append(("check", sample_rate_hz))

    def play(self, mask):
        self.events.append(("play", mask.audio_sha256))

    def wait(self):
        self.events.append(("wait", None))

    def stop(self):
        self.events.append(("stop", None))


class PublicMaskingTests(unittest.TestCase):
    def setUp(self):
        self.config = MaskingConfig(
            stimulation_duration_s=0.75,
            pulse_repetition_frequency_hz=8.0,
            pulse_duration_ms=12.0,
            audio_carrier_hz=1200.0,
            sample_rate_hz=12000,
            random_seed=47,
            pre_mask_s=0.1,
            post_mask_s=0.1,
            headphones_calibrated=True,
        )

    def test_configuration_requires_explicit_study_parameters(self):
        with self.assertRaises(TypeError):
            MaskingConfig()

    def test_same_seed_produces_identical_audio(self):
        first = generate_mask(self.config)
        second = generate_mask(self.config)
        np.testing.assert_array_equal(first.audio, second.audio)

    def test_changed_seed_changes_audio(self):
        first = generate_mask(self.config)
        second = generate_mask(replace(self.config, random_seed=48))
        self.assertNotEqual(first.audio_sha256, second.audio_sha256)

    def test_audio_is_stereo_finite_and_bounded(self):
        audio = generate_mask(self.config).audio
        self.assertEqual(audio.shape[1], 2)
        self.assertTrue(np.isfinite(audio).all())
        self.assertLessEqual(float(np.max(np.abs(audio))), 1.0)

    def test_invalid_pulse_duration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "repetition interval"):
            replace(self.config, pulse_duration_ms=140).validate()

    def test_invalid_audio_carrier_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Nyquist"):
            replace(self.config, audio_carrier_hz=6000).validate()

    def test_export_contains_authorship_and_citation(self):
        with tempfile.TemporaryDirectory() as directory:
            wav, metadata_path = save_mask(generate_mask(self.config), Path(directory) / "mask")
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            self.assertEqual(metadata["software_authors"], list(SOFTWARE_AUTHORS))
            self.assertEqual(metadata["software_doi"], SOFTWARE_DOI)
            self.assertEqual(metadata["software_citation"], SOFTWARE_CITATION)
            self.assertEqual(load_mask(wav).audio_sha256, metadata["audio_sha256"])

    def test_tampered_audio_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            wav, _ = save_mask(generate_mask(self.config), Path(directory) / "mask")
            content = bytearray(wav.read_bytes())
            content[-2] ^= 1
            wav.write_bytes(content)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_mask(wav)

    def test_active_session_invokes_only_supplied_callback(self):
        player = DummyPlayer()
        calls = []
        result = MaskedSession(self.config, player, sleeper=lambda _: None).run(
            "active", active_callback=lambda: calls.append("called")
        )
        self.assertEqual(calls, ["called"])
        self.assertEqual(result.to_dict()["condition"], "masked")

    def test_sham_never_invokes_active_callback(self):
        calls = []
        result = MaskedSession(self.config, DummyPlayer(), sleeper=lambda _: None).run(
            "sham", active_callback=lambda: calls.append("called")
        )
        self.assertEqual(calls, [])
        self.assertEqual(result.to_dict(reveal_condition=True)["condition"], "sham")

    def test_uncalibrated_headphones_fail_closed(self):
        config = replace(self.config, headphones_calibrated=False)
        with self.assertRaisesRegex(ValueError, "calibrated"):
            MaskedSession(config, DummyPlayer()).run("sham")

    def test_callback_failure_stops_audio(self):
        player = DummyPlayer()

        def fail():
            raise RuntimeError("Synthetic callback failure")

        with self.assertRaisesRegex(RuntimeError, "callback failure"):
            MaskedSession(self.config, player, sleeper=lambda _: None).run(
                "active", active_callback=fail
            )
        self.assertEqual(player.events[-1][0], "stop")


if __name__ == "__main__":
    unittest.main(verbosity=2)
