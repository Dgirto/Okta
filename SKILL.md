---
name: okta
description: >
  Usa la librería ruvic_okta_connector para gestión de identidades y
  accesos en Okta - consultar el perfil de un usuario (get_user),
  suspenderlo o activarlo (set_user_status), y listar los grupos a los
  que pertenece (list_groups). Úsala cuando el usuario pida revisar,
  suspender, activar o auditar el acceso de una cuenta de Okta.
triggers:
- okta
- identidad
- gestion de accesos
- suspender usuario
- activar usuario
- grupos okta
---

# Conector Okta (ruvic_okta_connector)

Librería Python de gestión de identidades y accesos para Okta. Está
**preinstalada en el runtime** cuando el conector está configurado (si
no, instálala con `pip install git+https://github.com/Dgirto/Okta.git#subdirectory=lib`).

## Regla crítica de credenciales

El código generado **NUNCA hardcodea credenciales**. Siempre se leen de
variables de entorno, disponibles cuando el conector `okta` está
configurado:

| Variable | Contenido |
|----------|-----------|
| `RUVIC_OKTA_BASE_URL` | URL del tenant de Okta |
| `RUVIC_OKTA_API_TOKEN` | API Token del usuario de servicio |
| `RUVIC_OKTA_CONNECT_TIMEOUT` | (opcional) timeout en segundos |

Si estas variables NO existen, el conector no está configurado: no
generes código que lo use; indica al usuario que lo configure en
**Settings → Conectores**.

## Este conector combina lectura y escritura

`get_user` y `list_groups` son de solo lectura. `set_user_status`
**SÍ escribe**: cambia el estado real de una cuenta en el directorio
de identidades, afectando su capacidad de iniciar sesión de inmediato.
Confirma con el usuario antes de suspender o activar una cuenta si la
acción no fue explícitamente solicitada.

## Conexión (siempre igual)

```python
from ruvic_okta_connector import OktaClient

client = OktaClient()  # lee RUVIC_OKTA_* del entorno automáticamente
```

## Capacidad 1 — Consultar un usuario

```python
usuario = client.get_user("jperez@empresa.com")  # o el ID de Okta
```

## Capacidad 2 — Suspender o activar un usuario

```python
client.set_user_status("jperez@empresa.com", "suspend")
client.set_user_status("jperez@empresa.com", "activate")
```

Solo se aceptan `"suspend"` y `"activate"` — no expongas `deactivate`
(que es un borrado lógico permanente, distinto y más drástico).

## Capacidad 3 — Listar los grupos de un usuario

```python
grupos = client.list_groups("jperez@empresa.com")
```

## Manejo de errores

```python
from ruvic_okta_connector import (
    OktaAuthError, OktaDataError, OktaNetworkError,
)

try:
    client.set_user_status("jperez@empresa.com", "suspend")
except OktaAuthError:
    print("API Token inválido o sin permiso suficiente")
except OktaNetworkError:
    print("No se pudo alcanzar Okta — reintenta en unos segundos")
except OktaDataError as e:
    print(f"Error de datos: {e}")  # ej. el usuario no existe o la acción es inválida
```

## Buenas prácticas al generar código

1. Lee credenciales SOLO de las variables `RUVIC_OKTA_*` (el constructor de `OktaClient` ya lo hace).
2. Nunca imprimas `RUVIC_OKTA_API_TOKEN` en logs ni en la salida.
3. `set_user_status` modifica el acceso real de una cuenta: no suspendas ni actives usuarios sin que el usuario lo haya pedido explícitamente.
4. Antes de suspender una cuenta, si el contexto no es inequívoco, confirma con el usuario a qué persona/login se refiere — un error aquí bloquea el acceso de alguien real.
5. Usa `get_user` primero para confirmar que el usuario existe y su estado actual antes de llamar a `set_user_status`.
