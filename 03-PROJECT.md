# 03-PROJECT.md

## Nombre
`MedicinaClara`

## Objetivo
Crear una aplicación web para proveer información sobre medicamentos en lenguaje sencillo. El usuario escribe el nombre de un medicamento y recibe información organizada, fácil de leer y acompañada de enlaces a su documentación oficial.


## Tecnologías
- Python
- Streamlit
- SQLite inicialmente

## Descripcion funcional
0. Aplicacion se puede ejecutar en pantallas moviles y desktop.
1. Registro e inicio de sesión
2. Perfiles de usuario
3. Entrada: Etiquetas farmacéuticas publicadas en DailyMed, de la Biblioteca Nacional de Medicina de Estados Unidos.
4. Procesamiento: Extrae las secciones sobre indicaciones, precauciones, contraindicaciones y advertencias. Un glosario local explica los términos técnicos.
5. Resultado: Una ficha en español claro con preguntas útiles para consultar al farmacéutico.
6. Mercado: Información farmacéutica y apoyo a cuidadores. No diagnosticaría enfermedades, recomendaría dosis ni sustituiría al médico. 


## Plan de desarrollo
Completar el alcance acordado en un máximo de cinco tareas. No añadas tareas sin consultarme. El primer punto es la primera versión descrita en la siguiente sección.

1. Implementar la primera versión descrita abajo.
2. Añadir persistencia con SQLite.
3. Implementar las funcionalidades de la 1 a la 6 de la Descripcion funcional en 5 etapas o tareas.  Analiza la Descripcion funcional y divide los items en 5 etapas de forma logica empezando por una pagina inicial sencilla y añadiendo funcionalidad mas complicada etapa por etapa.

Este plan agrupa las funcionalidades; no es una autorización para empezar tareas futuras antes de terminar y revisar la anterior. Puede ajustarse por una dependencia técnica, sin exceder el límite ni cambiar los objetivos sin consultarme.

## Primera versión
Crear un prototipo con:
- Página principal

No requiere autenticación ni base de datos real en esta primera versión.

## Consideraciones
Construir progresivamente.
No asumir que Streamlit puede replicar todas las características de Instagram.
Usar identidad visual original.
