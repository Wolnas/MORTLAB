-- MORTLAB · Migración: tabla Proyecto_Invitaciones
-- Base de datos existente: BASE_DATOS_1 (NO ejecutar CREATE DATABASE)
--
-- Invitaciones para unirse al equipo de un proyecto (Metodo_Cientifico). A
-- diferencia de Proyecto_Equipo (membresía efectiva), aquí viven las invitaciones
-- pendientes que el invitado acepta o rechaza desde su "campana". Al aceptar, se
-- inserta la fila correspondiente en Proyecto_Equipo con rol 'miembro'.

CREATE TABLE IF NOT EXISTS Proyecto_Invitaciones (
    id_invitacion   INT PRIMARY KEY AUTO_INCREMENT,
    id_metodo       INT NOT NULL,
    id_investigador INT NOT NULL,                 -- invitado
    id_invitador    INT NOT NULL,                 -- quien envía la invitación
    estado          ENUM('pendiente','aceptada','rechazada') NOT NULL DEFAULT 'pendiente',
    fecha           DATETIME NOT NULL,
    CONSTRAINT fk_pinv_metodo
        FOREIGN KEY (id_metodo) REFERENCES Metodo_Cientifico (id_metodo),
    CONSTRAINT fk_pinv_investigador
        FOREIGN KEY (id_investigador) REFERENCES Investigadores (id_investigador),
    CONSTRAINT fk_pinv_invitador
        FOREIGN KEY (id_invitador) REFERENCES Investigadores (id_investigador)
);
