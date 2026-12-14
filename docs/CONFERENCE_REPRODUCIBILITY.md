# Conference and reviewer reproducibility guide

## What the repository demonstrates

**Protocol-Independent Auditory Masking for Focused Ultrasound Research** is a research-only Python package for reproducible, pulse-timed headphone masking. It accepts researcher-defined timing; creates a deterministic stereo WAV; stores its configuration and SHA-256 integrity record; and provides hardware-agnostic active/sham callbacks.

It is **not** an ultrasound generator controller, a device-safety interlock, a dose monitor, or evidence that masking successfully blinds participants.

**Citable published version:** 1.0.0, Zenodo DOI [10.5281/zenodo.22059865](https://doi.org/10.5281/zenodo.22059865). The DOI identifies the deposited software record, not necessarily every later commit on GitHub `main`. Cite the exact version or commit used.

## Reproduce the synthetic demonstration

Use Python 3.10 or later in a fresh virtual environment. From the repository root:

```bash
python -m pip install .
python examples/conference_demo.py --out demo-output
python -m unittest discover -s tests -v
```

The example intentionally uses **synthetic, non-study timing values**, requires no hardware, and performs no headphone playback. It generates `demo-output/synthetic_mask.wav` and `demo-output/synthetic_mask.json`, repeats waveform generation with the same seed, verifies that the samples match, and validates the exported WAV against its metadata.

The demonstration does **not** imply that its parameters are safe, approved, or appropriate for a participant experiment. The `headphones_calibrated=False` setting intentionally prevents using the example as a ready-to-run experiment.

## Key methodological distinctions

| Observation | Supported interpretation | Unsupported interpretation |
| --- | --- | --- |
| Same configuration and seed reproduce matching PCM16 audio | Deterministic waveform generation in this environment | Guaranteed equivalent acoustic output from different headphones |
| WAV and sidecar hash agree | Stored file bytes match the recorded integrity digest | Headphone SPL is calibrated |
| Generic active callback returns | Caller-provided function returned | Ultrasound emission or delivered exposure was verified |
| Mask playback reaches its end | Audio playback ended | Ultrasound sequence completed successfully |
| A backend reports disconnection | Software received a driver acknowledgement | Acoustic output was independently measured as stopped |
| Python process exits | Software process terminated | Physical equipment is necessarily in a safe state |

`expected_pulses` is calculated from supplied timing values; it is **not** a measurement of delivered ultrasound pulses.

## Relationship to the separate IGT laboratory wrapper

The [IGT FUS Auditory Masking Wrapper](https://github.com/Obediko/igt-fus-auditory-wrapper) integrates headphone masking with an already-configured local FUS installation, via a separate Python environment and local adapter. Its deployment-specific code is deliberately **not bundled** into this public protocol-independent package. The public package cannot reproduce the laboratory hardware lifecycle.

The laboratory operator reported **19/19 simulated wrapper tests passing on October 12, 2026**, after locally installing shutdown and session-audit patches. These are historical local test reports; the patched lab-computer source has not been verified as synchronized to the wrapper GitHub repository. They are **not** tests of this public package and are not validation of physical ultrasound emission or emergency-stop behavior.

## Validation needed before a participant study

Independent laboratory work must establish playback-device selection, headphone sound pressure, transducer-related audible cues, successful active/sham blinding, approved equipment shutdown/recovery, and objective ultrasound delivery evidence. None is claimed by this conference demonstration.

## Licensing and attribution

Consult `LICENSE`, `CITATION.cff`, and `THIRD_PARTY_NOTICES.md`. This public package excludes manufacturer libraries, proprietary calibration/conversion data, participant records, and unpublished device settings. Do not equate this repository with a validated medical device.

## What to report at a conference

Report the specific Git commit or archived release, Python and NumPy/SciPy versions, deterministic seed and mask integrity digest, validation protocol for audio output, and any actual blinding/perceptibility results. Avoid asserting successful blinding, verified ultrasound dose, or equipment safety unless separately measured.
