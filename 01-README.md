# Protocolo sencillo para aprender a desarrollar con IA

Plantilla para construir aplicaciones progresivamente con ChatGPT, Codex, Python
y Streamlit. Es una guía práctica de aprendizaje, no un estándar oficial de OpenAI.
`MedicinaClara` es el proyecto de ejemplo. Permite crear una cuenta,
iniciar sesión y buscar medicamentos mediante la API pública de DailyMed.
Los resultados se muestran en páginas de hasta 25 fichas. Pulsa el título
de una ficha para abrirla en DailyMed. El avance y las pruebas se registran
en [05-PROGRESS.md](05-PROGRESS.md).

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
