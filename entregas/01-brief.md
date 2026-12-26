---
proyecto: PathfinderSRC
version: 1
estado: borrador        # borrador | aprobado
nivel: normal
fecha: 2026-12-25
aprobado_por:
---
# Brief — Primer piloto con clientes inventados

Documentos que lo completan: [clientes y casos](01-clientes-y-casos.md) · [onboarding](01-onboarding.md) · [mensajes y aspecto](01-mensajes-y-aspecto.md) · [métricas](01-metricas.md).

## 1. Objetivo

Que una persona con experiencia que busca trabajo en su sector pueda pegar una oferta y saber si encaja con su perfil, por qué y con qué evidencia.

Este primer piloto comprueba con dos clientes inventados que ese recorrido **funciona** de principio a fin. No puede demostrar que sea **útil**: eso solo lo dirá un cliente real, en una fase posterior.

## 2. Para quién y qué problema tiene hoy

- **Quién:** profesional con varios años de experiencia que busca dentro de su propio sector. En el piloto lo representan demo-01 (asesoría fiscal) y demo-02 (logística).
- **Problema (supuesto S1):** lee muchas ofertas, le cuesta decidir a cuáles dedicar tiempo y no guarda por qué descartó cada una.
- **Cómo lo resuelve hoy (supuesto S1):** a mano, oferta por oferta.

**Promesa:** «Pega una oferta y te digo si encaja con tu perfil, por qué y en qué me baso». No se promete conseguir entrevistas ni empleo.

## 3. Cómo sabremos que ha salido bien

Los datos exactos de cada prueba están en [clientes y casos](01-clientes-y-casos.md).

| Id | Criterio de aceptación | Cómo se comprueba |
|---|---|---|
| C1 | Los dos clientes completan el recorrido, desde crear la cuenta hasta ver «Mi progreso», sin tocar código ni base de datos entre uno y otro | Seguir el guion de cada cliente en la misma versión de la aplicación |
| C2 | Un perfil sin confirmar no evalúa ofertas y muestra qué falta | Con demo-01, dejar sin contestar una pregunta de competencias: no se puede confirmar, la pregunta aparece como pendiente y no existe ninguna evaluación |
| C3 | Las 8 ofertas inventadas reciben el resultado esperado | Comparar cada resultado con la tabla de casos: 8 de 8 |
| C4 | Cada motivo muestra la frase de la oferta y el dato del perfil que lo sostienen, o dice «Sin evidencia en el texto» | En las 8 ofertas, buscar cada frase citada en el texto pegado y cada dato en el perfil confirmado: 0 citas que no existan |
| C5 | Un cliente no ve nada del otro | Con la sesión de demo-01, pedir el perfil, una oferta, su evaluación y su decisión de demo-02: responde como si no existieran. Los recuentos de demo-01 no cambian |
| C6 | Cambiar una condición cambia la recomendación sin modificar código y conserva la decisión | Con demo-02, subir el salario mínimo de 31.000 a 43.000 € y repetir las evaluaciones: solo L1 pasa de «Encaja» a «No encaja con tu perfil», y sigue marcada «Me interesa» |
| C7 | «Mi progreso» coincide con lo hecho | Al terminar cada guion: 4 evaluadas, 1 pendiente y 3 decididas, con los repartos de la tabla de casos |

**Lo que estos criterios no demuestran:** que la recomendación ayude, que el cliente la entienda o se fíe de ella, que vuelva o que pague. Se mide después, con [las métricas](01-metricas.md).

## 4. Dentro del alcance

- Dos clientes inventados, cada uno con su cuenta, perfil, ofertas y decisiones.
- Perfil mediante formulario, con guion para quien no tiene claro su objetivo.
- Ofertas que el cliente pega: puesto, empresa, texto y enlace opcional.
- Resultado con clasificación, puntuación, motivos, evidencias y datos que faltan.
- Cuatro decisiones: «Me interesa», «Ya la he solicitado», «Más adelante» y «No me interesa».
- Pantalla «Mi progreso».
- Todo el recorrido, también desde el móvil.

