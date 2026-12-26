# Guion de onboarding

Del enlace de invitación al primer resultado. Los textos entre comillas son propuestas para Frontend. Acompaña al [brief](01-brief.md).

## Recorrido

| Paso | Qué ve | Texto principal | Termina cuando |
|---|---|---|---|
| 1. Bienvenida y cuenta | Qué hace la aplicación y qué no | «Pega una oferta y te digo si encaja con tu perfil, por qué y en qué me baso. La decisión siempre es tuya.» | Crea la cuenta |
| 2. Experiencia | Competencias, años y puestos anteriores | «Cuéntanos qué has hecho. Escribe solo lo que quieras que tengamos en cuenta.» | Avanza; nada es obligatorio |
| 3. Rumbo | Objetivo y puestos | «¿Qué trabajo buscas ahora?» y la opción «Todavía no lo tengo claro» | Contesta o elige esa opción |
| 4. Competencias | Las tres preguntas obligatorias | «¿Qué quieres usar, qué tienes pero no es tu prioridad y qué quieres dejar atrás?» | Contesta las tres; vale «Ninguna» |
| 5. Condiciones | Salario, años, modalidad y ubicación | «¿Qué condiciones debe cumplir? Lo que dejes en blanco no se usará para descartar.» | Avanza; nada es obligatorio |
| 6. Revisión | Todos los datos, con «Sin indicar» donde falten | «Revisa tu perfil. Solo usaremos lo que confirmes.» | Pulsa «Confirmar perfil» |
| 7. Primera oferta | Formulario vacío | «Pega aquí el texto de una oferta que hayas visto.» | Ve el primer resultado |

Se puede salir en cualquier paso y seguir después.

## Qué se pregunta y para qué

Campos según el contrato del perfil v1 de la [PR 41](https://github.com/jaterub/PathfinderSRC/pull/41), aún sin fusionar.

| Pregunta | Campo | ¿Obligatoria? | Si se deja en blanco |
|---|---|---|---|
| ¿Qué competencias tienes? | `candidate.skills` | No | «Sin indicar» |
| ¿Cuántos años de experiencia tienes? | `candidate.years_experience` | No | «Sin indicar» |
| ¿Qué puestos has tenido? | `candidate.previous_roles` | No | «Sin indicar» |
| ¿Qué trabajo buscas ahora? | `preferences.objective` | No | Preguntas guiadas |
| ¿Qué puestos te interesan? | `preferences.target_roles` | No | «Sin indicar» |
| ¿Qué puestos no quieres? | `preferences.excluded_roles` | No | No se descarta por puesto |
| ¿Qué competencias quieres usar? | `skills.target` | Sí | No se puede confirmar |
| ¿Cuáles tienes, pero no son tu prioridad? | `skills.base` | Sí | No se puede confirmar |
| ¿Cuáles quieres dejar atrás? | `skills.avoid` | Sí | No se puede confirmar |
| ¿Por debajo de qué salario no te interesa? | `preferences.salary.minimum` | No | No se descarta por salario |
| ¿Qué salario buscas? | `preferences.salary.target` | No | No suma puntos por salario |
| ¿Cuántos años de experiencia puede pedir la oferta, como máximo? | `preferences.max_required_years` | No | No se descarta por años |
| ¿Presencial, híbrido o remoto? | `preferences.work_modes` | No | No se descarta por modalidad |
| ¿Dónde quieres trabajar? | `preferences.locations` | No | «Sin indicar» |
| ¿Dónde no? | `preferences.excluded_locations` | No | No se descarta por ubicación |

- `candidate.cv` queda vacío, porque en este piloto no se aporta el CV.
- `skills.neutral` y `skills.aliases` no se preguntan: son ayuda para reconocer textos y no expresan una preferencia necesaria.
- `roles` y `scoring` tampoco se preguntan. Son valores del sector y la aplicación no los presenta como preferencias del cliente.
- «Ninguna» es una respuesta. Dejarlo en blanco significa que no lo sabemos.
- El salario se pide en euros brutos anuales, y la pantalla lo dice.

## Si no tiene claro su objetivo

«No pasa nada. Contesta a estas tres preguntas y escribe después una frase con tus palabras.»

1. «De tus trabajos anteriores, ¿qué tareas repetirías?»
2. «¿Cuáles no quieres volver a hacer?»
3. «¿Qué te gustaría hacer más que hasta ahora?»

Después se le muestran sus tres respuestas juntas y se le pide: «Con esto delante, ¿cómo describirías el trabajo que buscas?»

- **Si escribe una frase:** se guarda como su objetivo.
- **Si no:** el objetivo queda «Sin indicar» y puede continuar. Ve este aviso: «Podemos comparar ofertas con tus competencias y condiciones, pero no con un objetivo. Puedes añadirlo cuando quieras.»
- Las respuestas guiadas solo ayudan a escribir. No rellenan ningún otro campo.
- La aplicación no propone caminos en este piloto. Proponer 2 o 3 alternativas justificadas depende del LLM (H7).

## Cómo se comprueba

1. Con demo-01, elegir «Todavía no lo tengo claro», contestar, salir antes de confirmar y volver: están las tres respuestas y el perfil sigue sin confirmar.
2. Dejar sin contestar `skills.avoid`: no se puede confirmar y se señala esa pregunta. Con «Ninguna», sí se puede.
3. Confirmar sin salario: aparece «Sin indicar», nunca 0.
4. Con demo-02, completar los pasos sin pasar por las preguntas guiadas.
