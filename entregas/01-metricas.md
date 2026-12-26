# Métricas

Acompaña al [brief](01-brief.md). **No hay ningún resultado todavía.** Con clientes inventados solo se comprueba que cada métrica se calcula bien; sus valores no dicen nada sobre el mercado.

## Definiciones

«Oferta» es siempre una oferta distinta de un cliente. Los días se cuentan en hora de Madrid.

| Métrica | Pregunta | Fórmula | Dato de origen | Cuándo se mide |
|---|---|---|---|---|
| M1 Activación | ¿Llega al primer resultado? | Clientes con perfil confirmado y al menos una evaluación en los 7 días siguientes a crear la cuenta ÷ clientes que crearon la cuenta hace 7 días o más | Fechas de alta, confirmación y primera evaluación | Semanal |
| M2 Uso | ¿Lo usa mientras busca? | Ofertas evaluadas por primera vez en la semana ÷ clientes con alguna evaluación o decisión esa semana | Fecha de la primera evaluación; fechas de evaluaciones y decisiones | Semanal |
| M3 Coincidencia | ¿Acierta la recomendación? | Decisiones que coinciden ÷ ofertas decididas cuyo resultado era «Encaja» o «No encaja con tu perfil» | Primera decisión y evaluación vigente en ese momento | Semanal y acumulada |
| M4 Descartes equivocados | ¿Le hace perder ofertas buenas? | Número de ofertas con «No encaja con tu perfil» y primera decisión distinta de «No me interesa» | Igual que M3 | Cada caso se revisa |
| M5 Retención | ¿Vuelve? | Clientes activados con alguna evaluación o decisión entre los días 8 y 14 tras su primera evaluación ÷ clientes activados cuya primera evaluación fue hace 14 días o más | Fechas de evaluaciones y decisiones | Semanal |
| M6 Utilidad declarada | ¿Le ha ayudado a decidir? | Respuestas «sí», «en parte» y «no», en número | Pregunta en una conversación, a las dos semanas | Una vez por cliente |

**Qué coincide en M3**

| Resultado | Decisión que coincide |
|---|---|
| Encaja | Me interesa, Ya la he solicitado o Más adelante |
| No encaja con tu perfil | No me interesa |
| Para revisar | No entra en M3. Se informa aparte de cuántas hay |

## Límites

- M3 no es una prueba independiente: el cliente ve la recomendación antes de decidir y puede dejarse llevar. Por eso existen M4 y M6.
- Con 1 a 3 clientes se dan números («2 de 3»), no porcentajes.
- Si una métrica tiene denominador 0, se escribe «sin datos», no 0.
- Dejar de volver puede ser bueno: quizá encontró trabajo. Hay que preguntarlo.
- M3, M4 y M5 son internas y no aparecen en «Mi progreso».

## Comprobación con los casos inventados

Se aplica a las decisiones de [clientes y casos](01-clientes-y-casos.md). Suponemos que todo ocurre el mismo día, hoy hace 14 días, y que nadie vuelve.

| Métrica | Cálculo | Resultado |
|---|---|---|
| M1 | Los 2 clientes confirmaron y evaluaron en plazo | 2 de 2 |
| M2 | En esa semana, 8 ofertas ÷ 2 clientes | 4 por cliente |
| M3 | F1, F3, L1, L3 y L4 coinciden. F2 era «Para revisar»; F4 y L2 están pendientes | 5 de 5 |
| M3 tras el cambio de salario | L1 se decidió cuando era «Encaja»; reevaluarla no altera la métrica | 5 de 5 |
| M4 | Ninguna | 0 |
| M5 | Nadie vuelve entre los días 8 y 14 | 0 de 2 |
| M6 | No se pregunta a clientes inventados | Sin datos |

El 5 de 5 sale de un guion escrito para coincidir. **No es una medida de acierto.**

## Objetivos propuestos para el primer cliente real

Son hipótesis para discutir, sin mediciones detrás.

| Métrica | Señal de seguir | Señal de parar y revisar |
|---|---|---|
| M1 | Todos los invitados llegan al primer resultado | Alguno abandona en el perfil: se le pregunta por qué |
| M3 | Al menos 7 de las 10 primeras decididas | Menos de 5 de 10 |
| M4 | 0 | 2 o más en las 10 primeras |
| M6 | «Sí» o «en parte» | «No» |

## Para Datos

M1 necesita la fecha de alta de la cuenta, que la tabla de usuarios actual no guarda (`api/models.py`). El resto sale de fechas de perfiles, evaluaciones y decisiones.
