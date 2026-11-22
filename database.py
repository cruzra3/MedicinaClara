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


def _encode_password(password):
    # Guardamos el valor aleatorio y el hash para poder comprobar la contraseña después.
    salt = secrets.token_bytes(16)
    return f"{salt.hex()}:{_derive_password_hash(password, salt).hex()}"


def _password_matches(password, stored_hash):
    # Repetimos el cálculo con el valor aleatorio guardado y comparamos el resultado.
    salt, expected_hash = stored_hash.split(":")
    submitted_hash = _derive_password_hash(password, bytes.fromhex(salt))
    return hmac.compare_digest(submitted_hash, bytes.fromhex(expected_hash))


def create_profile(username, display_name, password, database_path=DATABASE_PATH):
    # Guardamos la cuenta con el hash de la contraseña.
    password_hash = _encode_password(password)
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
    if profile and profile[1] and _password_matches(password, profile[1]):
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


def change_password(profile_id, current_password, new_password, database_path=DATABASE_PATH):
    # Leemos el hash de la cuenta activa y comprobamos la contraseña actual.
    with closing(sqlite3.connect(database_path)) as connection, connection:
        profile = connection.execute(
            "SELECT password_hash FROM profiles WHERE id = ?", (profile_id,)
        ).fetchone()
        if not profile or not profile[0] or not _password_matches(current_password, profile[0]):
            return False

        # Guardamos el nuevo hash solo si nadie cambió la contraseña mientras la comprobábamos.
        result = connection.execute(
            "UPDATE profiles SET password_hash = ? WHERE id = ? AND password_hash = ?",
            (_encode_password(new_password), profile_id, profile[0]),
        )
        return result.rowcount == 1
