CREATE TABLE usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    contraseña_hash VARCHAR(255) NOT NULL
);

CREATE TABLE empresa (
    id_empresa INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    nombre_empresa VARCHAR(100) NOT NULL,
    fecha_registro DATE NOT NULL,
    presupuesto_mensual INT NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
);

CREATE TABLE categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    tipo_costo ENUM('FIJO', 'VARIABLE') NOT NULL,
    descripcion VARCHAR(150)
);

CREATE TABLE movimiento_financiero (
    id_movimiento INT AUTO_INCREMENT PRIMARY KEY,
    id_empresa INT NOT NULL,
    id_categoria INT NOT NULL,
    tipo ENUM('INGRESO', 'EGRESO') NOT NULL,
    monto DECIMAL(12,2) NOT NULL,
    fecha DATE NOT NULL,
    es_recurrente BOOLEAN NOT NULL DEFAULT FALSE,   
    descripcion VARCHAR(150),
    Foreign Key (id_empresa) REFERENCES empresa (id_empresa),
    Foreign Key (id_categoria) REFERENCES categoria (id_categoria),
    constraint chk_monto_positivo check (monto > 0)
);

CREATE TABLE proyeccion_financiera (
    id_proyeccion INT AUTO_INCREMENT PRIMARY KEY,
    id_empresa INT NOT NULL,
    fecha_calculo DATETIME DEFAULT CURRENT_TIMESTAMP,
    pendiente DECIMAL(12, 2) NOT NULL, -- Mide cuanto cambia Y cada vez que X sube 1.
    intercepto INT NOT NULL, -- Es el punto donde la recta corta el eje vertical, el valor de Y cuando x = 0
    punto_equilibrio INT NOT NULL, -- Cuando el punto de gasto es 0 cuando ni ganas ni pierdes.
    horizonte_meses INT NOT NULL, -- Cantidad de meses que el usuario quiere predecir (Max 12 meses, calculo ideal de 3 a 6 meses).
    FOREIGN KEY (id_empresa) REFERENCES empresa (id_empresa)
);

CREATE TABLE alerta_riesgo (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    id_proyeccion INT NOT NULL,
    nivel ENUM('medio', 'alto') NOT NULL,
    mensaje VARCHAR(255) NOT NULL,
    FOREIGN KEY (id_proyeccion) REFERENCES proyeccion_financiera (id_proyeccion)
);