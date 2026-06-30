"""Utilidad para asignar/actualizar la contraseña de un investigador existente.

Permite probar el login sin un panel de administración todavía.

Uso (desde backend/, con el venv activado):
    python -m scripts.set_password correo@ejemplo.com "MiClaveSegura"
"""
import sys

from app.auth.security import hash_password
from app.database import SessionLocal
from app.models.investigador import Investigador
from sqlalchemy import select


def main() -> None:
    if len(sys.argv) != 3:
        print("Uso: python -m scripts.set_password <email> <password>")
        raise SystemExit(1)

    email, password = sys.argv[1], sys.argv[2]
    db = SessionLocal()
    try:
        inv = db.scalar(select(Investigador).where(Investigador.email == email))
        if inv is None:
            print(f"No existe un investigador con email {email!r}.")
            raise SystemExit(2)
        inv.password_hash = hash_password(password)
        db.commit()
        print(f"Contraseña actualizada para {email} (id={inv.id_investigador}).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
