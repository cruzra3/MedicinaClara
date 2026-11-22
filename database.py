# Cargamos las herramientas de Python para ubicar y abrir la base de datos.
import sqlite3
from contextlib import closing
from pathlib import Path

# Guardamos la base junto al código, aunque la app se abra desde otra carpeta.
DATABASE_PATH = Path(__file__).resolve().with_name("medicinaclara.sqlite3")


def initialize_database(database_path=DATABASE_PATH):
    # Abrimos la base y reservamos la escritura para preparar la tabla una vez por turno.
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            # En una base nueva, creamos la tabla con espacio para el hash.
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS profiles (
                    id INTEGER PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    password_hash TEXT
                )
                """
            )

            # Si la tabla ya existía, añadimos el campo sin tocar sus registros.
            columns = connection.execute("PRAGMA table_info(profiles)").fetchall()
            if not any(column[1] == "password_hash" for column in columns):
                connection.execute("ALTER TABLE profiles ADD COLUMN password_hash TEXT")
