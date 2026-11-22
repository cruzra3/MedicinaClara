MedicinaClara — Notas de desarrollo

Investigación inicial — DailyMed
Se verificaron la API pública y el RSS general. Ambos respondieron HTTP 200.
La búsqueda de acetaminofén devolvió un resultado en JSON. La API queda
disponible como fuente para implementar el buscador en una etapa posterior.

Tarea 1 de 5 — Página principal de MedicinaClara
Fecha — 22 de noviembre de 2026

Se creó el prototipo de Streamlit con una introducción en español y un
botón hacia el sitio oficial de DailyMed.

Prueba automatizada aprobada con AppTest de Streamlit 1.67.0 en la .venv del proyecto.
La página cargó sin excepciones y mostró el título, la marca de prototipo,
el texto introductorio y un botón con la dirección oficial de DailyMed.

Prueba manual realizada según confirmación del usuario. Esta tarea quedó
guardada en el commit 4b56b9b.

Tarea 2 de 5 — Persistencia local con SQLite
Fecha — 22 de noviembre de 2026

Streamlit prepara la base local medicinaclara.sqlite3 al arrancar. La tabla
profiles contiene id, display_name y password_hash. El último campo se
reservó para el hash de la contraseña cuando se implemente el registro.
Los perfiles anteriores conservan sus datos y quedan con ese campo vacío.

Prueba automatizada aprobada. AppTest abrió MedicinaClara sin excepciones
y se comprobó que la base local contiene la tabla de perfiles. En una base
temporal se guardó un perfil de ejemplo y se comprobó que seguía disponible
después de volver a inicializar la base.

Git confirmó que la base local y su archivo journal están excluidos.

Actualización de la tarea 2. Se añadió password_hash a la tabla profiles.
Las pruebas confirmaron que una base nueva incluye el campo, que una base
anterior conserva su registro al migrar, que se puede iniciar dos veces y
que la página abre con la base local actualizada.

El registro de desarrollo se guarda en 05-PROGRESS.md.

Qué aprendiste
SQLite viene incluido con Python y guarda los datos en un archivo local. CREATE TABLE IF NOT EXISTS permite ejecutar la misma preparación en cada arranque y conservar los registros que ya existen.
Cómo probarlo
1. Desde MedicinaClara, ejecuta source .venv/bin/activate y luego python -m streamlit run app.py.
2. Abre la dirección que aparece junto a Local URL. Debes ver la página principal. Luego detén la app con Ctrl+C.
3. En la misma carpeta, ejecuta python -m sqlite3 medicinaclara.sqlite3 "PRAGMA table_info(profiles);" y comprueba que aparecen id, display_name y password_hash. Si algo falla, dime el número del paso y qué viste.

## Tarea 3 de 5 — Cuentas y perfiles

Fecha — 22 de noviembre de 2026

- Streamlit permite crear una cuenta, iniciar y cerrar sesión, y editar el
  nombre visible. La sesión guarda el identificador del perfil.
- La pestaña Crear cuenta muestra el registro antes de iniciar sesión y la
  edición del perfil después de entrar. La pestaña Iniciar sesión contiene
  los controles de entrada y salida. AppTest verificó ambas pestañas.
- El registro y la edición del perfil exigen un nombre visible de al menos
  tres caracteres después de quitar los espacios al inicio y al final.
  La prueba automatizada confirmó que ambos formularios rechazan dos
  caracteres y aceptan tres.
- SQLite incorpora un nombre de usuario único, sin distinguir mayúsculas
  de minúsculas. La migración conserva los registros previos y deja vacío
  el campo de usuario en los perfiles que aún no tenían cuenta.
- Las cuentas nuevas requieren un usuario de al menos tres caracteres sin
  contar los espacios exteriores. La prueba confirmó el mínimo y el acceso
  de una cuenta existente con dos caracteres.
- Las cuentas nuevas guardan el hash de la contraseña con PBKDF2 y un valor
  aleatorio por cuenta. La prueba confirmó que el registro rechaza siete
  caracteres, acepta ocho y permite iniciar sesión con esa contraseña.
- La prueba automatizada pasó con una base temporal. Comprobó la migración,
  el registro, el rechazo de usuarios duplicados y contraseñas incorrectas,
  el cambio de nombre, el cierre de sesión y la persistencia del cambio.
- A petición del usuario, se verificó el vaciado de la tabla local de
  perfiles. Ya estaba vacía y quedaron cero registros en esa verificación.
- Prueba manual en el navegador aprobada según confirmación del usuario.

### Cómo repetir la prueba

1. Desde `MedicinaClara`, ejecuta `source .venv/bin/activate` y luego
   `python -m streamlit run app.py`. Abre la dirección junto a **Local URL**.
2. En **Crear cuenta**, usa un usuario de prueba que esté disponible, por
   ejemplo `demo`, el nombre visible `Ana` y la contraseña `Demo1234`.
   La app debe confirmar que se creó la cuenta.
3. En **Iniciar sesión**, entra con esos datos. Vuelve a **Crear cuenta**,
   cambia el nombre a `Luz` y pulsa **Guardar nombre**.
4. En **Iniciar sesión**, pulsa **Cerrar sesión** y vuelve a entrar.
   Comprueba que **Crear cuenta** muestra el nombre `Luz`.
