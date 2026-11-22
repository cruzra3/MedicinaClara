# Cargamos Streamlit para mostrar la página en el navegador.
import streamlit as st

# Traemos la función que prepara el archivo local de SQLite.
from database import initialize_database

# Ponemos el nombre en la pestaña y elegimos una columna para el contenido.
st.set_page_config(page_title="MedicinaClara", layout="centered")

# Preparamos la base que usarán los perfiles en una etapa posterior.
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
