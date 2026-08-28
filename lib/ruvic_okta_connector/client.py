"""Cliente de gestión de identidades y accesos para Okta (API v1).

Capacidades:
- get_user():        consultar el perfil de un usuario.
- set_user_status():  suspender o activar un usuario.
- list_groups():      listar los grupos a los que pertenece un usuario.

Las credenciales SIEMPRE provienen de variables de entorno RUVIC_OKTA_*
(ver config.OktaConfig.from_env). Prohibido hardcodearlas.
"""

from __future__ import annotations

from typing import Any

import requests

from .config import OktaConfig
from .exceptions import OktaAuthError, OktaDataError, OktaNetworkError
from .logging_utils import get_logger

_VALID_ACTIONS = {"suspend", "activate"}


def _require_str(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise OktaDataError(f"{field} debe ser un string, no {type(value).__name__}.")
    return value


class OktaClient:
    """Cliente de gestión de identidades y accesos en Okta.

    Args:
        config: configuración de conexión. Si se omite, se lee de las
            variables de entorno RUVIC_OKTA_* (comportamiento estándar
            en el runtime de la plataforma).

    Ejemplo:
        >>> client = OktaClient()  # lee RUVIC_OKTA_* del entorno
        >>> client.get_user("jperez@empresa.com")
        {'id': '00u1a2b3c4', 'status': 'ACTIVE', ...}
    """

    def __init__(self, config: OktaConfig | None = None) -> None:
        self.config = config or OktaConfig.from_env()
        self._logger = get_logger()
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"SSWS {self.config.api_token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    # ------------------------------------------------------------------ #
    # Conexión
    # ------------------------------------------------------------------ #

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.config.base_url}{path}"
        try:
            response = self._session.request(
                method, url, timeout=self.config.connect_timeout, **kwargs
            )
        except requests.exceptions.RequestException as exc:
            raise OktaNetworkError(
                f"No se pudo alcanzar Okta en {self.config.base_url!r}: {exc}"
            ) from exc

        if response.status_code in (401, 403):
            raise OktaAuthError(
                "API Token inválido o sin permiso suficiente para esta operación."
            )
        if response.status_code == 404:
            raise OktaDataError("Usuario no encontrado.")
        if response.status_code >= 400:
            raise OktaDataError(
                f"Okta respondió {response.status_code}: {response.text[:300]}"
            )
        return response.json() if response.content else None

    def ping(self) -> bool:
        """Verifica la conexión listando un usuario del tenant.

        Returns:
            True si la conexión funciona.

        Raises:
            OktaAuthError / OktaNetworkError / OktaDataError según el
            fallo.
        """
        self._request("GET", "/api/v1/users", params={"limit": 1})
        self._logger.info("Ping exitoso a Okta %s", self.config.base_url)
        return True

    # ------------------------------------------------------------------ #
    # Capacidad 1: consultar usuario
    # ------------------------------------------------------------------ #

    def get_user(self, user_id_or_login: str) -> dict[str, Any]:
        """Consulta el perfil de un usuario.

        Args:
            user_id_or_login: ID de Okta (ej. "00u1a2b3c4") o login/email
                del usuario (ej. "jperez@empresa.com").

        Returns:
            Dict con el usuario (incluye id, status, profile, credentials).

        Ejemplo:
            >>> client.get_user("jperez@empresa.com")
            {'id': '00u1a2b3c4', 'status': 'ACTIVE', 'profile': {...}, ...}
        """
        user_id_or_login = _require_str(user_id_or_login, "user_id_or_login").strip()
        if not user_id_or_login:
            raise OktaDataError("user_id_or_login no puede estar vacío.")
        result = self._request("GET", f"/api/v1/users/{user_id_or_login}")
        self._logger.info("Usuario consultado: %s (status=%s)", user_id_or_login, result.get("status"))
        return result

    # ------------------------------------------------------------------ #
    # Capacidad 2: suspender o activar usuario
    # ------------------------------------------------------------------ #

    def set_user_status(self, user_id_or_login: str, action: str) -> None:
        """Suspende o activa un usuario.

        Args:
            user_id_or_login: ID de Okta o login/email del usuario.
            action: "suspend" o "activate".

        Ejemplo:
            >>> client.set_user_status("00u1a2b3c4", "suspend")

        Nota:
            "activate" se traduce internamente al endpoint `/lifecycle/
            unsuspend` de Okta: `/lifecycle/activate` solo aplica a
            usuarios en estado STAGED (recién creados, nunca activados) y
            responde 403 si el usuario está SUSPENDED, que es el caso real
            que esta acción pública cubre (revertir un suspend).
        """
        user_id_or_login = _require_str(user_id_or_login, "user_id_or_login").strip()
        action = _require_str(action, "action").strip().lower()
        if not user_id_or_login:
            raise OktaDataError("user_id_or_login no puede estar vacío.")
        if action not in _VALID_ACTIONS:
            raise OktaDataError(
                f"action {action!r} inválida. Valores permitidos: {sorted(_VALID_ACTIONS)}"
            )
        okta_action = "unsuspend" if action == "activate" else action
        self._request(
            "POST",
            f"/api/v1/users/{user_id_or_login}/lifecycle/{okta_action}",
        )
        self._logger.info("Usuario %s: acción %s aplicada", user_id_or_login, action)

    # ------------------------------------------------------------------ #
    # Capacidad 3: listar grupos de un usuario
    # ------------------------------------------------------------------ #

    def list_groups(self, user_id_or_login: str) -> list[dict[str, Any]]:
        """Lista los grupos a los que pertenece un usuario.

        Args:
            user_id_or_login: ID de Okta o login/email del usuario.

        Returns:
            Lista de dicts, uno por grupo (incluye id, profile.name,
            profile.description).

        Ejemplo:
            >>> client.list_groups("jperez@empresa.com")
            [{'id': '00g1a2b3c4', 'profile': {'name': 'Finance', ...}}, ...]
        """
        user_id_or_login = _require_str(user_id_or_login, "user_id_or_login").strip()
        if not user_id_or_login:
            raise OktaDataError("user_id_or_login no puede estar vacío.")
        result = self._request("GET", f"/api/v1/users/{user_id_or_login}/groups")
        self._logger.info("Grupos listados para %s: %d grupo(s)", user_id_or_login, len(result))
        return result
