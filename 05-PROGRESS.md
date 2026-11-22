MedicinaClara — Notas de desarrollo

Investigación inicial — DailyMed
Se verificaron la API pública y el RSS general. Ambos respondieron HTTP 200.
La búsqueda de acetaminofén devolvió un resultado en JSON. La API queda
disponible como fuente para implementar el buscador en una etapa posterior.

--------------------------------------------------

Tarea 1 de 5 — Página principal de MedicinaClara
Fecha — 22 de noviembre de 2026

Se creó el prototipo de Streamlit con una introducción en español y un
botón hacia el sitio oficial de DailyMed.

Prueba automatizada aprobada con AppTest de Streamlit 1.67.0 en la .venv del proyecto.
La página cargó sin excepciones y mostró el título, la marca de prototipo,
el texto introductorio y un botón con la dirección oficial de DailyMed.

Prueba manual realizada según confirmación del usuario. Esta tarea quedó
guardada en el commit 4b56b9b.

--------------------------------------------------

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

--------------------------------------------------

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

### Ajuste posterior — Cambio de contraseña

En **Crear cuenta → Tu perfil**, la cuenta activa puede cambiar su
contraseña. El formulario verifica la contraseña actual, exige al menos
ocho caracteres para la nueva y comprueba que coincida con la confirmación.
AppTest verificó esos tres controles y confirmó que solo cambió la cuenta
activa. Queda pendiente la prueba manual de este ajuste.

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

--------------------------------------------------

## Paso 4 de 5 — Búsqueda de medicamentos en DailyMed

Completado. Pruebas automatizadas y consultas en vivo aprobadas.
Pruebas manuales en el navegador completadas según confirmación del usuario.

El objetivo es que puedas escribir el nombre de un medicamento en
MedicinaClara y ver **resultados con enlaces a sus fichas oficiales**.

1. **Añadir el buscador tras iniciar sesión.** Crear un campo **Nombre del
   medicamento** y un botón **Buscar**. La consulta se hará al pulsar el
   botón. Si el campo está vacío, la app pedirá un nombre.
2. **Consultar la API pública de DailyMed.** Usar el nombre ingresado para
   solicitar resultados en JSON. Si la API tarda demasiado o falla,
   mostrar un mensaje claro que permita volver a intentar.
3. **Mostrar los resultados.** Mostrar hasta **25 fichas** por página,
   con el título publicado por DailyMed y un enlace directo a cada ficha.
   Si no hay coincidencias, la app pedirá probar otro nombre.
4. **Verificar y documentar.** Probar con `acetaminophen`, con una consulta
   sin coincidencias y con un fallo simulado de la API. Registrar los
   resultados en `05-PROGRESS.md`.

Este paso usa **la API de DailyMed**. El RSS queda fuera del plan y la
extracción de indicaciones, precauciones y advertencias se reserva para el
paso 5.

### Plan de pruebas

- Enviar una consulta vacía y comprobar que no se llama a DailyMed.
- Buscar `acetaminophen` y comprobar títulos, enlaces y el límite de 25 por página.
- Buscar un nombre sin coincidencias y comprobar el aviso.
- Simular un fallo de conexión y verificar que se puede volver a buscar.

### Resultados de las pruebas

- AppTest confirmó que una búsqueda vacía no llama a DailyMed, que se
  muestran hasta 25 fichas, que los enlaces se construyen con el identificador
  de cada ficha y que los resultados se conservan al volver a ejecutar la app.
- AppTest simuló una caída del servicio y confirmó el aviso y el reintento.
- La API real devolvió 25 fichas para `acetaminophen` y cero coincidencias
  para `zzzzmedicinaclara98765`.
- Se siguió el flujo de acceso solicitado. La app abre en **Iniciar sesión**
  y selecciona **Buscar medicamentos**, ubicada a la derecha de **Crear
  cuenta**, tras un acceso válido. AppTest comprobó que un acceso inválido
  mantiene la pantalla inicial, que el perfil sigue en **Crear cuenta** y
  que al cerrar sesión se ocultan el buscador y sus resultados.
