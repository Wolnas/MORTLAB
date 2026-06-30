# MORTLAB

Sistema de gestión de laboratorios e institutos de investigación. Centraliza investigadores, ramas científicas, proyectos, papers, revisiones por pares, fuentes bibliográficas y eventos en una sola plataforma, con un modelo de datos agnóstico a la disciplina científica.

## Tabla de contenido

- [Sobre el proyecto](#sobre-el-proyecto)
- [Características](#características)
- [Arquitectura](#arquitectura)
- [Modelo de datos](#modelo-de-datos)
- [Script SQL](#script-sql)
- [Stack tecnológico](#stack-tecnológico)
- [Instalación](#instalación)
- [Variables de entorno](#variables-de-entorno)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Roadmap](#roadmap)

## Sobre el proyecto

Los laboratorios e institutos de investigación pequeños y medianos suelen carecer de una infraestructura de datos coherente: avances dispersos en hojas de cálculo, bibliografía sin centralizar, y ningún registro consultable de quién investiga qué. MORTLAB resuelve esto con un núcleo de datos agnóstico a la disciplina científica — el eje del modelo es una jerarquía autorreferenciada de ramas científicas, no una lista fija de áreas — donde cada investigador puede:

- Registrar su perfil y suscribirse a una o más ramas científicas
- Publicar papers, noticias y fuentes bibliográficas
- Crear y dar seguimiento a proyectos en equipo bajo el método científico
- Invitar a otros investigadores a su equipo y ver el estado de esas invitaciones
- Opinar y votar sobre los proyectos y papers de otros investigadores
- Pasar por un proceso de revisión por pares antes de publicar trabajos formales
- Participar en eventos académicos y construir una red de citaciones entre papers internos

## Características

- Autenticación con correo/contraseña (hash bcrypt) y con Google OAuth
- Selección de ramas científicas de interés tras el registro
- Flujo de publicación con revisión: estudiantes e investigadores requieren aprobación de un tutor o PI antes de que su paper se publique
- Proyectos colaborativos en equipo, con invitaciones (pendiente/aceptada/rechazada) y roles de líder/miembro
- Seguimiento de fase científica por proyecto: observación → hipótesis → experimento → resultados → conclusión
- Revisiones por pares con respuestas anidadas (hilos) y sistema de votos sobre su utilidad
- Sistema de roles y permisos (admin/editor/lector), independiente del rol académico del investigador
- Registro de eventos académicos (congresos, seminarios, conferencias, talleres) y participación
- Red de citaciones internas entre papers del laboratorio
- Bibliografía centralizada y noticias de divulgación por rama científica

## Arquitectura

El sistema sigue una arquitectura de tres capas desacopladas:

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Persistencia | MySQL 8 | Almacenamiento y gestión de datos relacionales |
| Lógica y API | Python · FastAPI | Reglas de negocio, autenticación JWT, exposición REST |
| Interfaz | React (Vite) | Aplicación web del investigador |

```
Frontend (React)  →  HTTPS / REST  →  API (FastAPI)  →  SQL  →  MySQL
```

## Modelo de datos

La base de datos está organizada en seis fases incrementales, con 17 tablas en total. El eje del modelo es `Ramas_Cientificas`, que permite agregar nuevas disciplinas sin modificar el esquema existente.

| Fase | Tabla | Propósito |
|---|---|---|
| Núcleo | `Ramas_Cientificas` | Catálogo jerárquico de disciplinas científicas (autorreferenciada, profundidad arbitraria). |
| Núcleo | `Investigadores` | Usuarios del sistema: autenticación, perfil y rol académico (estudiante/investigador/tutor/PI). |
| Núcleo | `Investigador_Campo` | Relación N:M — ramas científicas a las que pertenece cada investigador. |
| Roles y permisos | `Roles` | Catálogo de roles de acceso a la plataforma (admin, editor, lector). |
| Roles y permisos | `Investigador_Rol` | Relación N:M — roles de acceso asignados a cada investigador. |
| Proyectos y trabajo en equipo | `Metodo_Cientifico` | Proyecto de investigación con seguimiento de fase (observación a conclusión) y estado. |
| Proyectos y trabajo en equipo | `Proyecto_Equipo` | Relación N:M — equipo de un proyecto, distinguiendo líder y miembros. |
| Proyectos y trabajo en equipo | `Proyecto_Invitaciones` | Invitaciones para unirse al equipo de un proyecto (pendiente/aceptada/rechazada). |
| Proyectos y trabajo en equipo | `Metodo_Documentos` | Avances, archivos y enlaces asociados a un proyecto. |
| Publicaciones | `Papers` | Trabajos de investigación formales, con flujo de publicación según el rol del autor. |
| Publicaciones | `Paper_Citaciones` | Red de citaciones internas entre papers del laboratorio (autorreferenciada N:M). |
| Revisión Por Pares | `Reviews` | Comentarios/evaluaciones sobre un Paper o un Proyecto, con respuestas anidadas. |
| Revisión Por Pares | `Review_Votos` | Votos (+1/-1) de los investigadores sobre la utilidad de una Review. |
| Divulgación y eventos | `Fuentes` | Bibliografía de referencia (libros, artículos, tesis, sitios web) por rama científica. |
| Divulgación y eventos | `Noticias` | Contenido de divulgación asociado a una rama científica. |
| Divulgación y eventos | `Eventos` | Congresos, seminarios, conferencias y talleres relevantes para el laboratorio. |
| Divulgación y eventos | `Evento_Participacion` | Relación N:M — rol de participación de cada investigador en un evento. |

## Script SQL

Motor: MySQL 8. El script crea la base de datos `BASE_DATOS_1` y las 17 tablas en el orden correcto de dependencias (claves foráneas primero).

```bash
mysql -u tu_usuario -p < sql/mortlab_schema_completo.sql
```

<details>
<summary>Ver script SQL completo</summary>

```sql
-- ====================================================================
--  MORTLAB - Script completo de base de datos
--  Motor: MySQL 8  -  17 tablas en 6 fases
-- ====================================================================

CREATE DATABASE IF NOT EXISTS BASE_DATOS_1
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE BASE_DATOS_1;


-- ──────────────────────────────────
--  FASE 1 — NÚCLEO
-- ──────────────────────────────────

CREATE TABLE Ramas_Cientificas (
  id_rama        INT          PRIMARY KEY AUTO_INCREMENT,
  nombre         VARCHAR(100) NOT NULL,
  descripcion    TEXT,
  id_rama_padre  INT          DEFAULT NULL,
  nivel          TINYINT      DEFAULT 1,
  activo         BOOLEAN      DEFAULT TRUE,
  FOREIGN KEY (id_rama_padre)
    REFERENCES Ramas_Cientificas(id_rama)
);

CREATE TABLE Investigadores (
  id_investigador  INT          PRIMARY KEY AUTO_INCREMENT,
  nombre           VARCHAR(100) NOT NULL,
  apellido         VARCHAR(100) NOT NULL,
  email            VARCHAR(150) NOT NULL UNIQUE,
  password_hash    VARCHAR(255) NOT NULL,
  rol              ENUM('estudiante','investigador',
                         'tutor','PI') NOT NULL,
  institucion      VARCHAR(200),
  fecha_ingreso    DATE         DEFAULT (CURRENT_DATE),
  activo           BOOLEAN      DEFAULT TRUE,
  foto_perfil      VARCHAR(300),
  bio              TEXT,
  cv_archivo       VARCHAR(300)
);

CREATE TABLE Investigador_Campo (
  id_investigador  INT  NOT NULL,
  id_rama          INT  NOT NULL,
  PRIMARY KEY (id_investigador, id_rama),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  FOREIGN KEY (id_rama)
    REFERENCES Ramas_Cientificas(id_rama)
);


-- ──────────────────────────────────
--  FASE 2 — ROLES Y PERMISOS
-- ──────────────────────────────────

CREATE TABLE Roles (
  id_rol       INT          PRIMARY KEY AUTO_INCREMENT,
  nombre       ENUM('admin','editor','lector') NOT NULL,
  descripcion  TEXT
);

CREATE TABLE Investigador_Rol (
  id_investigador  INT  NOT NULL,
  id_rol           INT  NOT NULL,
  PRIMARY KEY (id_investigador, id_rol),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  FOREIGN KEY (id_rol)
    REFERENCES Roles(id_rol)
);


-- ──────────────────────────────────
--  FASE 3 — PROYECTOS Y TRABAJO EN EQUIPO
-- ──────────────────────────────────

CREATE TABLE Metodo_Cientifico (
  id_metodo            INT           PRIMARY KEY AUTO_INCREMENT,
  id_rama              INT           NOT NULL,
  id_investigador      INT           NOT NULL,
  titulo               VARCHAR(300)  NOT NULL,
  descripcion          TEXT,
  fase_actual          ENUM('observacion','hipotesis',
                         'experimento','resultados',
                         'conclusion') DEFAULT 'observacion',
  estado               ENUM('en_curso','pausado',
                         'completado') DEFAULT 'en_curso',
  fecha_inicio         DATE          DEFAULT (CURRENT_DATE),
  fecha_actualizacion  DATETIME      DEFAULT CURRENT_TIMESTAMP
                                     ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (id_rama)
    REFERENCES Ramas_Cientificas(id_rama),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Proyecto_Equipo (
  id_metodo        INT      NOT NULL,
  id_investigador  INT      NOT NULL,
  rol_en_equipo    ENUM('lider','miembro') DEFAULT 'miembro',
  fecha_union      DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_metodo, id_investigador),
  FOREIGN KEY (id_metodo)
    REFERENCES Metodo_Cientifico(id_metodo),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Proyecto_Invitaciones (
  id_invitacion    INT      PRIMARY KEY AUTO_INCREMENT,
  id_metodo        INT      NOT NULL,
  id_investigador  INT      NOT NULL,
  id_invitador     INT      NOT NULL,
  estado           ENUM('pendiente','aceptada',
                         'rechazada') DEFAULT 'pendiente',
  fecha            DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_metodo)
    REFERENCES Metodo_Cientifico(id_metodo),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  FOREIGN KEY (id_invitador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Metodo_Documentos (
  id_documento  INT           PRIMARY KEY AUTO_INCREMENT,
  id_metodo     INT           NOT NULL,
  titulo        VARCHAR(300)  NOT NULL,
  descripcion   TEXT,
  tipo          ENUM('avance','documento','imagen',
                      'enlace','otro') DEFAULT 'avance',
  archivo       VARCHAR(300),
  url           TEXT,
  fecha_subida  DATETIME      DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_metodo)
    REFERENCES Metodo_Cientifico(id_metodo)
);


-- ──────────────────────────────────
--  FASE 4 — PUBLICACIONES
-- ──────────────────────────────────

CREATE TABLE Papers (
  id_paper            INT           PRIMARY KEY AUTO_INCREMENT,
  id_rama             INT           NOT NULL,
  id_investigador     INT           NOT NULL,
  titulo              VARCHAR(300)  NOT NULL,
  resumen             TEXT,
  autores             TEXT,
  doi                 VARCHAR(150),
  url                 TEXT,
  archivo             VARCHAR(300),
  fecha_publicacion   DATE,
  fecha_subida        DATETIME      DEFAULT CURRENT_TIMESTAMP,
  estado_publicacion  ENUM('pendiente','publicado',
                       'rechazado') DEFAULT 'pendiente',
  FOREIGN KEY (id_rama)
    REFERENCES Ramas_Cientificas(id_rama),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Paper_Citaciones (
  id_paper_origen  INT  NOT NULL,
  id_paper_citado  INT  NOT NULL,
  PRIMARY KEY (id_paper_origen, id_paper_citado),
  FOREIGN KEY (id_paper_origen)
    REFERENCES Papers(id_paper),
  FOREIGN KEY (id_paper_citado)
    REFERENCES Papers(id_paper)
);


-- ──────────────────────────────────
--  FASE 5 — REVISIÓN POR PARES
-- ──────────────────────────────────

CREATE TABLE Reviews (
  id_review        INT      PRIMARY KEY AUTO_INCREMENT,
  id_paper         INT      NULL,
  id_metodo        INT      NULL,
  id_investigador  INT      NOT NULL,
  id_review_padre  INT      NULL,
  comentario       TEXT,
  estado           ENUM('pendiente','aprobado',
                         'con_observaciones',
                         'rechazado') DEFAULT 'pendiente',
  fecha            DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_paper)
    REFERENCES Papers(id_paper),
  FOREIGN KEY (id_metodo)
    REFERENCES Metodo_Cientifico(id_metodo),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  FOREIGN KEY (id_review_padre)
    REFERENCES Reviews(id_review),
  CONSTRAINT chk_review_target CHECK (
    (id_paper IS NOT NULL AND id_metodo IS NULL) OR
    (id_paper IS NULL AND id_metodo IS NOT NULL)
  )
);

CREATE TABLE Review_Votos (
  id_review        INT      NOT NULL,
  id_investigador  INT      NOT NULL,
  valor            TINYINT  NOT NULL,
  PRIMARY KEY (id_review, id_investigador),
  FOREIGN KEY (id_review)
    REFERENCES Reviews(id_review),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  CONSTRAINT chk_voto_valor CHECK (valor IN (-1, 1))
);


-- ──────────────────────────────────
--  FASE 6 — DIVULGACIÓN Y EVENTOS
-- ──────────────────────────────────

CREATE TABLE Fuentes (
  id_fuente        INT           PRIMARY KEY AUTO_INCREMENT,
  id_rama          INT           NOT NULL,
  id_investigador  INT,
  titulo           VARCHAR(300)  NOT NULL,
  tipo             ENUM('libro','articulo','sitio_web',
                         'tesis','revista','otro') NOT NULL,
  autores          TEXT,
  editorial        VARCHAR(200),
  anio             YEAR,
  isbn             VARCHAR(20),
  url              TEXT,
  archivo          VARCHAR(300),
  descripcion      TEXT,
  fecha_subida     DATETIME      DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_rama)
    REFERENCES Ramas_Cientificas(id_rama),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Noticias (
  id_noticia         INT           PRIMARY KEY AUTO_INCREMENT,
  id_rama            INT           NOT NULL,
  id_investigador    INT           NOT NULL,
  titulo             VARCHAR(300)  NOT NULL,
  contenido          TEXT,
  fuente             VARCHAR(300),
  url                TEXT,
  imagen             VARCHAR(300),
  fecha_publicacion  DATE,
  fecha_subida       DATETIME      DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_rama)
    REFERENCES Ramas_Cientificas(id_rama),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador)
);

CREATE TABLE Eventos (
  id_evento        INT           PRIMARY KEY AUTO_INCREMENT,
  nombre           VARCHAR(300)  NOT NULL,
  tipo             ENUM('congreso','seminario','conferencia',
                         'taller','otro') NOT NULL,
  lugar            VARCHAR(200),
  fecha_inicio     DATE,
  fecha_fin        DATE,
  url              TEXT,
  foto             VARCHAR(300),
  descripcion      TEXT
);

CREATE TABLE Evento_Participacion (
  id_participacion  INT  PRIMARY KEY AUTO_INCREMENT,
  id_evento         INT  NOT NULL,
  id_investigador   INT  NOT NULL,
  id_paper          INT,
  rol_en_evento     ENUM('ponente','asistente',
                          'organizador') DEFAULT 'ponente',
  FOREIGN KEY (id_evento)
    REFERENCES Eventos(id_evento),
  FOREIGN KEY (id_investigador)
    REFERENCES Investigadores(id_investigador),
  FOREIGN KEY (id_paper)
    REFERENCES Papers(id_paper)
);
```

</details>

## Stack tecnológico

**Backend:** Python 3.11+, FastAPI, SQLAlchemy, Pydantic, JWT, MySQL 8
**Frontend:** React, Vite, `@react-oauth/google`
**Mobile (planeado):** React Native
**Diseño:** paleta celeste agua (`#378ADD`, `#185FA5`, `#E6F1FB`) y blanco, sin íconos decorativos

## Instalación

### Requisitos previos

- Python 3.11+
- Node.js 18+
- MySQL 8

### Base de datos

```bash
mysql -u tu_usuario -p < sql/mortlab_schema_completo.sql
```

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # completa tus credenciales
uvicorn app.main:app --reload
```

La API queda disponible en `http://localhost:8000`, con documentación interactiva en `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env        # completa tus credenciales
npm run dev
```

La aplicación queda disponible en `http://localhost:5173`.

## Variables de entorno

**backend/.env**

```
DB_HOST=localhost
DB_PORT=3306
DB_NAME=BASE_DATOS_1
DB_USER=tu_usuario
DB_PASSWORD=tu_password
JWT_SECRET=tu_secreto_jwt
GOOGLE_CLIENT_ID=tu_google_client_id
```

**frontend/.env**

```
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=tu_google_client_id
```

> Vite solo expone al navegador las variables que llevan el prefijo `VITE_`. Si la integración con Google deja de funcionar, este suele ser el primer punto a revisar.

## Estructura del proyecto

```
mortlab/
├── sql/
│   └── mortlab_schema_completo.sql
├── backend/
│   ├── app/
│   │   ├── models/   → modelos SQLAlchemy (uno por tabla)
│   │   ├── schemas/  → esquemas Pydantic
│   │   ├── routers/  → endpoints REST por recurso
│   │   ├── auth/     → JWT, OAuth y control de roles
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── api/
│   └── package.json
└── README.md
```

## Roadmap

- [ ] Resolver la integración de Google OAuth en el frontend (verificar `VITE_GOOGLE_CLIENT_ID`)
- [ ] Completar las pantallas restantes del frontend (foro de semilleros, bibliografía, eventos)
- [ ] Endpoints e interfaz para Proyecto_Invitaciones (invitar, aceptar, rechazar)
- [ ] Endpoints e interfaz para Review_Votos (votar utilidad de una revisión)
- [ ] Iniciar la fase de aplicación móvil en React Native
- [ ] Pruebas de carga y seguridad antes de un despliegue en producción
