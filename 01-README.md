# Protocolo sencillo para aprender a desarrollar con IA

Plantilla para construir aplicaciones progresivamente con ChatGPT, Codex, Python
y Streamlit. Es una guía práctica de aprendizaje, no un estándar oficial de OpenAI.
`MedicinaClara` es el proyecto de ejemplo. Permite crear una cuenta,
iniciar sesión y buscar medicamentos mediante la API pública de DailyMed.
Los resultados se muestran en páginas de hasta 25 fichas. Pulsa el título
para ir a **Guía de la ficha**, debajo del último resultado de la página.
Allí puedes leer los usos, las precauciones, las contraindicaciones y las
advertencias, y consultar el glosario y las preguntas para el farmacéutico.
Usa **Ver documento original en DailyMed** para abrir la ficha oficial.
El avance y las pruebas se registran en [05-PROGRESS.md](05-PROGRESS.md).

### Traducción de las fichas

MedicinaClara usa la API de OpenAI para traducir al español los apartados de
DailyMed. Configura `OPENAI_API_KEY` en la terminal desde la que inicies Streamlit.
En Bash o Zsh, desde la carpeta `MedicinaClara`, puedes pegar la clave
tras el segundo comando. La terminal no mostrará los caracteres al pegarlos.

```bash
source .venv/bin/activate
read -rs OPENAI_API_KEY
export OPENAI_API_KEY
python -m streamlit run app.py
```
En la terminal de Codex, dentro de la carpeta MedicinaClara, ejecuta estos comandos uno por uno y presiona Enter después de cada uno.
1. source .venv/bin/activate
   Activa la caja de herramientas de MedicinaClara. Así, Python usa el Streamlit que instalaste para este proyecto.
2. read -rs OPENAI_API_KEY
   La terminal se queda esperando tu clave de la API de OpenAI. Pégala en la terminal y presiona Enter. No verás letras ni asteriscos mientras la pegas. Es normal. Guarda esa clave como guardarías una contraseña.
3. export OPENAI_API_KEY
   Deja la clave disponible para que MedicinaClara pueda pedirle a OpenAI que traduzca las fichas. La clave queda disponible en esa terminal hasta que la cierres.
4. python -m streamlit run app.py
   Enciende MedicinaClara. Abre en tu navegador la dirección que aparece junto a Local URL.


La API recibe los apartados públicos de la ficha, y la clave se usa en el
servidor. La app permite consultar el original aunque la traducción no esté
disponible. [Documentación de la API de OpenAI](https://platform.openai.com/docs/quickstart)

## 1. Preparar el proyecto

Copia esta plantilla a la carpeta de tu nuevo proyecto, sin copiar una carpeta
oculta `.git` si existiera. Conserva estos archivos:

| Archivo | Para qué sirve |
| --- | --- |
| `01-README.md` | Guía de trabajo y comandos de Git |
| `02-AGENTS.md` | Reglas que debe seguir el asistente |
| `03-PROJECT.md` | Objetivo, funcionalidades y límites del proyecto |
| `04-PROMPT_MAESTRO.md` | Prompt reutilizable para empezar cada tarea |
| `.gitignore` | Exclusiones de archivos privados y locales |

Adapta `03-PROJECT.md` a tu aplicación y `02-AGENTS.md` a tus preferencias. Actualízalos
cuando cambien los requisitos o las reglas. El historial de Git conservará los avances.

## 2. Dar contexto al asistente

Abre la carpeta en Codex y utiliza `04-PROMPT_MAESTRO.md` para indicarle que consulte
las reglas y la descripción antes de trabajar. Si aún no existe la aplicación,
la primera tarea del plan en `03-PROJECT.md` crea el prototipo inicial.

Si utilizas un Proyecto de ChatGPT, incorpora las reglas y adjunta la descripción
del proyecto. Mantén esas referencias actualizadas: los archivos adjuntos no se
sincronizan automáticamente con los archivos locales.

Si el asistente no puede leer, editar o ejecutar los archivos, debe indicarlo y
entregar los cambios para aplicarlos manualmente. Nunca debe afirmar pruebas o
actualizaciones que no realizó.

## 3. Configurar Git una vez

Ejecuta este prompt:
Dame instrucciones para instalar, configurar y actualizar git en este proyecto.
Tambien revisa el proyecto y revisa .gitignore excluye entornos virtuales, cachés,
contraseñas y datos locales y dime si falta algo en .gitignore 

## 4. Repetir el ciclo de aprendizaje y guardar cada avance

1. **Pedir:** utiliza el prompt maestro para elegir una tarea y explicar el plan.
2. **Crear:** implementa solamente esa tarea, con código sencillo y explicaciones en español.
3. **Probar:** ejecuta la aplicación y comprueba el resultado. Registra los errores;
   no des por superadas pruebas que no se ejecutaron.
4. **Guardar:** revisa y crea un commit con los archivos de esa tarea.
5. **Continuar:** pasa a la siguiente funcionalidad cuando hayas comprobado la anterior.

El orden y el límite de tareas para `MedicinaClara` están definidos en `03-PROJECT.md`.
No construyas toda la aplicación de una vez.

## 5. Respaldar en GitHub y ampliar solo cuando haga falta

Ejecuta este prompt:
Dame instrucciones para actualizar git en este proyecto.


Para subir proyecto a GitHub usa este prompt:
Dame instrucciones para crear un repositorio vacío en GitHub, sin README,licencia ni `.gitignore`. 
Dame tambien instrucciones para hacer el push.  Incluye instrucciones sobre como manejar autenticacion
con tokens o gestor de credenciales.

Referencias oficiales para consultar capacidades:

- [Instrucciones 02-AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- [Skills de Codex](https://developers.openai.com/codex/skills)
- [Proyectos de ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)
