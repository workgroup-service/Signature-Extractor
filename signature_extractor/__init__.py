# @author Cursor
"""Signature extraction library (MIT)."""

from .core import ExtractionOptions, extract_signature_image, extract_signature_to_output, save_signature_image

__all__ = [
    "ExtractionOptions",
    "extract_signature_image",
    "extract_signature_to_output",
    "save_signature_image",
]

__license__ = "MIT"
