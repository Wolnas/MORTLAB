# MORTLAB

Sistema de gestión de base de datos (SGDB) para un laboratorio de investigación
científica. Backend en **FastAPI + SQLAlchemy + MySQL** y frontend en **React (Vite)**.

> La base de datos `BASE_DATOS_1` y sus 14 tablas **ya existen**. Este proyecto NO
> crea la base ni las tablas: solo mapea el esquema existente. La única migración
> necesaria es agregar `password_hash` a `Investigadores` (ver más abajo).

## Estado actual — Fase 1

- [x] Migración `password_hash` en `Investigadores` (`backend/sql/alter_password_hash.sql`)
- [x] Backend FastAPI con conexión a MySQL vía `.env`
- [x] Modelos SQLAlchemy: `Ramas_Cientificas`, `Investigadores`, `Investigador_Campo`
- [x] Autenticación JWT: `POST /auth/login`, `GET /auth/me`
- [x] Frontend React + Vite: pantalla de login con branding MORTLAB

## Estructura

```
mortlab/
├── backend/
│   ├── app/
│   │   ├── models/   modelos SQLAlchemy (uno por tabla)
│   │   ├── schemas/  esquemas Pydantic
│   │   ├── routers/  endpoints REST por recurso
│   │   ├── auth/     JWT y control de roles
│   │   └── main.py
│   ├── scripts/      utilidades (set_password)
│   ├── sql/          migraciones SQL
│   └── requirements.txt
├── frontend/
│   ├── src/{components,pages,api}
│   └── package.json
└── README.md
```

## Paso previo · Migración en MySQL

Ejecuta una sola vez sobre `BASE_DATOS_1`:

```sql
ALTER TABLE Investigadores
    ADD COLUMN password_hash VARCHAR(255) NULL AFTER email;
```

`VARCHAR(255)` da margen para bcrypt (60) o Argon2; `NULL` permite que los
investigadores existentes no tengan credenciales hasta que se les asignen.

## Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # ajusta DB_PASSWORD y SECRET_KEY
uvicorn app.main:app --reload
```

API en http://localhost:8000 · Documentación interactiva en http://localhost:8000/docs

Asignar una contraseña a un investigador existente (para probar el login):

```bash
python -m scripts.set_password correo@ejemplo.com "MiClaveSegura"
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

App en http://localhost:5173 (usa `VITE_API_URL` para apuntar al backend).

## Próximas fases (no implementadas aún)

- Fase 2/3: Papers, Noticias, Método científico, Fuentes, Reviews, Eventos, etc.
- Roles `admin/editor/lector` (`Roles`, `Investigador_Rol`).
- App móvil en React Native.
