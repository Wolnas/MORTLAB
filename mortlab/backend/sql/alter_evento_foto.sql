-- MORTLAB · Migración: agregar foto a Eventos
-- Base de datos existente: BASE_DATOS_1 (NO ejecutar CREATE DATABASE)
--
-- Guarda la ruta de la imagen del evento (no el binario): el archivo se sube a
-- la carpeta uploads/ del backend y se sirve estáticamente bajo /uploads/<nombre>.
-- VARCHAR(300) alcanza para la ruta; NULL = evento sin foto.

ALTER TABLE Eventos
    ADD COLUMN foto VARCHAR(300) NULL AFTER url;
