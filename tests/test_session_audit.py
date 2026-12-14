"""Public session-audit checks, using synthetic data and fake playback only."""
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

from fus_auditory_masking import MaskedSession, MaskingConfig, generate_mask


class FakePlayer:
    def __init__(self, *, stop_fails=False):
        self.events = []
        self.stop_fails = stop_fails
    def check_output(self, rate):
        self.events.append("check")
    def play(self, mask):
        self.events.append("play")
    def wait(self):
        self.events.append("wait")
    def stop(self):
        self.events.append("stop")
        if self.stop_fails:
            raise OSError("secondary audio stop failure")


class SessionAuditTests(unittest.TestCase):
    def setUp(self):
        self.cfg = MaskingConfig(
            stimulation_duration_s=0.2, pulse_repetition_frequency_hz=5,
            pulse_duration_ms=10, audio_carrier_hz=1000,
            sample_rate_hz=10000, random_seed=83,
            pre_mask_s=0.01, post_mask_s=0.01, headphones_calibrated=True)
        self.mask = generate_mask(self.cfg)

    @staticmethod
    def events(path):
        return [json.loads(s) for s in Path(path).read_text(encoding="utf-8").splitlines()]

    def test_successful_sham_audit_is_masked(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "logs" / "session.jsonl"
            r = MaskedSession(self.cfg, FakePlayer(), sleeper=lambda _: None).run(
                "sham", mask=self.mask, log_path=p)
            rows = self.events(p)
            self.assertEqual(rows[-1]["event"], "session_complete")
            self.assertEqual(rows[-1]["meaning"], "audio_workflow_only")
            self.assertEqual(r.audio_sha256, rows[-1]["audio_sha256"])
            self.assertTrue(all(x["condition"] == "masked" for x in rows))
            self.assertTrue(all(x["hardware_output_verified"] is False for x in rows))

    def test_callback_return_not_a_delivery_claim(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "audit.jsonl"
            calls = []
            MaskedSession(self.cfg, FakePlayer(), sleeper=lambda _: None).run(
                "active", active_callback=lambda: calls.append(1),
                mask=self.mask, log_path=p)
            self.assertEqual(calls, [1])
            rows = self.events(p)
            returned = [r for r in rows if r["event"] == "callback_returned"]
            self.assertEqual(len(returned), 1)
            self.assertFalse(returned[0]["delivery_verified"])

    def test_failed_callback_preserves_error_and_no_completion(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "audit.jsonl"
            def failing_callback():
                raise ValueError("primary callback error")
            player = FakePlayer(stop_fails=True)
            with self.assertRaisesRegex(ValueError, "primary callback error"):
                MaskedSession(self.cfg, player, sleeper=lambda _: None).run(
                    "active", active_callback=failing_callback,
                    mask=self.mask, log_path=p)
            events = [r["event"] for r in self.events(p)]
            self.assertIn("session_failed", events)
            self.assertNotIn("session_complete", events)
            self.assertIn("stop", player.events)

    def test_invalid_log_path_blocks_playback(self):
        with tempfile.TemporaryDirectory() as td:
            player = FakePlayer()
            with self.assertRaises(OSError):
                MaskedSession(self.cfg, player, sleeper=lambda _: None).run(
                    "sham", mask=self.mask, log_path=td)
            self.assertEqual(player.events, [])

    def test_without_logging_remains_compatible(self):
        player = FakePlayer()
        result = MaskedSession(self.cfg, player, sleeper=lambda _: None).run(
            "sham", mask=self.mask)
        self.assertEqual(result.condition, "sham")
        self.assertEqual(player.events, ["check", "play", "wait"])


if __name__ == "__main__":
    unittest.main()