## 5. Fuera del alcance

- Clientes reales y cualquier dato personal real.
- Búsqueda automática de ofertas, alertas y lectura del correo.
- Solicitar empleos en nombre del cliente y seguir sus candidaturas.
- Sectores distintos de asesoría fiscal y logística.
- Cobrar, publicar la aplicación o anunciarla.

### Diferencias con el encargo inicial

El encargo del 25 de diciembre pide más de lo que cubre este piloto. **Aprobar el brief es aceptar que esto queda para después:**

| Lo que pide el encargo | En este piloto | Por qué | Cuándo se retoma |
|---|---|---|---|
| Aportar el CV | El cliente escribe su experiencia | Evita tratar documentos antes de probar lo básico | Antes del cliente real, si Javier lo decide |
| Ayuda de un LLM (modelo de lenguaje) para completar el perfil | Formulario | El formulario hace falta igualmente si el modelo falla | H7 |
| 2 o 3 alternativas para quien no tiene objetivo | Preguntas guiadas; la aplicación no propone caminos | Depende del LLM | H7 |
| Diferentes clientes reales | Dos clientes inventados | Decisión de Javier del 25 de diciembre | Fase siguiente |

## 6. Restricciones

- Solo datos inventados. El repositorio es público.
- Ninguna preferencia del piloto de Profession.
- Lo que el cliente no ha dicho aparece como «Sin indicar»; no se deduce.
- La valoración automática y la decisión del cliente se guardan por separado.

## 7. Supuestos y huecos

| Id | Supuesto o hueco | Quién puede confirmarlo |
|---|---|---|
| S1 | El problema descrito existe y es frecuente. No hay entrevistas ni clientes | Clientes reales, con entrevistas |
| S2 | El cliente entiende «Encaja», «Para revisar» y «No encaja con tu perfil» | Clientes reales |
| S3 | Escribir la experiencia a mano no hace abandonar | Clientes reales |
| S4 | Los valores de puntuación de cada sector son razonables. Serán provisionales e inventados | Motor los prepara; un profesional del sector debería revisarlos |
| S5 | La oferta en inglés (F4) se puede evaluar. El contrato del perfil v1, aún sin fusionar, prevé leer español e inglés | Motor |
| S6 | Nombre visible del producto. El repositorio usa «PathfinderSRC» y «TrackRadar» | Javier, antes del cliente real |

## 8. Riesgos conocidos al empezar

| Riesgo | Gravedad | Control |
|---|---|---|
| Tomar el éxito con clientes inventados por utilidad real | Grave | Los informes separan «funciona» de «es útil» |
| Ajustar el motor hasta acertar las 8 ofertas y nada más | Importante | Calidad prepara otras ofertas que Motor no vea antes |
| Entran datos reales por costumbre al probar | Grave | Solo se usan los casos de este brief |
| Los casos inventados son demasiado limpios | Importante | Hay ofertas con datos ausentes; con clientes reales se añadirán más |

## 9. Departamentos que probablemente hagan falta

02 y 04 (contrato y motor), 04 (frontend), 05 (plataforma), 06 (datos), 07 (seguridad) y 08 (calidad). Decide Coordinación.

## 10. Qué se reutiliza del cerebro

Nada que cambie el alcance. CCC-AI tiene dos lecciones: una sobre el coste de los agentes de desarrollo, leída, y otra sobre el BOM en PowerShell, de la que solo se ha visto el título.

## 11. Qué hace falta para pasar a un cliente real

1. Los siete criterios cumplidos y verificados por Calidad.
2. Las condiciones de Seguridad cumplidas y la revisión legal hecha por una persona competente.
3. Una persona elegida y contactada por Javier.
4. Un brief nuevo, o una versión 2 de este, aprobado por Javier.

## 12. Cambios

| Versión | Fecha | Qué cambió | Aprobó |
|---|---|---|---|
| 1 | 2026-12-25 | Versión inicial | Pendiente |
