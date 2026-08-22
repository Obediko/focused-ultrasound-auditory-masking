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
- Coordinates generic study callbacks without controlling ultrasound hardware.

Every study must provide its own approved stimulation parameters. This package
does not choose, recommend, validate, or transmit sonication settings.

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
