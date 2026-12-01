# Título: Manejador de Persistencia Relacional en SQLite
# Autor: José Carlos Isaí Huitrón Barrón
# Fecha: 2026-12-01
# Descripción: Gestión normalizada de nodos y conexiones con sqlite3 y pandas.

import sqlite3
from typing import List, Tuple

import pandas as pd

from grafos import Grafo


class ErrorIntegridadBD(Exception):
    """Excepción para violaciones de restricciones de integridad en SQLite."""


class ErrorOperacionBD(Exception):
    """Excepción para fallos operativos de conexión o consulta en SQLite."""


class DBHandler:
    """Administra las operaciones CRUD y consultas JOIN en SQLite."""

    def __init__(self, db_path: str = "nodos.db") -> None:
        """Inicializa la ruta de la BD y garantiza el esquema relacional."""
        self.db_path: str = db_path
        self.crear_tablas()

    def _conectar(self) -> sqlite3.Connection:
        """Crea una conexión SQLite con llaves foráneas activadas."""
        conexion = sqlite3.connect(self.db_path)
        conexion.execute("PRAGMA foreign_keys = ON;")
        return conexion

    def crear_tablas(self) -> None:
        """Crea las tablas normalizadas 'nodos' y 'conexiones'."""
        query_nodos = """
        CREATE TABLE IF NOT EXISTS nodos (
            id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        );
        """
        query_conexiones = """
        CREATE TABLE IF NOT EXISTS conexiones (
            id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
            id_origen INTEGER NOT NULL,
            id_destino INTEGER NOT NULL,
            peso REAL NOT NULL CHECK(peso > 0),
            FOREIGN KEY (id_origen) REFERENCES nodos(id_nodo)
                ON DELETE CASCADE,
            FOREIGN KEY (id_destino) REFERENCES nodos(id_nodo)
                ON DELETE CASCADE
        );
        """
        try:
            with self._conectar() as conn:
                cursor = conn.cursor()
                cursor.execute(query_nodos)
                cursor.execute(query_conexiones)
                conn.commit()
        except sqlite3.OperationalError as err:
            raise ErrorOperacionBD(
                f"Error operativo al crear tablas en SQLite: {err}"
            ) from err
        except sqlite3.DatabaseError as err:
            raise ErrorOperacionBD(
                f"Error estructural de base de datos al crear tablas: {err}"
            ) from err

    def _obtener_o_insertar_nodo(
        self, cursor: sqlite3.Cursor, nombre_nodo: str
    ) -> int:
        """Busca el id_nodo por nombre o lo inserta si aún no existe."""
        cursor.execute(
            "SELECT id_nodo FROM nodos WHERE nombre = ?;",
            (nombre_nodo,),
        )
        resultado = cursor.fetchone()
        if resultado is not None:
            return int(resultado[0])

        cursor.execute(
            "INSERT INTO nodos (nombre) VALUES (?);",
            (nombre_nodo,),
        )
        return int(cursor.lastrowid)

    def guardar_conexion(
        self, origen: str, destino: str, peso: float
    ) -> None:
        """Valida e inserta una conexión normalizada en SQLite."""
        orig_limpio = origen.strip()
        dest_limpio = destino.strip()

        if not orig_limpio or not dest_limpio:
            raise ValueError("Debes ingresar tanto el origen como el destino.")
        if orig_limpio == dest_limpio:
            raise ValueError(
                "El nodo de origen y destino no pueden ser iguales."
            )
        if peso <= 0:
            raise ValueError("El peso debe ser un número mayor a cero.")

        try:
            with self._conectar() as conn:
                cursor = conn.cursor()
                id_origen = self._obtener_o_insertar_nodo(cursor, orig_limpio)
                id_destino = self._obtener_o_insertar_nodo(
                    cursor, dest_limpio
                )

                query_insert = """
                INSERT INTO conexiones (id_origen, id_destino, peso)
                VALUES (?, ?, ?);
                """
                cursor.execute(
                    query_insert, (id_origen, id_destino, float(peso))
                )
                conn.commit()
        except sqlite3.IntegrityError as err:
            raise ErrorIntegridadBD(
                f"Error de integridad al guardar la conexión: {err}"
            ) from err
        except sqlite3.OperationalError as err:
            raise ErrorOperacionBD(
                f"Error operativo al guardar la conexión: {err}"
            ) from err

    def obtener_conexiones_join(self) -> List[Tuple[str, str, float]]:
        """Consulta las conexiones mediante INNER JOIN para armar el grafo."""
        query_join = """
        SELECT
            n1.nombre AS origen,
            n2.nombre AS destino,
            c.peso AS peso
        FROM conexiones c
        INNER JOIN nodos n1 ON c.id_origen = n1.id_nodo
        INNER JOIN nodos n2 ON c.id_destino = n2.id_nodo
        ORDER BY c.id_conexion ASC;
        """
        try:
            with self._conectar() as conn:
                cursor = conn.cursor()
                cursor.execute(query_join)
                filas = cursor.fetchall()
                return [(str(f[0]), str(f[1]), float(f[2])) for f in filas]
        except sqlite3.OperationalError as err:
            raise ErrorOperacionBD(
                f"Error operativo al consultar las conexiones: {err}"
            ) from err
        except ValueError as err:
            raise ErrorOperacionBD(
                f"Error de conversión de datos al leer conexiones: {err}"
            ) from err

    def obtener_dataframe_conexiones(self) -> pd.DataFrame:
        """Retorna un DataFrame de pandas con los tramos mediante JOIN."""
        query_df = """
        SELECT
            c.id_conexion AS ID,
            n1.nombre AS Origen,
            n2.nombre AS Destino,
            c.peso AS Peso
        FROM conexiones c
        INNER JOIN nodos n1 ON c.id_origen = n1.id_nodo
        INNER JOIN nodos n2 ON c.id_destino = n2.id_nodo
        ORDER BY c.id_conexion ASC;
        """
        try:
            with self._conectar() as conn:
                return pd.read_sql_query(query_df, conn)
        except sqlite3.OperationalError as err:
            raise ErrorOperacionBD(
                f"Error operativo al generar la tabla de conexiones: {err}"
            ) from err
        except pd.errors.DatabaseError as err:
            raise ErrorOperacionBD(
                f"Error de pandas al procesar la consulta SQL: {err}"
            ) from err

    def cargar_grafo_desde_bd(self) -> Grafo:
        """Construye y retorna una instancia de Grafo desde SQLite."""
        grafo = Grafo()
        for origen, destino, peso in self.obtener_conexiones_join():
            grafo.agregar_arista(origen, destino, peso)
        return grafo

    def poblar_datos_prueba(self) -> None:
        """Inserta registros de prueba iniciales si la BD está vacía."""
        if not self.obtener_conexiones_join():
            ejemplos = [
                ("CUGDL", "CUCEI", 8.5),
                ("CUCEI", "CUCS", 4.2),
                ("CUGDL", "CUCEA", 11.0),
                ("CUCEA", "CUCSH", 3.5),
                ("CUCSH", "CUCS", 5.0),
            ]
            for origen, destino, peso in ejemplos:
                self.guardar_conexion(origen, destino, peso)
