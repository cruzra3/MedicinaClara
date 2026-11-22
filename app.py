# Cargamos Streamlit para mostrar la página en el navegador.
import streamlit as st

# Traemos las funciones para preparar la base y trabajar con las cuentas.
from database import (
    authenticate,
    create_profile,
    get_profile_name,
    initialize_database,
    update_profile_name,
)

# Definimos los mínimos que muestran y comprueban los formularios.
MIN_DISPLAY_NAME_LENGTH = 3
DISPLAY_NAME_HELP = f"Usa al menos {MIN_DISPLAY_NAME_LENGTH} caracteres."
MIN_PASSWORD_LENGTH = 8
MIN_USERNAME_LENGTH = 3


def show_login_form():
    # Pedimos las credenciales para iniciar sesión.
    with st.form("login", clear_on_submit=True):
        username = st.text_input("Usuario", key="login_username")
        password = st.text_input("Contraseña", type="password", key="login_password")
        login_submitted = st.form_submit_button("Entrar")

        # Guardamos el identificador en la sesión cuando las credenciales coinciden.
        if login_submitted:
            profile_id = authenticate(username, password)
            if profile_id is None:
                st.error("Usuario o contraseña incorrectos.")
            else:
                st.session_state["profile_id"] = profile_id
                st.rerun()


def show_register_form():
    # Pedimos el nombre visible al crear la cuenta.
    with st.form("register", clear_on_submit=True):
        username = st.text_input(
            "Usuario", key="register_username", help=f"Usa al menos {MIN_USERNAME_LENGTH} caracteres."
        )
        display_name = st.text_input(
            "Nombre visible", key="register_display_name", help=DISPLAY_NAME_HELP
        )
        password = st.text_input(
            "Contraseña",
            type="password",
            key="register_password",
            help=f"Usa al menos {MIN_PASSWORD_LENGTH} caracteres.",
        )
        register_submitted = st.form_submit_button("Crear cuenta")

        # Revisamos los datos y mostramos el resultado del registro.
        if register_submitted:
            display_name = display_name.strip()
            if len(display_name) < MIN_DISPLAY_NAME_LENGTH:
                st.error(f"El nombre visible debe tener al menos {MIN_DISPLAY_NAME_LENGTH} caracteres.")
            elif len(username.strip()) < MIN_USERNAME_LENGTH:
                st.error(f"El usuario debe tener al menos {MIN_USERNAME_LENGTH} caracteres.")
            elif len(password) < MIN_PASSWORD_LENGTH:
                st.error(f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
            elif create_profile(username, display_name, password):
                st.success("Cuenta creada. Ve a la pestaña Iniciar sesión para entrar.")
            else:
                st.error("Ese nombre de usuario ya está en uso.")


def show_profile(profile_id, display_name):
    # Mostramos el nombre guardado y dejamos que el usuario lo edite.
    st.subheader("Tu perfil")
    st.text(f"Nombre visible actual: {display_name}")
    with st.form("profile", clear_on_submit=True):
        new_name = st.text_input("Nuevo nombre visible", help=DISPLAY_NAME_HELP)
        save_submitted = st.form_submit_button("Guardar nombre")

    # Guardamos el cambio y volvemos a mostrar el nombre actualizado.
    if save_submitted:
        new_name = new_name.strip()
        if len(new_name) >= MIN_DISPLAY_NAME_LENGTH:
            update_profile_name(profile_id, new_name)
            st.rerun()
        st.error(f"El nombre visible debe tener al menos {MIN_DISPLAY_NAME_LENGTH} caracteres.")


# Ponemos el nombre en la pestaña y elegimos una columna para el contenido.
st.set_page_config(page_title="MedicinaClara", layout="centered")

# Preparamos la base de datos donde viven los perfiles.
initialize_database()

# Presentamos el propósito del proyecto y mostramos que es un prototipo.
st.title("MedicinaClara")
st.caption("Prototipo")
st.write(
    "Información sobre medicamentos en español sencillo para pacientes y cuidadores. "
    "El buscador estará disponible en una próxima etapa."
)

# Damos acceso directo a la fuente oficial de las fichas de medicamentos.
st.link_button("Consultar fichas en DailyMed", "https://dailymed.nlm.nih.gov/")

# Buscamos la cuenta activa y limpiamos la sesión si ya no existe.
profile_id = st.session_state.get("profile_id")
display_name = get_profile_name(profile_id) if profile_id is not None else None
if display_name is None:
    st.session_state.pop("profile_id", None)

# Usamos una pestaña para entrar o salir y otra para gestionar la cuenta.
login_tab, account_tab = st.tabs(["Iniciar sesión", "Crear cuenta"])
with login_tab:
    if display_name is None:
        show_login_form()
    else:
        st.write("Sesión iniciada.")
        if st.button("Cerrar sesión"):
            del st.session_state["profile_id"]
            st.rerun()

with account_tab:
    if display_name is None:
        show_register_form()
    else:
        show_profile(profile_id, display_name)
