"""Configuración del conector leída desde variables de entorno.

Convención de la plataforma: cada campo del formulario de configuración
llega como variable de entorno {ENV_PREFIX}{CAMPO} en mayúsculas.
Para este conector el prefijo es RUVIC_OKTA_.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

ENV_PREFIX = "RUVIC_OKTA_"


@dataclass(frozen=True)
class OktaConfig:
    """Parámetros de conexión a un tenant de Okta."""

    base_url: str
    api_token: str
    connect_timeout: int = 15

    @classmethod
    def from_env(cls) -> "OktaConfig":
        """Construye la configuración desde las variables RUVIC_OKTA_*.

        Raises:
            ValueError: si falta alguna variable obligatoria.

        Ejemplo:
            >>> config = OktaConfig.from_env()
            >>> config.base_url
            'https://empresa.okta.com'
        """
        missing = [
            f"{ENV_PREFIX}{name}"
            for name in ("BASE_URL", "API_TOKEN")
            if not os.environ.get(f"{ENV_PREFIX}{name}")
        ]
        if missing:
            raise ValueError(
                "Faltan variables de entorno del conector okta: "
                + ", ".join(missing)
                + ". Configura el conector en Settings → Conectores."
            )
        return cls(
            base_url=os.environ[f"{ENV_PREFIX}BASE_URL"].rstrip("/"),
            api_token=os.environ[f"{ENV_PREFIX}API_TOKEN"],
            connect_timeout=int(os.environ.get(f"{ENV_PREFIX}CONNECT_TIMEOUT", "15")),
        )
