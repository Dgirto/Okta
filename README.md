# Conector Okta (CON-055)

Conector Ruvic de gestión de identidades y accesos para Okta (API v1).
Permite consultar el perfil de un usuario, suspenderlo o activarlo, y
listar los grupos a los que pertenece.

## Instalación

```bash
pip install git+https://github.com/Dgirto/Okta.git#subdirectory=lib
```

Python 3.10+. Dependencia única: `requests>=2.31,<3.0`.

## Permisos requeridos en Okta

Crea un **rol de administrador personalizado** dedicado (**Security →
Administrators → Roles → Create new role**) con únicamente:

- `View users and their details`
- `Edit users' lifecycle` (activate, deactivate, suspend, unsuspend)
- `View groups`

No asignes el rol **Super Administrator** ni permisos de
administración de aplicaciones, políticas de seguridad o configuración
de la organización — el conector no los necesita. Asigna el rol
personalizado a un **usuario de servicio dedicado** y genera su API
Token desde **Security → API → Tokens → Create Token** (con sesión
iniciada como ese usuario de servicio).

## Variables de entorno (`RUVIC_OKTA_*`)

| Variable | Obligatoria | Descripción |
|----------|-------------|-------------|
| `RUVIC_OKTA_BASE_URL` | Sí | URL del tenant (ej. `https://empresa.okta.com`) |
| `RUVIC_OKTA_API_TOKEN` | Sí | API Token del usuario de servicio |
| `RUVIC_OKTA_CONNECT_TIMEOUT` | No (default `15`) | Timeout de conexión en segundos |

## Pruebas locales

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ./lib

export RUVIC_OKTA_BASE_URL=https://tu-tenant.okta.com
export RUVIC_OKTA_API_TOKEN=tu-api-token

python test_connection.py
```

Antes de correr `validate_local.py`, edita la constante `TEST_USER` con
el login/email de un **usuario de prueba dedicado** — el script lo
suspende y reactiva realmente. Nunca lo apuntes a la cuenta de un
empleado real.

```bash
python validate_local.py
```

Prueba también los casos de error (token inválido, usuario inexistente,
acción de estado inválida) y verifica que los mensajes sean claros.

## Notas de integración

- `get_user` y `list_groups` son de **solo lectura**.
  `set_user_status` **SÍ escribe**: cambia el estado real de una cuenta
  en el directorio de identidades. Confirma con el usuario antes de
  suspender o activar una cuenta si la acción no fue explícitamente
  solicitada.
- `get_user` y `list_groups` aceptan tanto el ID interno de Okta
  (`00u1a2b3c4`) como el login/email del usuario.
- `set_user_status` solo admite `"suspend"` y `"activate"` — no expone
  `deactivate` (borrado lógico permanente) para evitar que una
  instrucción ambigua elimine el acceso de forma difícil de revertir.
- Un usuario ya `SUSPENDED` no puede volver a suspenderse (Okta
  responde 403/409); Okta gestiona esas transiciones de estado, el
  conector solo las expone.
