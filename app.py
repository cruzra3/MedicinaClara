# Cargamos Streamlit para mostrar la página en el navegador.
import streamlit as st

# Traemos la función que busca fichas en DailyMed.
from dailymed import RESULT_LIMIT, search_labels

# Traemos las funciones para preparar la base y trabajar con las cuentas.
from database import (
    authenticate,
    change_password,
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

    # Mostramos el cambio de contraseña dentro del mismo perfil.
    show_password_form(profile_id)


def show_password_form(profile_id):
    # Pedimos la contraseña actual y confirmamos la nueva con campos ocultos.
    with st.form("change_password", clear_on_submit=True):
        current_password = st.text_input("Contraseña actual", type="password")
        new_password = st.text_input(
            "Nueva contraseña", type="password",
            help=f"Usa al menos {MIN_PASSWORD_LENGTH} caracteres.",
        )
        confirmation = st.text_input("Confirma la nueva contraseña", type="password")
        submitted = st.form_submit_button("Cambiar contraseña")

    # Validamos la nueva contraseña antes de intentar guardarla.
    if submitted:
        if len(new_password) < MIN_PASSWORD_LENGTH:
            st.error(f"La nueva contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
        elif new_password != confirmation:
            st.error("La nueva contraseña y su confirmación deben coincidir.")
        elif change_password(profile_id, current_password, new_password):
            st.success("Contraseña actualizada.")
        else:
            st.error("No se pudo cambiar la contraseña. Comprueba la contraseña actual.")


def show_drug_search():
    # El formulario espera a que la persona pulse Buscar antes de consultar DailyMed.
    st.subheader("Buscar medicamentos")
    with st.form("drug_search"):
        drug_name = st.text_input("Nombre del medicamento").strip()
        submitted = st.form_submit_button("Buscar")

    # Guardamos la respuesta en la sesión para conservarla al usar otros controles.
    if submitted:
        clear_drug_search()
        if not drug_name:
            st.warning("Escribe el nombre de un medicamento.")
        else:
            load_drug_page(drug_name, 1)

    # Mostramos la página guardada para poder cambiar de ficha sin llamar a DailyMed.
    search = st.session_state.get("drug_search_results")
    if search is None:
        return
    drug_name, current_page, results, total_pages = search
    if not results:
        st.info("DailyMed no encontró fichas. Prueba con otro nombre.")
        return

    # Pedimos otra página solo cuando cambia el número elegido.
    if total_pages > 1:
        page = st.selectbox(
            "Página", range(1, total_pages + 1), key="drug_search_page",
            format_func=lambda number: f"Página {number} de {total_pages}",
        )
        if page != current_page:
            if load_drug_page(drug_name, page):
                _, current_page, results, _ = st.session_state["drug_search_results"]
            else:
                st.button("Reintentar página")

    # Numeramos las fichas desde el inicio de la búsqueda y resaltamos la elegida.
    st.write(f"Página {current_page} · Fichas mostradas: {len(results)}")
    st.html(
        "<style>.st-key-selected-drug-label { "
        "background: rgba(85, 157, 215, .16); border-radius: .5rem; "
        "} "
        ".st-key-drug-label-list .stLinkButton a, "
        ".st-key-drug-label-list .stLinkButton a * { "
        "justify-content: flex-start !important; text-align: left !important; "
        "} "
        ".st-key-drug-label-list .stLinkButton a > * { "
        "width: 100%; min-width: 0; align-items: flex-start; "
        "}"
        "</style>"
    )
    st.subheader("Haz clic en la ficha que te interesa")
    first_number = (current_page - 1) * RESULT_LIMIT + 1
    with st.container(key="drug-label-list"):
        for number, (title, url) in enumerate(results, start=first_number):
            selected = st.session_state.get("selected_drug_label") == (number, url)
            with st.container(key="selected-drug-label" if selected else None):
                st.link_button(
                    f"{number}. {title}",
                    url,
                    key=f"drug_label_{number}",
                    on_click=select_drug_label,
                    args=(number, url),
                    width="stretch",
                )
                if selected:
                    st.caption("Ficha seleccionada")


def select_drug_label(number, url):
    # Recordamos la ficha elegida aunque el usuario cambie de página.
    st.session_state["selected_drug_label"] = (number, url)


def load_drug_page(drug_name, page):
    # Si la consulta falla, conservamos la última página que funcionó.
    try:
        with st.spinner("Consultando DailyMed…"):
            results, total_pages = search_labels(drug_name, page)
        st.session_state["drug_search_results"] = (drug_name, page, results, total_pages)
        return True
    except (OSError, ValueError, KeyError, TypeError):
        st.error("No pudimos consultar DailyMed. Inténtalo de nuevo.")
        return False


def clear_drug_search():
    # Quitamos la búsqueda y la selección al empezar otra o al salir.
    for key in ("drug_search_results", "drug_search_page", "selected_drug_label"):
        st.session_state.pop(key, None)


# Ponemos el nombre en la pestaña y elegimos una columna para el contenido.
st.set_page_config(page_title="MedicinaClara", layout="centered")

# Preparamos la base de datos donde viven los perfiles.
initialize_database()

# Presentamos el propósito del proyecto y mostramos que es un prototipo.
st.title("MedicinaClara")
st.caption("Prototipo")
st.write("Información sobre medicamentos para pacientes y cuidadores.")

# Buscamos la cuenta activa antes de mostrar el buscador.
profile_id = st.session_state.get("profile_id")
display_name = get_profile_name(profile_id) if profile_id is not None else None
if display_name is None:
    # Sin una cuenta activa, mostramos primero el inicio de sesión.
    st.session_state.pop("profile_id", None)
    clear_drug_search()
    login_tab, account_tab = st.tabs(["Iniciar sesión", "Crear cuenta"])
    with login_tab:
        show_login_form()
    with account_tab:
        show_register_form()
else:
    # Con una cuenta activa, abrimos el buscador en su propia pestaña.
    login_tab, account_tab, search_tab = st.tabs(
        ["Iniciar sesión", "Crear cuenta", "Buscar medicamentos"],
        default="Buscar medicamentos",
    )
    with search_tab:
        show_drug_search()
        st.link_button("Consultar fichas en DailyMed", "https://dailymed.nlm.nih.gov/")

    # Dejamos los controles de sesión y perfil en sus pestañas.
    with login_tab:
        st.write("Sesión iniciada.")
        if st.button("Cerrar sesión"):
            del st.session_state["profile_id"]
            st.rerun()
    with account_tab:
        show_profile(profile_id, display_name)
