"""Validación local del conector okta: ejercita las 3 capacidades.

Uso:
    python validate_local.py

Requiere las variables RUVIC_OKTA_* exportadas en el entorno, con un
API Token del rol de administrador personalizado descrito en el README.

ADVERTENCIA: este script suspende y luego reactiva un usuario REAL del
tenant configurado. Reemplaza TEST_USER por el login/email de un
usuario de PRUEBA dedicado antes de ejecutar — nunca uses una cuenta
real de un empleado.
"""

from ruvic_okta_connector import OktaClient, setup_logging

TEST_USER = "usuario.prueba@empresa.com"  # <-- reemplaza por un usuario de prueba real

setup_logging("INFO")
client = OktaClient()

print("== 1. Consultar usuario ==")
user = client.get_user(TEST_USER)
print(f"  status={user.get('status')}")

print("== 2. Suspender y reactivar usuario ==")
client.set_user_status(TEST_USER, "suspend")
print("  suspendido")
client.set_user_status(TEST_USER, "activate")
print("  reactivado")

print("== 3. Listar grupos del usuario ==")
groups = client.list_groups(TEST_USER)
for g in groups[:5]:
    print(f"  {g.get('profile', {}).get('name')}")

print("\nTodo OK: get_user, set_user_status y list_groups funcionan.")
