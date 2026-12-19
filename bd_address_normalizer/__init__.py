# SPDX-License-Identifier: MIT
"""bd-address-normalizer: Bangladesh delivery-address readiness checks."""

from .core import (
    AddressResult,
    analyze_address,
    analyze_batch,
    batch_csv,
    normalize_phone,
    summarize,
)
from .data import DISTRICTS, DIVISIONS

__version__ = "0.1.0"
__author__ = "Abu Samet Ibna Haque"

__all__ = [
    "AddressResult",
    "analyze_address",
    "analyze_batch",
    "batch_csv",
    "normalize_phone",
    "summarize",
    "DISTRICTS",
    "DIVISIONS",
    "__version__",
]
