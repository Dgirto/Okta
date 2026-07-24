"""Excepciones propias del conector Okta.

Separan los tres tipos de fallo que el usuario debe distinguir:
autenticación, red/servidor y datos. Nunca exponemos excepciones
crípticas del cliente HTTP subyacente.
"""


class OktaConnectorError(Exception):
    """Error base del conector."""


class OktaAuthError(OktaConnectorError):
    """API Token inválido o permisos insuficientes."""


class OktaNetworkError(OktaConnectorError):
    """No se pudo alcanzar el tenant de Okta (red/timeout)."""


class OktaDataError(OktaConnectorError):
    """La operación es válida pero el usuario/acción es inválido."""
