"""Conector Ruvic de gestión de identidades y accesos para Okta."""

from .client import OktaClient
from .config import ENV_PREFIX, OktaConfig
from .exceptions import (
    OktaAuthError,
    OktaConnectorError,
    OktaDataError,
    OktaNetworkError,
)
from .logging_utils import setup_logging

__all__ = [
    "ENV_PREFIX",
    "OktaAuthError",
    "OktaClient",
    "OktaConfig",
    "OktaConnectorError",
    "OktaDataError",
    "OktaNetworkError",
    "setup_logging",
]

__version__ = "1.0.0"
