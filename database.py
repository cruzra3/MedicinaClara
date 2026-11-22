# Cargamos las herramientas para usar SQLite y proteger las contraseñas.
import hashlib
import hmac
import secrets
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
                    password_hash TEXT,
                    username TEXT
                )
                """
            )

            # Si la tabla ya existía, añadimos el campo sin tocar sus registros.
            columns = connection.execute("PRAGMA table_info(profiles)").fetchall()
            if not any(column[1] == "password_hash" for column in columns):
                connection.execute("ALTER TABLE profiles ADD COLUMN password_hash TEXT")
            if not any(column[1] == "username" for column in columns):
                connection.execute("ALTER TABLE profiles ADD COLUMN username TEXT")

            # SQLite evita que dos cuentas tengan el mismo usuario.
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS profiles_username_unique ON profiles (username)"
            )


def _derive_password_hash(password, salt):
    # Convertimos la contraseña en un valor difícil de adivinar usando un dato aleatorio.
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 600_000)


def create_profile(username, display_name, password, database_path=DATABASE_PATH):
    # Guardamos el valor aleatorio y el hash para poder comprobar la contraseña después.
    salt = secrets.token_bytes(16)
    password_hash = f"{salt.hex()}:{_derive_password_hash(password, salt).hex()}"
    with closing(sqlite3.connect(database_path)) as connection, connection:
        result = connection.execute(
            """
            INSERT INTO profiles (username, display_name, password_hash) VALUES (?, ?, ?)
            ON CONFLICT(username) DO NOTHING
            """,
            (username.strip().casefold(), display_name, password_hash),
        )
        return result.rowcount == 1


def authenticate(username, password, database_path=DATABASE_PATH):
    # Buscamos la cuenta por su nombre de usuario.
    with closing(sqlite3.connect(database_path)) as connection:
        profile = connection.execute(
            "SELECT id, password_hash FROM profiles WHERE username = ?",
            (username.strip().casefold(),),
        ).fetchone()

    # Comparamos el hash calculado con el guardado y devolvemos el identificador si coincide.
    if profile and profile[1]:
        salt, expected_hash = profile[1].split(":")
        submitted_hash = _derive_password_hash(password, bytes.fromhex(salt))
        if hmac.compare_digest(submitted_hash, bytes.fromhex(expected_hash)):
            return profile[0]
    return None


def get_profile_name(profile_id, database_path=DATABASE_PATH):
    # Leemos el nombre visible de la cuenta seleccionada.
    with closing(sqlite3.connect(database_path)) as connection:
        profile = connection.execute(
            "SELECT display_name FROM profiles WHERE id = ?", (profile_id,)
        ).fetchone()
    return profile[0] if profile else None


def update_profile_name(profile_id, display_name, database_path=DATABASE_PATH):
    # Guardamos el nuevo nombre en el perfil de la sesión.
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute(
            "UPDATE profiles SET display_name = ? WHERE id = ?", (display_name, profile_id)
        )
