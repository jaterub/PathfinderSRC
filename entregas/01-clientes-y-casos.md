# Clientes inventados y casos de prueba

Todo es inventado: personas, empresas, ofertas y cifras. Los salarios son brutos anuales y **no son referencias de mercado**. Acompaña al [brief](01-brief.md).

## demo-01 · Asesoría fiscal

Lleva años en despachos y quiere pasar al departamento fiscal de una empresa. **Empieza sin saber explicar su objetivo.**

| Dato | Respuesta |
|---|---|
| Objetivo | Al empezar, sin indicar. Tras las preguntas guiadas: «Llevar la fiscalidad de una empresa desde dentro, sin cartera de clientes» |
| Años de experiencia | 7 |
| Puestos que busca | responsable fiscal, tax manager |
| Puestos que no quiere | comercial |
| Competencias que quiere usar | fiscalidad internacional, Impuesto sobre Sociedades, reestructuración societaria, precios de transferencia |
| Las tiene, no son su prioridad | A3 Contabilidad, Aranzadi, Lefebvre, procedimientos tributarios |
| Quiere dejar atrás | declaración de la renta, autónomos |
| Salario mínimo / buscado | 38.000 € / 48.000 € |
| Máximo de años que puede pedir la oferta | 10 |
| Modalidad | Híbrido o remoto |
| Ubicaciones | Madrid. Excluye Barcelona |

**Qué debe demostrar su recorrido**

- Alguien sin objetivo puede completar el perfil sin que la aplicación invente nada.
- El perfil no evalúa hasta estar confirmado.
- Puede dejar el perfil a medias, salir, volver y encontrarlo igual.

| Oferta | Contenido esencial | Resultado esperado | Motivo principal | Decisión en el guion |
|---|---|---|---|---|
| F1 | Responsable fiscal en una empresa industrial. Madrid, híbrido. Pide 5 años, fiscalidad internacional, Impuesto sobre Sociedades y precios de transferencia. 45.000-50.000 € | Encaja | Puesto y competencias buscados; condiciones aceptadas | Ya la he solicitado |
| F2 | Consultor fiscal sénior en un despacho, con cartera de clientes. Madrid, híbrido. Pide 5 años, Impuesto sobre Sociedades y procedimientos tributarios. 42.000-46.000 € | Para revisar | Puesto cercano, pero no el buscado | Más adelante |
| F3 | Asesor fiscal para autónomos y declaración de la renta. Madrid, híbrido. Pide 3 años. 24.000-28.000 € | No encaja con tu perfil | El salario máximo está por debajo de su mínimo | No me interesa |
| F4 | *Tax manager* en inglés. Madrid, híbrido. Pide 6 años, *corporate income tax*, *international tax* y *transfer pricing*. Sin salario | Encaja, con «No consta en la oferta» en salario | Puesto y competencias buscados | Ninguna: queda pendiente |

## demo-02 · Logística

Sabe lo que quiere. Usa el perfil sintético de la [PR 41](https://github.com/jaterub/PathfinderSRC/pull/41) sin cambios. Se resume lo que interviene en los casos.

| Dato | Respuesta |
|---|---|
| Objetivo | Dirigir la planificación logística de una planta industrial |
| Años de experiencia | 8 |
| Puestos que busca | responsable de logística, supply chain manager |
| Competencias que quiere usar | SAP EWM, S&OP, Lean, Six Sigma, previsión de demanda |
| Salario mínimo / buscado | 31.000 € / 44.000 € |
| Máximo de años que puede pedir la oferta | 11 |
| Modalidad | Presencial o híbrido |
| Ubicaciones | Zaragoza y Huesca. Excluye Madrid y Barcelona |

**Qué debe demostrar su recorrido**

- El mismo motor sirve a otro sector sin tocar código.
- Cambiar una condición cambia la recomendación y conserva la decisión.
- No ve nada de demo-01.

| Oferta | Contenido esencial | Resultado esperado | Motivo principal | Decisión en el guion |
|---|---|---|---|---|
| L1 | Responsable de logística en una planta industrial. Zaragoza, presencial. Pide 5 años, SAP EWM, Lean y Six Sigma. 38.000-42.000 € | Encaja | Puesto y competencias buscados; condiciones aceptadas | Me interesa |
| L2 | Responsable de compras. Huesca, híbrido. Pide 5 años, SAP EWM y Excel. 44.000-46.000 € | Para revisar | Puesto cercano a la cadena de suministro | Ninguna: queda pendiente |
| L3 | Jefe de almacén. Barcelona, presencial. Pide 5 años y gestión de inventario. 36.000-40.000 € | No encaja con tu perfil | Ubicación excluida | No me interesa |
| L4 | *Supply chain manager*. Zaragoza. Pide 8 años, S&OP, previsión de demanda y SAP EWM. Sin salario ni modalidad | Encaja, con «No consta en la oferta» en salario y modalidad | Puesto y competencias buscados | Me interesa |

**Cambio de condiciones (C6):** al terminar, sube el salario mínimo a 43.000 €, confirma el perfil y repite las cuatro evaluaciones. L1 pasa a «No encaja con tu perfil», porque ofrece 42.000 € como máximo. L2 y L4 no cambian; L3 ya no encajaba.

## Recuentos esperados en «Mi progreso»

| | demo-01 | demo-02 | demo-02 tras el cambio |
|---|---|---|---|
| Evaluadas | 4 | 4 | 4 |
| Pendientes | 1 | 1 | 1 |
| Decididas | 3 | 3 | 3 |
| Encaja | 2 | 2 | 1 |
| Para revisar | 1 | 1 | 1 |
| No encaja con tu perfil | 1 | 1 | 2 |
| Me interesa | 0 | 2 | 2 |
| Ya la he solicitado | 1 | 0 | 0 |
| Más adelante | 1 | 0 | 0 |
| No me interesa | 1 | 1 | 1 |

## Para Motor

- Los resultados esperados son la intención de producto. Los textos completos de las ofertas, los pesos y los cortes los prepara Motor.
- Si una regla da otro resultado, no se cambia en silencio ni la regla ni la tabla: se trae a Producto con el desglose.
- F4 necesita reconocer los nombres en inglés de las competencias de demo-01.
