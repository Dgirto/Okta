"""Prueba de conexión estándar del conector okta.

Firma estándar Ruvic: def test_connection() -> tuple[bool, str]
- Lee la configuración EXCLUSIVAMENTE de las env vars RUVIC_OKTA_*.
- Nunca lanza excepciones; retorna (ok, mensaje).

Ejecutable también como script para pruebas locales:
    python test_connection.py
"""

from __future__ import annotations


def test_connection() -> tuple[bool, str]:
    """Conecta al tenant de Okta y lista un usuario usando las env vars
    RUVIC_OKTA_*."""
    try:
        from ruvic_okta_connector import (
            OktaAuthError,
            OktaClient,
            OktaDataError,
            OktaNetworkError,
        )
    except ImportError:
        return (
            False,
            (
                "La librería ruvic-okta-connector no está instalada. "
                "Instala con: pip install git+https://github.com/Dgirto/"
                "Okta.git#subdirectory=lib"
            ),
        )

    try:
        client = OktaClient()  # valida que existan las env vars
    except ValueError as exc:
        return False, str(exc)

    try:
        client.ping()
    except OktaAuthError as exc:
        return False, f"Autenticación fallida: {exc}"
    except OktaNetworkError as exc:
        return False, f"Error de red: {exc}"
    except OktaDataError as exc:
        return False, f"Error de datos: {exc}"
    except Exception as exc:  # noqa: BLE001 - red de seguridad: jamás propagar
        return False, f"Error inesperado: {exc}"

    return (
        True,
        f"Conexión exitosa a Okta ({client.config.base_url})",
    )


if __name__ == "__main__":
    ok, message = test_connection()
    print(f"{'OK' if ok else 'FALLO'}: {message}")
    raise SystemExit(0 if ok else 1)
