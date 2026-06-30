-- MORTLAB · Migración: agregar estado_publicacion a Papers
-- Base de datos existente: BASE_DATOS_1 (NO ejecutar CREATE DATABASE)
--
-- Flujo de publicación de papers:
--   * 'pendiente'  : subido por estudiante/investigador, espera revisión.
--   * 'publicado'  : visible en el listado público (lo fijan tutor/PI al subir
--                    o al aprobar una Review).
--   * 'rechazado'  : una Review con estado 'rechazado' lo retira del listado;
--                    el autor aún lo ve con el motivo del rechazo.
--
-- DEFAULT 'pendiente': las filas existentes y cualquier inserción sin valor
-- explícito quedan pendientes hasta su resolución. AFTER fecha_subida: al final
-- de las columnas de metadatos del paper.

ALTER TABLE Papers
    ADD COLUMN estado_publicacion ENUM('pendiente','publicado','rechazado')
        NOT NULL DEFAULT 'pendiente' AFTER fecha_subida;
