# Cargamos Streamlit y la herramienta que reconoce errores al leer XML.
from xml.etree.ElementTree import ParseError

import streamlit as st

# Traemos la función que busca fichas en DailyMed.
from dailymed import RESULT_LIMIT, fetch_label_sections, search_labels
from label_guide import GLOSSARY, PHARMACIST_QUESTIONS, SECTION_GUIDE
from translation import translate_sections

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
        ".st-key-drug-label-list button, "
        ".st-key-drug-label-list button * { "
        "justify-content: flex-start !important; text-align: left !important; "
        "} "
        ".st-key-drug-label-list button > * { "
        "width: 100%; min-width: 0; align-items: flex-start; "
        "} "
        ".st-key-drug-label-guide { min-height: calc(100dvh - 4rem); }"
        ".st-key-dailymed-catalog a { background-color: #dbeeff; color: #173b5b; }"
        ".st-key-dailymed-catalog a:hover, .st-key-dailymed-catalog a:focus-visible { "
        "background-color: #c7e4ff; color: #173b5b; }"
        "</style>"
    )
    # Aplicamos el fondo azul claro solo al botón del catálogo.
    with st.container(key="dailymed-catalog"):
        st.link_button("Consultar fichas en DailyMed", "https://dailymed.nlm.nih.gov/")
    st.subheader("Haz clic en la ficha que te interesa")
    first_number = (current_page - 1) * RESULT_LIMIT + 1
    with st.container(key="drug-label-list"):
        for number, (title, url) in enumerate(results, start=first_number):
            selected = st.session_state.get("selected_drug_label") == (number, url, title)
            with st.container(key="selected-drug-label" if selected else None):
                st.button(
                    f"{number}. {title}",
                    key=f"drug_label_{number}",
                    on_click=select_drug_label,
                    args=(number, url, title),
                    width="stretch",
                )
                if selected:
                    st.caption("Ficha seleccionada")

    # La guía va después del último resultado y tiene espacio para subir al tope visible.
    selected_label = st.session_state.get("selected_drug_label")
    if selected_label:
        with st.container(key="drug-label-guide"):
            show_label_details(*selected_label[1:])


def select_drug_label(number, url, title):
    # Recordamos la ficha elegida aunque el usuario cambie de página.
    st.session_state["selected_drug_label"] = (number, url, title)
    st.session_state["guide_scroll_requested"] = True
    for key in ("drug_label_sections", "drug_label_translation", "drug_label_show_original"):
        if key in st.session_state:
            del st.session_state[key]


def show_label_details(url, title):
    # Descargamos una sola vez el XML de la ficha elegida y permitimos reintentar.
    st.subheader("Guía de la ficha", anchor="guia-de-la-ficha")
    if st.session_state.pop("guide_scroll_requested", False):
        scroll_to_label_guide()
    st.text(title)
    if "drug_label_sections" not in st.session_state:
        try:
            with st.spinner("Cargando la ficha de DailyMed…"):
                st.session_state["drug_label_sections"] = fetch_label_sections(url)
        except (OSError, ValueError, KeyError, ParseError):
            st.session_state["drug_label_sections"] = None

    # Explicamos cómo leer los apartados y mantenemos visible la fuente.
    sections = st.session_state["drug_label_sections"]
    st.caption("Consulta a un profesional de salud para decidir cómo usar un medicamento.")
    st.link_button("Ver documento original en DailyMed", url)
    if sections is None:
        st.error("No pudimos cargar esta ficha. Pulsa Reintentar ficha.")
        if st.button("Reintentar ficha"):
            del st.session_state["drug_label_sections"]
            st.rerun()
        return

    # Traducimos los apartados antes de mostrarlos y conservamos el original.
    displayed_sections = show_translation_options(sections)

    # Mostramos los apartados encontrados sin interpretar los que faltan.
    for key, (heading, guide) in SECTION_GUIDE.items():
        with st.expander(heading):
            st.write(guide)
            if not sections.get(key):
                st.caption("No encontramos un apartado separado con este nombre en la ficha.")
            for official_heading, text in displayed_sections.get(key, []):
                if official_heading:
                    st.text(official_heading)
                for paragraph in text.split("\n\n"):
                    st.write(paragraph)

    # Ayudamos a reconocer los términos que aparecen en este documento.
    original = " ".join(f"{heading} {text}" for group in sections.values() for heading, text in group)
    terms = [(term, meaning) for term, meaning in GLOSSARY.items() if term in original.casefold()]
    if terms:
        with st.expander("Glosario de esta ficha"):
            for term, meaning in terms:
                st.write(f"**{term}** — {meaning}")

    # Ofrecemos preguntas que la persona puede llevar a la farmacia.
    with st.expander("Preguntas para el farmacéutico"):
        for question in PHARMACIST_QUESTIONS:
            st.write(f"- {question}")


def scroll_to_label_guide():
    # La cuenta cambia con cada clic para que el navegador repita el desplazamiento.
    scroll_number = st.session_state.get("guide_scroll_number", 0) + 1
    st.session_state["guide_scroll_number"] = scroll_number
    st.html(
        f"""
        <script data-scroll-number="{scroll_number}">
        requestAnimationFrame(() => {{
            const heading = document.getElementById("guia-de-la-ficha");
            if (!heading) return;
            heading.style.scrollMarginTop = "4rem";
            heading.scrollIntoView({{block: "start"}});
            heading.tabIndex = -1;
            heading.focus({{preventScroll: true}});
        }});
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def show_translation_options(sections):
    # Si no hay texto que traducir, dejamos únicamente los avisos de los apartados.
    if not sections:
        return sections

    # Conservamos la traducción mientras seguimos viendo la misma ficha.
    if "drug_label_translation" not in st.session_state:
        try:
            with st.spinner("Traduciendo los apartados al español…"):
                st.session_state["drug_label_translation"] = translate_sections(sections)
        except (OSError, ValueError, KeyError, TypeError):
            st.session_state["drug_label_translation"] = False

    # Distinguimos una clave ausente de un error temporal del servicio.
    translated = st.session_state["drug_label_translation"]
    if translated is None:
        st.info("La traducción requiere configurar la clave de la API de OpenAI.")
    elif translated is False:
        st.warning("No pudimos traducir esta ficha.")
        if st.button("Reintentar traducción"):
            del st.session_state["drug_label_translation"]
            st.rerun()

    # Mostramos español por defecto cuando está disponible y dejamos consultar la fuente.
    if st.checkbox("Ver texto original de DailyMed", key="drug_label_show_original"):
        return sections
    if translated:
        st.caption("Traducción automática al español. Verifica las advertencias en la ficha oficial.")
        return translated
    return {}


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
    for key in (
        "drug_search_results", "drug_search_page", "selected_drug_label",
        "drug_label_sections", "drug_label_translation", "drug_label_show_original",
    ):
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

    # Dejamos los controles de sesión y perfil en sus pestañas.
    with login_tab:
        st.write("Sesión iniciada.")
        if st.button("Cerrar sesión"):
            del st.session_state["profile_id"]
            st.rerun()
    with account_tab:
        show_profile(profile_id, display_name)
