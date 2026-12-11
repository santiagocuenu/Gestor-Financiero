CREATE DATABASE IF NOT EXISTS gestor_financiero DEFAULT CHARACTER SET utf8mb4;
USE gestor_financiero;

CREATE TABLE IF NOT EXISTS categoria (
  idcategoria INT NOT NULL AUTO_INCREMENT,
  nombre VARCHAR(45) NOT NULL,
  PRIMARY KEY (idcategoria),
  UNIQUE INDEX Nombre_UNIQUE (nombre),
  CONSTRAINT check_categoria_nombre_no_vacio CHECK (CHAR_LENGTH(TRIM(nombre)) > 0)
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS transaccion (
  idtransaccion INT NOT NULL AUTO_INCREMENT,
  tipo ENUM('Ingreso', 'Gasto') NOT NULL,
  monto DECIMAL(12,2) NOT NULL,
  fecha DATETIME NOT NULL,
  idcategoria INT NOT NULL,
  PRIMARY KEY (idtransaccion),
  INDEX fk_transaccion_categoria_idx (idcategoria),
  CONSTRAINT fk_transaccion_categoria
    FOREIGN KEY (idcategoria) REFERENCES categoria (idcategoria)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT check_transaccion_monto_positivo CHECK (monto > 0)
) ENGINE = InnoDB;