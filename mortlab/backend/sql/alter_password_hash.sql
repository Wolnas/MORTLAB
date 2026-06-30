-- MORTLAB · Migración: agregar password_hash a Investigadores
-- Base de datos existente: BASE_DATOS_1 (NO ejecutar CREATE DATABASE)
--
-- Diseño:
--   * VARCHAR(255): suficiente para cualquier hash moderno. bcrypt produce 60
--     caracteres y Argon2 puede llegar a ~96+. 255 deja margen para cambiar de
--     algoritmo en el futuro sin otra migración.
--   * NULL permitido: las filas de investigadores YA existentes no tienen
--     contraseña. Si la columna fuera NOT NULL la migración fallaría o exigiría
--     un valor falso. Con NULL distinguimos "usuario sin credenciales aún"
--     (no puede iniciar sesión) de "usuario con credenciales".
--   * AFTER email: ubicación lógica, junto al identificador de login.
--   * NUNCA se guarda la contraseña en texto plano: solo el hash (bcrypt/Argon2).

ALTER TABLE Investigadores
    ADD COLUMN password_hash VARCHAR(255) NULL AFTER email;

-- Recomendado para login: garantizar que el email sea único (es el identificador
-- de acceso). Ejecutar solo si aún no existe el índice y no hay emails duplicados.
-- ALTER TABLE Investigadores
--     ADD CONSTRAINT uq_investigadores_email UNIQUE (email);
