
MySQL Workbench.
Creación de la base de datos
-- ====================================================================
-- MORTLAB - Script completo de base de datos
-- Motor: MySQL 8 - 17 tablas en 6 fases
-- ====================================================================
CREATE DATABASE IF NOT EXISTS BASE_DATOS_1
 CHARACTER SET utf8mb4
 COLLATE utf8mb4_unicode_ci;
USE BASE_DATOS_1;
MORTLAB — Documentación y script de base de datos Página 3
FASE 1 — NÚCLEO
Estas tres tablas son la base de todo el sistema. Ramas_Cientificas funciona como el eje del modelo: casi todo el
contenido (proyectos, papers, fuentes, noticias) se clasifica bajo una rama. Investigadores almacena a los
usuarios del sistema, e Investigador_Campo conecta a ambos.
Ramas_Cientificas
Catálogo jerárquico de áreas y disciplinas científicas. Es autorreferenciada mediante id_rama_padre, lo que
permite representar subramas de profundidad arbitraria (por ejemplo, Informática -> Inteligencia Artificial ->
Aprendizaje Automático). Por su carácter autorreferenciado, el modelo es agnóstico a la disciplina: no asume de
antemano qué campos científicos existen.
CREATE TABLE Ramas_Cientificas (
 id_rama INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(100) NOT NULL,
 descripcion TEXT,
 id_rama_padre INT DEFAULT NULL,
 nivel TINYINT DEFAULT 1,
 activo BOOLEAN DEFAULT TRUE,
 FOREIGN KEY (id_rama_padre)
 REFERENCES Ramas_Cientificas(id_rama)
);
Investigadores
Usuarios del sistema. Guarda los datos de autenticación (email y password_hash con hash bcrypt) y de perfil
(foto_perfil, bio, cv_archivo). El campo rol distingue el nivel académico básico del investigador (estudiante,
investigador, tutor, PI), usado por ejemplo en el flujo de aprobación de Papers.
A VALIDAR
foto_perfil, bio y cv_archivo no quedaron registrados en el historial de conversación como un ALTER TABLE explícito; se
incluyen aquí porque son visibles en el diagrama EER compartido. Vale la pena confirmar que los nombres y tamaños
coincidan exactamente con tu definición en Workbench.
CREATE TABLE Investigadores (
 id_investigador INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(100) NOT NULL,
 apellido VARCHAR(100) NOT NULL,
 email VARCHAR(150) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL,
 rol ENUM('estudiante','investigador',
 'tutor','PI') NOT NULL,
 institucion VARCHAR(200),
 fecha_ingreso DATE DEFAULT (CURRENT_DATE),
 activo BOOLEAN DEFAULT TRUE,
 foto_perfil VARCHAR(300),
 bio TEXT,
 cv_archivo VARCHAR(300)
);
MORTLAB — Documentación y script de base de datos Página 4
Investigador_Campo
Tabla puente N:M entre Investigadores y Ramas_Cientificas. Registra a qué ramas científicas pertenece o está
suscrito cada investigador; es la que se consulta, por ejemplo, para saber qué campos seleccionó un investigador
tras registrarse.
CREATE TABLE Investigador_Campo (
 id_investigador INT NOT NULL,
 id_rama INT NOT NULL,
 PRIMARY KEY (id_investigador, id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama)
);
MORTLAB — Documentación y script de base de datos Página 5
FASE 2 — ROLES Y PERMISOS
Sistema de permisos independiente del campo rol de Investigadores. Mientras rol distingue el nivel académico
(estudiante, tutor, PI...), Roles/Investigador_Rol controla qué puede hacer cada usuario dentro de la plataforma
(crear, editar, solo ver).
Roles
Catálogo de roles de acceso al sistema: admin (acceso total), editor (puede subir y editar contenido propio) y lector
(solo puede visualizar).
CREATE TABLE Roles (
 id_rol INT PRIMARY KEY AUTO_INCREMENT,
 nombre ENUM('admin','editor','lector') NOT NULL,
 descripcion TEXT
);
Investigador_Rol
Tabla puente N:M entre Investigadores y Roles. Permite asignar uno o más roles de acceso a cada investigador.
CREATE TABLE Investigador_Rol (
 id_investigador INT NOT NULL,
 id_rol INT NOT NULL,
 PRIMARY KEY (id_investigador, id_rol),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_rol)
 REFERENCES Roles(id_rol)
);
MORTLAB — Documentación y script de base de datos Página 6
FASE 3 — PROYECTOS Y TRABAJO EN EQUIPO
Estas cuatro tablas modelan el método científico como un proyecto colaborativo: Metodo_Cientifico es la ficha
del proyecto, Proyecto_Equipo define quién lo integra, Proyecto_Invitaciones gestiona cómo se suman nuevos
miembros, y Metodo_Documentos guarda sus avances.
Metodo_Cientifico
Representa un proyecto de investigación en curso. Da seguimiento a su fase dentro del método científico
(observación -> hipótesis -> experimento -> resultados -> conclusión) y a su estado general (en_curso, pausado,
completado). Cumple una doble función en MORTLAB: como ficha personal del equipo y como entrada del foro
de semilleros, donde otros investigadores pueden dejar Reviews.
CREATE TABLE Metodo_Cientifico (
 id_metodo INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 descripcion TEXT,
 fase_actual ENUM('observacion','hipotesis',
 'experimento','resultados',
 'conclusion') DEFAULT 'observacion',
 estado ENUM('en_curso','pausado',
 'completado') DEFAULT 'en_curso',
 fecha_inicio DATE DEFAULT (CURRENT_DATE),
 fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
 ON UPDATE CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
Proyecto_Equipo
Tabla puente N:M entre Metodo_Cientifico e Investigadores. Define el equipo de cada proyecto, distinguiendo
entre líder (quien lo creó) y miembro (quien se unió después).
CREATE TABLE Proyecto_Equipo (
 id_metodo INT NOT NULL,
 id_investigador INT NOT NULL,
 rol_en_equipo ENUM('lider','miembro') DEFAULT 'miembro',
 fecha_union DATETIME DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY (id_metodo, id_investigador),
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
MORTLAB — Documentación y script de base de datos Página 7
Proyecto_Invitaciones
Registra las invitaciones para unirse al equipo de un proyecto. id_investigador es el investigador invitado y
id_invitador es quien envía la invitación (ambos hacen referencia a Investigadores). El campo estado sigue el flujo
pendiente -> aceptada / rechazada; al aceptarse, el backend debe insertar el registro correspondiente en
Proyecto_Equipo.
A VALIDAR
Esta tabla no aparece en el historial de la conversación, por lo que los valores del ENUM estado
(pendiente/aceptada/rechazada) son una propuesta consistente con el resto del esquema y no un valor confirmado. Ajusta
los literales si tu definición en Workbench usa otros nombres.
CREATE TABLE Proyecto_Invitaciones (
 id_invitacion INT PRIMARY KEY AUTO_INCREMENT,
 id_metodo INT NOT NULL,
 id_investigador INT NOT NULL,
 id_invitador INT NOT NULL,
 estado ENUM('pendiente','aceptada',
 'rechazada') DEFAULT 'pendiente',
 fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_invitador)
 REFERENCES Investigadores(id_investigador)
);
Metodo_Documentos
Avances, archivos e enlaces asociados a un proyecto (Metodo_Cientifico), clasificados por tipo: avance,
documento, imagen, enlace u otro.
CREATE TABLE Metodo_Documentos (
 id_documento INT PRIMARY KEY AUTO_INCREMENT,
 id_metodo INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 descripcion TEXT,
 tipo ENUM('avance','documento','imagen',
 'enlace','otro') DEFAULT 'avance',
 archivo VARCHAR(300),
 url TEXT,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo)
);
MORTLAB — Documentación y script de base de datos Página 8
FASE 4 — PUBLICACIONES
Papers son los trabajos de investigación formales del laboratorio. Paper_Citaciones construye, a partir de ellos,
una red de citaciones internas.
Papers
Trabajos de investigación formales. Incluye un flujo de publicación basado en el rol del autor: si quien sube el
paper es tutor o PI, se publica de inmediato; si es estudiante o investigador, queda pendiente hasta que un tutor o
PI lo apruebe mediante una Review (estado_publicacion: pendiente, publicado, rechazado).
CREATE TABLE Papers (
 id_paper INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 resumen TEXT,
 autores TEXT,
 doi VARCHAR(150),
 url TEXT,
 archivo VARCHAR(300),
 fecha_publicacion DATE,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 estado_publicacion ENUM('pendiente','publicado',
 'rechazado') DEFAULT 'pendiente',
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
Paper_Citaciones
Tabla autorreferenciada N:M sobre Papers: registra qué papers internos del laboratorio se citan entre sí. Permite
construir el grafo de citaciones del lab (qué investigaciones se apoyan mutuamente y cuáles son las más
influyentes) con una simple consulta JOIN.
CREATE TABLE Paper_Citaciones (
 id_paper_origen INT NOT NULL,
 id_paper_citado INT NOT NULL,
 PRIMARY KEY (id_paper_origen, id_paper_citado),
 FOREIGN KEY (id_paper_origen)
 REFERENCES Papers(id_paper),
 FOREIGN KEY (id_paper_citado)
 REFERENCES Papers(id_paper)
);
MORTLAB — Documentación y script de base de datos Página 9
FASE 5 — REVISIÓN POR PARES
Reviews permite que otros investigadores opinen y evalúen tanto Papers como proyectos (Metodo_Cientifico), con
respuestas anidadas. Review_Votos añade una capa simple de votación sobre esas revisiones.
Reviews
Comentario o evaluación sobre un Paper o un Proyecto (Metodo_Cientifico) — nunca sobre ambos a la vez, regla
impuesta por el CHECK chk_review_target. id_review_padre permite respuestas anidadas, formando un hilo de
conversación bajo cada revisión raíz.
A VALIDAR
id_review_padre (respuestas anidadas) no aparece en el historial de conversación; se reconstruye a partir del diagrama
EER. El resto de la tabla sí está confirmado: id_paper/id_metodo nulables con el CHECK chk_review_target fueron un
ajuste explícito que hicimos juntos.
CREATE TABLE Reviews (
 id_review INT PRIMARY KEY AUTO_INCREMENT,
 id_paper INT NULL,
 id_metodo INT NULL,
 id_investigador INT NOT NULL,
 id_review_padre INT NULL,
 comentario TEXT,
 estado ENUM('pendiente','aprobado',
 'con_observaciones',
 'rechazado') DEFAULT 'pendiente',
 fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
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
MORTLAB — Documentación y script de base de datos Página 10
Review_Votos
Tabla puente N:M entre Reviews e Investigadores para votar la utilidad de una revisión (similar a un sistema de
me gusta / no me gusta).
A VALIDAR
Tampoco aparece en el historial de conversación. valor TINYINT se modela aquí como +1 / -1 (voto positivo o negativo); si
en tu diseño original usaste otra escala (por ejemplo 1 a 5), solo necesitas ajustar el CHECK chk_voto_valor.
CREATE TABLE Review_Votos (
 id_review INT NOT NULL,
 id_investigador INT NOT NULL,
 valor TINYINT NOT NULL,
 PRIMARY KEY (id_review, id_investigador),
 FOREIGN KEY (id_review)
 REFERENCES Reviews(id_review),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 CONSTRAINT chk_voto_valor CHECK (valor IN (-1, 1))
);
MORTLAB — Documentación y script de base de datos Página 11
FASE 6 — DIVULGACIÓN Y EVENTOS
Fuentes y Noticias son contenido de divulgación asociado a una rama científica. Eventos y Evento_Participacion
registran la presencia del laboratorio en congresos, seminarios y conferencias.
Fuentes
Bibliografía de referencia (libros, artículos, sitios web, tesis, revistas) asociada a una rama científica. La autoría de
un investigador del laboratorio es opcional, ya que muchas fuentes son de terceros.
CREATE TABLE Fuentes (
 id_fuente INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT,
 titulo VARCHAR(300) NOT NULL,
 tipo ENUM('libro','articulo','sitio_web',
 'tesis','revista','otro') NOT NULL,
 autores TEXT,
 editorial VARCHAR(200),
 anio YEAR,
 isbn VARCHAR(20),
 url TEXT,
 archivo VARCHAR(300),
 descripcion TEXT,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
Noticias
Contenido informativo y de divulgación asociado a una rama científica, publicado por un investigador del
laboratorio (novedades del área, anuncios, etc.).
CREATE TABLE Noticias (
 id_noticia INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 contenido TEXT,
 fuente VARCHAR(300),
 url TEXT,
 imagen VARCHAR(300),
 fecha_publicacion DATE,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
MORTLAB — Documentación y script de base de datos Página 12
Eventos
Congresos, seminarios, conferencias o talleres relevantes para la actividad científica del laboratorio.
A VALIDAR
La columna foto no quedó registrada como un ALTER TABLE explícito en el historial; se incluye porque es visible en el
diagrama EER compartido.
CREATE TABLE Eventos (
 id_evento INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(300) NOT NULL,
 tipo ENUM('congreso','seminario','conferencia',
 'taller','otro') NOT NULL,
 lugar VARCHAR(200),
 fecha_inicio DATE,
 fecha_fin DATE,
 url TEXT,
 foto VARCHAR(300),
 descripcion TEXT
);
Evento_Participacion
Tabla puente N:M entre Eventos e Investigadores. Registra el rol de participación de cada investigador (ponente,
asistente, organizador) y, opcionalmente, qué paper presentó en ese evento.
CREATE TABLE Evento_Participacion (
 id_participacion INT PRIMARY KEY AUTO_INCREMENT,
 id_evento INT NOT NULL,
 id_investigador INT NOT NULL,
 id_paper INT,
 rol_en_evento ENUM('ponente','asistente',
 'organizador') DEFAULT 'ponente',
 FOREIGN KEY (id_evento)
 REFERENCES Eventos(id_evento),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_paper)
 REFERENCES Papers(id_paper)
);
MORTLAB — Documentación y script de base de datos Página 13
Anexo — Script completo
El siguiente bloque reúne, en el orden correcto de dependencias (claves foráneas primero), todas las sentencias
anteriores en un solo script listo para ejecutar.
FASE 1 — NÚCLEO
CREATE TABLE Ramas_Cientificas (
 id_rama INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(100) NOT NULL,
 descripcion TEXT,
 id_rama_padre INT DEFAULT NULL,
 nivel TINYINT DEFAULT 1,
 activo BOOLEAN DEFAULT TRUE,
 FOREIGN KEY (id_rama_padre)
 REFERENCES Ramas_Cientificas(id_rama)
);
CREATE TABLE Investigadores (
 id_investigador INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(100) NOT NULL,
 apellido VARCHAR(100) NOT NULL,
 email VARCHAR(150) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL,
 rol ENUM('estudiante','investigador',
 'tutor','PI') NOT NULL,
 institucion VARCHAR(200),
 fecha_ingreso DATE DEFAULT (CURRENT_DATE),
 activo BOOLEAN DEFAULT TRUE,
 foto_perfil VARCHAR(300),
 bio TEXT,
 cv_archivo VARCHAR(300)
);
CREATE TABLE Investigador_Campo (
 id_investigador INT NOT NULL,
 id_rama INT NOT NULL,
 PRIMARY KEY (id_investigador, id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama)
);
FASE 2 — ROLES Y PERMISOS
CREATE TABLE Roles (
 id_rol INT PRIMARY KEY AUTO_INCREMENT,
 nombre ENUM('admin','editor','lector') NOT NULL,
 descripcion TEXT
);
MORTLAB — Documentación y script de base de datos Página 14
CREATE TABLE Investigador_Rol (
 id_investigador INT NOT NULL,
 id_rol INT NOT NULL,
 PRIMARY KEY (id_investigador, id_rol),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_rol)
 REFERENCES Roles(id_rol)
);
FASE 3 — PROYECTOS Y TRABAJO EN EQUIPO
CREATE TABLE Metodo_Cientifico (
 id_metodo INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 descripcion TEXT,
 fase_actual ENUM('observacion','hipotesis',
 'experimento','resultados',
 'conclusion') DEFAULT 'observacion',
 estado ENUM('en_curso','pausado',
 'completado') DEFAULT 'en_curso',
 fecha_inicio DATE DEFAULT (CURRENT_DATE),
 fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
 ON UPDATE CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
CREATE TABLE Proyecto_Equipo (
 id_metodo INT NOT NULL,
 id_investigador INT NOT NULL,
 rol_en_equipo ENUM('lider','miembro') DEFAULT 'miembro',
 fecha_union DATETIME DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY (id_metodo, id_investigador),
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
CREATE TABLE Proyecto_Invitaciones (
 id_invitacion INT PRIMARY KEY AUTO_INCREMENT,
 id_metodo INT NOT NULL,
 id_investigador INT NOT NULL,
 id_invitador INT NOT NULL,
 estado ENUM('pendiente','aceptada',
 'rechazada') DEFAULT 'pendiente',
 fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_invitador)
 REFERENCES Investigadores(id_investigador)
);
MORTLAB — Documentación y script de base de datos Página 15
CREATE TABLE Metodo_Documentos (
 id_documento INT PRIMARY KEY AUTO_INCREMENT,
 id_metodo INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 descripcion TEXT,
 tipo ENUM('avance','documento','imagen',
 'enlace','otro') DEFAULT 'avance',
 archivo VARCHAR(300),
 url TEXT,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_metodo)
 REFERENCES Metodo_Cientifico(id_metodo)
);
FASE 4 — PUBLICACIONES
CREATE TABLE Papers (
 id_paper INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 resumen TEXT,
 autores TEXT,
 doi VARCHAR(150),
 url TEXT,
 archivo VARCHAR(300),
 fecha_publicacion DATE,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 estado_publicacion ENUM('pendiente','publicado',
 'rechazado') DEFAULT 'pendiente',
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
CREATE TABLE Paper_Citaciones (
 id_paper_origen INT NOT NULL,
 id_paper_citado INT NOT NULL,
 PRIMARY KEY (id_paper_origen, id_paper_citado),
 FOREIGN KEY (id_paper_origen)
 REFERENCES Papers(id_paper),
 FOREIGN KEY (id_paper_citado)
 REFERENCES Papers(id_paper)
);
FASE 5 — REVISIÓN POR PARES
MORTLAB — Documentación y script de base de datos Página 16
CREATE TABLE Reviews (
 id_review INT PRIMARY KEY AUTO_INCREMENT,
 id_paper INT NULL,
 id_metodo INT NULL,
 id_investigador INT NOT NULL,
 id_review_padre INT NULL,
 comentario TEXT,
 estado ENUM('pendiente','aprobado',
 'con_observaciones',
 'rechazado') DEFAULT 'pendiente',
 fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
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
 id_review INT NOT NULL,
 id_investigador INT NOT NULL,
 valor TINYINT NOT NULL,
 PRIMARY KEY (id_review, id_investigador),
 FOREIGN KEY (id_review)
 REFERENCES Reviews(id_review),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 CONSTRAINT chk_voto_valor CHECK (valor IN (-1, 1))
);
FASE 6 — DIVULGACIÓN Y EVENTOS
CREATE TABLE Fuentes (
 id_fuente INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT,
 titulo VARCHAR(300) NOT NULL,
 tipo ENUM('libro','articulo','sitio_web',
 'tesis','revista','otro') NOT NULL,
 autores TEXT,
 editorial VARCHAR(200),
 anio YEAR,
 isbn VARCHAR(20),
 url TEXT,
 archivo VARCHAR(300),
 descripcion TEXT,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
MORTLAB — Documentación y script de base de datos Página 17
CREATE TABLE Noticias (
 id_noticia INT PRIMARY KEY AUTO_INCREMENT,
 id_rama INT NOT NULL,
 id_investigador INT NOT NULL,
 titulo VARCHAR(300) NOT NULL,
 contenido TEXT,
 fuente VARCHAR(300),
 url TEXT,
 imagen VARCHAR(300),
 fecha_publicacion DATE,
 fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (id_rama)
 REFERENCES Ramas_Cientificas(id_rama),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador)
);
CREATE TABLE Eventos (
 id_evento INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(300) NOT NULL,
 tipo ENUM('congreso','seminario','conferencia',
 'taller','otro') NOT NULL,
 lugar VARCHAR(200),
 fecha_inicio DATE,
 fecha_fin DATE,
 url TEXT,
 foto VARCHAR(300),
 descripcion TEXT
);
CREATE TABLE Evento_Participacion (
 id_participacion INT PRIMARY KEY AUTO_INCREMENT,
 id_evento INT NOT NULL,
 id_investigador INT NOT NULL,
 id_paper INT,
 rol_en_evento ENUM('ponente','asistente',
 'organizador') DEFAULT 'ponente',
 FOREIGN KEY (id_evento)
 REFERENCES Eventos(id_evento),
 FOREIGN KEY (id_investigador)
 REFERENCES Investigadores(id_investigador),
 FOREIGN KEY (id_paper)
 REFERENCES Papers(id_paper)
);
