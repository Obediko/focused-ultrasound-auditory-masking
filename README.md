# Protocol-independent auditory masking for focused ultrasound research

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22059865.svg)](https://doi.org/10.5281/zenodo.22059865)

Research-only Python software for reproducible auditory masking during
focused-ultrasound experiments. This public edition contains no unpublished
study targets, stimulation presets, device identifiers, hardware drivers,
calibration curves, conversion files, or institution-specific workflows.

**Authors:** Apochi Obed and Nikolai Axmacher, Ruhr University Bochum, Germany.

## What the software does

- Generates reproducible stereo masking audio from researcher-supplied timing.
- Supports matched active and sham audio without disclosing any study protocol.
- Validates pulse timing, headphone readiness, and digital audio limits.
- Saves waveform integrity information and citation metadata.
- Optionally saves masked-condition, timestamped JSONL session-event logs, with separate callback-return, playback-finished and failure events.
- Coordinates generic study callbacks without controlling ultrasound hardware.

Every study must provide its own approved stimulation parameters. This package
does not choose, recommend, validate, or transmit sonication settings.

## Relationship to the IGT auditory wrapper

The public package and the [IGT FUS Auditory Masking Wrapper](https://github.com/Obediko/igt-fus-auditory-wrapper) are **separate research-software projects**, not two interchangeable hardware-control implementations.

- **This repository** provides protocol-independent, reproducible auditory-mask generation and generic callbacks. It does not contain a device driver, stimulation sequence, site-specific hook, or emergency-stop control.
- **The IGT wrapper** is a separate operator-facing integration around an existing, locally approved FUS Driving System. Its source repository documents headphone/device checks, deterministic mask generation and WAV verification, sham and guarded active workflows, session logging, and the separation between auditory playback and the manufacturer's equipment configuration.
- **The laboratory installation** retains responsibility for generator connections, transducer configuration, acoustic delivery, sequence execution, and the physical emergency-stop procedure. Neither repository independently verifies delivered ultrasound exposure.

### Operational lessons from the wrapper

The wrapper work has clarified several requirements relevant to reproducible auditory masking:

1. **Freeze the audio, not the ultrasound settings.** Generate a deterministic masking waveform, preserve its configuration and SHA-256 integrity record, and use matched audio across conditions when the approved protocol requires it.
2. **Distinguish acoustic masking from sonication.** Audio-envelope or headphone-ramp settings do not modify an ultrasound pulse or the driving system's ultrasound ramp.
3. **Keep the local integration boundary explicit.** Device identifiers, generator/transducer configuration, calibration data, pressure/focus settings, and proprietary manufacturer libraries belong in the site-local equipment environment, not this public package.
4. **Separate software events in the audit trail.** A stimulation function returning, audio playback finishing, a driver reporting disconnection, and a backend process exiting are different events. None alone demonstrates that the prescribed ultrasound dose was delivered.
5. **Preserve uncertainty and errors.** An interrupted sequence, shutdown exception, or unresponsive backend must not be recorded as verified ultrasound completion. A physical emergency stop must follow the laboratory's approved hardware procedure, not a purported software stop.

### Wrapper validation status and limitations

In an October 12, 2026 laboratory-computer test session, the wrapper operator reported **19 of 19 Python tests passing** after local changes to shutdown-response handling, worker-process lifecycle checks, and session-outcome logging. These were **offline software tests using simulated behavior**; they were not evidence of successful native-SDK teardown, emergency-stop reporting, or physical ultrasound-output verification.

Those local changes were **not confirmed to be committed to the wrapper's GitHub repository** at the time of this documentation update. Consequently, the public wrapper source may not reproduce that local test result. The public package does **not** include the wrapper's process-control code, and its own test results must be evaluated separately.

Before use with participants, the responsible research and equipment teams must independently verify audio levels, the approved active/sham workflow, equipment shutdown and recovery, and delivered-exposure reporting. No software exit code or successful masking test is a substitute for hardware verification.

## Session event logging

The public package now supports optional [session JSONL audit logs](docs/SESSION_AUDIT.md) using `MaskedSession.run(..., log_path="local-logs/session.jsonl")`. Log records include audio integrity hashes, timestamps and non-identifying workflow events. A callback returning is **not** a measurement of ultrasound delivery, and `session_complete` describes only the audio workflow. The sound-generation implementation and saved WAV format are unchanged. This improvement is based on lessons from the local IGT wrapper, not a transfer of its site-specific integration files.

## Conference reproducibility materials

For reviewers and conference participants, see the [hardware-free reproduction guide](docs/CONFERENCE_REPRODUCIBILITY.md) and [synthetic demonstration](examples/conference_demo.py). The demo checks waveform determinism and WAV integrity without operating a transducer or headphones. GitHub Actions runs the package unit tests and demo across supported Python versions.

**Version distinction:** the published Zenodo citation refers to version 1.0.0. Later GitHub documentation and demonstration changes should be cited by their commit SHA unless separately archived as a new release. The latest laboratory IGT wrapper patches have not been independently retrieved from the lab computer and are not represented as incorporated into this package.

## Installation

```bash
python -m pip install .
```

Optional headphone playback support:

```bash
python -m pip install '.[audio]'
```

## Usage

```python
from fus_auditory_masking import MaskingConfig, generate_mask

config = MaskingConfig(
    stimulation_duration_s=approved_duration,
    pulse_repetition_frequency_hz=approved_frequency,
    pulse_duration_ms=approved_pulse_width,
    audio_carrier_hz=approved_audible_frequency,
    sample_rate_hz=approved_sample_rate,
    random_seed=study_seed,
)

mask = generate_mask(config)
```

Variables in this example intentionally have no numerical values. Researchers
must determine all protocol settings through their own approved procedures.

## Safety and scope

This package cannot energize a transducer. Active-condition callbacks are
supplied and controlled by the host application. Headphone sound pressure,
participant suitability, exposure limits, hardware calibration, and ethics
approval remain the responsibility of the research team.

## Preferred citation

> Apochi, O., & Axmacher, N. (2026). *Protocol-Independent Auditory Masking for
> Focused Ultrasound Research* (Version 1.0.0) [Computer software]. Zenodo.
> https://doi.org/10.5281/zenodo.22059865

Machine-readable citation metadata is available in [`CITATION.cff`](CITATION.cff).

## Upstream research context

This implementation acknowledges the separate auditory-masking work of Hira
Musarrat and Benjamin Kop:

> Musarrat, H., & Kop, B. (2026). *Auditory Mask Generator: NeuroFUS Edition*
> [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.20681923

Third-party source code, device interfaces, proprietary conversion files, and
study-specific configurations are not included in this public repository. See
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Testing

```bash
python -m unittest discover -s tests -v
```

## License

Research and educational use only. See [`LICENSE`](LICENSE).