- Se añadió un selector de páginas de 25 fichas con numeración continua.
  Al pulsar el título, la ficha queda marcada con un fondo azul suave y el
  texto **Ficha seleccionada**. El título también abre la ficha oficial.
  Encima de la lista aparece **Haz clic en la ficha que te interesa**.
  AppTest simuló 100 resultados en cuatro páginas y comprobó el
  salto a la página 4, la numeración hasta 100, la selección al volver a
  una página y el reintento tras un fallo de conexión.
- Se reforzó la alineación a la izquierda del número y el título de todas
  las fichas, incluidas las que ocupan varias líneas.

### Cierre del paso 4

- El buscador quedó validado en el navegador según confirmación del usuario.
- Se actualizó el README con el flujo de búsqueda y se dejó el plan de
  cinco pasos en `03-PROJECT.md`.
- Se separaron los bloques de progreso con líneas de 50 guiones y se
  registró en `03-PROJECT.md` cómo documentar los cambios futuros.

--------------------------------------------------

## Paso 5 de 5 — Ficha de medicamento en español sencillo

Completado. Pruebas manuales aprobadas según confirmación del usuario.

### Plan de trabajo

1. Descargar el XML de la ficha seleccionada mediante la API de DailyMed.
2. Identificar las secciones de usos, precauciones, contraindicaciones y
   advertencias. Mostrar el texto oficial con una guía en español.
3. Añadir un glosario local y preguntas para el farmacéutico. Conservar el
   acceso al documento oficial.

### Plan de pruebas

- Probar secciones de venta libre y con receta, incluidas subsecciones.
- Comprobar qué muestra la ficha si faltan secciones o falla DailyMed.
- Verificar que al cambiar de ficha se muestre la información correspondiente.
- Consultar en vivo una etiqueta de DailyMed y revisar una ficha en el navegador.

### Implementación y resultados

- Al pulsar una ficha, MedicinaClara descarga su XML y muestra una guía
  con usos, situaciones en las que debe evitarse, advertencias y
  precauciones. Los encabezados, el glosario y las preguntas para el
  farmacéutico están en español. Los apartados oficiales conservan su
  idioma original.
- Se añadieron avisos para apartados ausentes y un botón para reintentar
  si DailyMed no responde.
- La prueba automatizada verificó la extracción de apartados y
  subsecciones, el glosario, los avisos y el reintento.
- La consulta en vivo extrajo secciones de dos fichas, una con receta
  y otra de venta libre.

### Ajuste — Traducción de los apartados oficiales

- La app traduce al español los títulos y párrafos mediante la API de
  OpenAI antes de mostrarlos. El original sigue disponible mediante una
  casilla y el enlace a DailyMed.
- La prueba simulada verificó la traducción, la lectura del original y
  el reintento tras un fallo. Se evaluaron Google Cloud Translation
  y Argos Translate como alternativas. La verificación automatizada de
  OpenAI usó una respuesta simulada. Para traducir en vivo se requiere
  configurar `OPENAI_API_KEY`.

### Presentación de la guía

- Pulsar el título ahora muestra la guía dentro de MedicinaClara. El
  documento oficial se abre con **Ver documento original en DailyMed**.
- Al seleccionar una ficha, la página se desplaza al encabezado
  **Guía de la ficha** y coloca el foco allí.
- La guía y sus controles aparecen debajo de la última ficha de la página,
  también cuando hay menos de 25 resultados. Seleccionar un título desplaza
  la vista hacia abajo hasta la guía correspondiente.
- El botón **Consultar fichas en DailyMed** se movió justo encima de
  **Haz clic en la ficha que te interesa**.
- Se añadió un fondo azul claro al botón **Consultar fichas en DailyMed**.
