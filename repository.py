from __future__ import annotations

import os

import mysql.connector
from dotenv import load_dotenv

from transaction import Transaccion

load_dotenv()


class TransactionRepository:
    """Gestiona la persistencia del historial en MySQL."""

    def _conectar(self):
        variables = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME")
        faltantes = [v for v in variables if not os.getenv(v)]
        if faltantes:
            raise RuntimeError(
                "Falta configurar en el archivo .env: " + ", ".join(faltantes)
            )
        return mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
        )

    def cargar(self) -> list[Transaccion]:
        try:
            conexion = self._conectar()
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "SELECT t.tipo, t.monto, c.nombre, t.fecha "
                    "FROM transaccion t "
                    "JOIN categoria c ON c.idcategoria = t.idcategoria "
                    "ORDER BY t.fecha"
                )
                filas = cursor.fetchall()
                return [
                    Transaccion(tipo=tipo, monto=monto, categoria=categoria, fecha=fecha)
                    for tipo, monto, categoria, fecha in filas
                ]
            finally:
                conexion.close()
        except mysql.connector.Error as e:
            raise RuntimeError(f"Error al leer el historial: {e}") from e

    def agregar(self, transaccion: Transaccion) -> None:
        conexion = None
        try:
            conexion = self._conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT idcategoria FROM categoria WHERE nombre = %s",
                (transaccion.categoria,),
            )
            fila = cursor.fetchone()

            if fila is None:
                cursor.execute(
                    "INSERT INTO categoria (nombre) VALUES (%s)",
                    (transaccion.categoria,),
                )
                id_cat = cursor.lastrowid
            else:
                id_cat = fila[0]

            cursor.execute(
                "INSERT INTO transaccion (tipo, monto, fecha, idcategoria) "
                "VALUES (%s, %s, %s, %s)",
                (transaccion.tipo, transaccion.monto, transaccion.fecha, id_cat),
            )
            conexion.commit()
        except mysql.connector.Error as e:
            if conexion is not None:
                conexion.rollback()
            raise RuntimeError(f"Error al guardar la transacción: {e}") from e
        finally:
            if conexion is not None:
                conexion.close()