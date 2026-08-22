"""Protocol-independent auditory masking for research applications."""

from .citation import (
    SOFTWARE_AUTHORS,
    SOFTWARE_CITATION,
    SOFTWARE_DOI,
    SOFTWARE_DOI_URL,
    SOFTWARE_TITLE,
)
from .config import MaskingConfig
from .masking import GeneratedMask, generate_mask, load_mask, save_mask
from .session import MaskedSession, SessionResult

__all__ = [
    "GeneratedMask",
    "MaskedSession",
    "MaskingConfig",
    "SOFTWARE_AUTHORS",
    "SOFTWARE_CITATION",
    "SOFTWARE_DOI",
    "SOFTWARE_DOI_URL",
    "SOFTWARE_TITLE",
    "SessionResult",
    "generate_mask",
    "load_mask",
    "save_mask",
]
