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
Completar el alcance acordado en un máximo de cinco tareas. No añadas tareas sin consultarme.

1. Implementar la primera versión descrita abajo.
2. Añadir persistencia con SQLite.
3. Añadir registro, inicio y cierre de sesión y gestión del perfil.
4. Buscar medicamentos mediante la API pública de DailyMed después de iniciar sesión y mostrar hasta 25 fichas por página con enlaces oficiales.
5. Extraer las secciones de la ficha elegida mediante la API y presentarlas en español sencillo con un glosario y preguntas para el farmacéutico.

Este plan agrupa las funcionalidades; no es una autorización para empezar tareas futuras antes de terminar y revisar la anterior. Puede ajustarse por una dependencia técnica, sin exceder el límite ni cambiar los objetivos sin consultarme.

## Primera versión
Crear un prototipo con:
- Página principal

No requiere autenticación ni base de datos real en esta primera versión.

## Consideraciones
Construir progresivamente.
No asumir que Streamlit puede replicar todas las características de Instagram.
Usar identidad visual original.

## Registro de cambios

Cada cambio de programación debe incluir una nota breve en
`05-PROGRESS.md` que explique qué se cambió.

Al actualizar `05-PROGRESS.md`, coloca cada nota dentro del bloque del
paso correspondiente. Separa los bloques con una línea de exactamente
50 guiones consecutivos, con una línea en blanco antes y otra después.
