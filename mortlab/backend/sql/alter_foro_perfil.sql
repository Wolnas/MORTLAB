-- MORTLAB · Migraciones: foro tipo hilo + votos, y perfil de investigador
-- Base de datos existente: BASE_DATOS_1 (NO ejecutar CREATE DATABASE)

-- 1) Reviews como hilo: una review puede ser respuesta de otra (comentario anidado).
ALTER TABLE Reviews
    ADD COLUMN id_review_padre INT NULL AFTER id_investigador,
    ADD CONSTRAINT fk_review_padre
        FOREIGN KEY (id_review_padre) REFERENCES Reviews (id_review);

-- 2) Votos sobre una review (estilo Reddit: +1 / -1). Un voto por investigador.
CREATE TABLE IF NOT EXISTS Review_Votos (
    id_review       INT NOT NULL,
    id_investigador INT NOT NULL,
    valor           TINYINT NOT NULL,          -- 1 (up) | -1 (down)
    PRIMARY KEY (id_review, id_investigador),
    CONSTRAINT fk_voto_review
        FOREIGN KEY (id_review) REFERENCES Reviews (id_review),
    CONSTRAINT fk_voto_investigador
        FOREIGN KEY (id_investigador) REFERENCES Investigadores (id_investigador)
);

-- 3) Perfil del investigador: foto, biografía (hoja de vida) y CV en archivo.
ALTER TABLE Investigadores
    ADD COLUMN foto_perfil VARCHAR(300) NULL,
    ADD COLUMN bio TEXT NULL,
    ADD COLUMN cv_archivo VARCHAR(300) NULL;
