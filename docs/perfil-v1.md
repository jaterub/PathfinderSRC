# Perfil del cliente · contrato v1

El perfil es la única entrada de configuración del motor: qué busca un cliente y cómo se puntúan sus ofertas. Es un archivo **JSON** validado por `motor/profile.py`; no hay versión YAML.

- `load_profile(ruta)` lee y valida un `perfil.json`.
- `import_dashboard_profile(contenido)` convierte el `perfil.json` que descarga el dashboard.
- Ejemplos: [demo-01](../clientes/demo-01/perfil.json) (fiscalidad, solo ofertas pegadas a mano) y [demo-02](../clientes/demo-02/perfil.json) (logística, sintético y completo).

El contrato describe reglas; todavía no hay motor que las aplique (P3.1).

## Estructura

El cliente confirma sus respuestas. Los valores del sector los mantiene PathfinderSRC: no se le preguntan ni se le presentan como preferencias suyas.

| Bloque | Contenido | Quién lo aporta |
|---|---|---|
| `candidate` | Competencias, años y puestos anteriores, escritos por el cliente o tomados de su CV | El cliente |
| `preferences` | Objetivo, roles, salario, años máximos, modalidad, ubicaciones | El cliente |
| `skills.target`, `base`, `avoid` | Competencias agrupadas por lo que el cliente quiere hacer con ellas | El cliente |
| `skills.neutral`, `skills.aliases` | Competencias que solo se detectan, y otras formas de escribirlas | Sector |
| `roles` | Vocabulario para reconocer títulos del sector | Sector |
| `scoring` | Pesos, cortes y puntos | Sector, salvo `history.full_weight_since`, que es del cliente. El motor no trae valores por defecto |

### Competencias

| Grupo | Efecto |
|---|---|
| `target` | Suma entera, aunque no esté en el CV: es el rumbo del cliente |
| `base` | Suma multiplicada por `scoring.skills.base_factor` |
| `avoid` | Resta `avoid_penalty` por término, hasta `avoid_max_terms` términos |
| `neutral` | Se detecta y no puntúa |

Una competencia solo puede estar en uno de los tres grupos del cliente. Si además es neutra en su sector, el perfil es válido y manda el grupo que eligió el cliente. `candidate.skills` es otra cosa: lo que el cliente ya sabe hacer, sin valorar si quiere seguir usándolo.

La experiencia escrita por el cliente vale igual que la de un CV: el contrato no exige CV (`candidate.cv` puede ser `null`). Al explicar un resultado hay que citarla como «tu perfil», no como «tu CV».

### Si el sector y el cliente chocan

Manda la respuesta del cliente. Un puesto que está en `target_roles` no se descarta por `roles.knockout` ni por `roles.soft_excluded`.

### Añadir valores del sector después

Un perfil sin `roles`, `scoring`, `skills.neutral` ni `skills.aliases` es válido, pero no puede puntuar. Añadirlos más tarde crea una versión nueva del perfil y no exige que el cliente confirme otra vez, siempre que ninguna de sus respuestas cambie.

### Términos

Son texto literal, nunca expresiones regulares. Se comparan sin mayúsculas ni acentos y por palabras completas. Un `*` final indica prefijo (`logístic*`). Para combinar partes de un título, `sequences` lista alternativas que deben aparecer en ese orden.

## Datos desconocidos

Sí, el perfil admite «desconocido» de forma explícita: es `null`.

| Valor | Significado |
|---|---|
| `null` o campo ausente | Desconocido: nadie lo ha confirmado |
| `[]` | Confirmado que no hay ninguno |
| Valor | Confirmado |

- `unknown_fields()` lista todo lo desconocido.
- `missing_to_score(fuente)` lista lo que impide puntuar ofertas de esa fuente. Con algo pendiente, el motor no debe puntuar ni rellenar huecos.
- El resto de datos desconocidos no bloquea: el perfil es válido y su regla no se aplica.
- Del cliente solo son imprescindibles `skills.target`, `skills.base` y `skills.avoid`. Las tres admiten `[]`.

Excepción: `aliases`, `any_of`, `sequences` y `overrides_family` no son datos del cliente y tienen valor por defecto vacío o `false`.

El perfil guarda datos confirmados. No guarda de dónde salió cada uno, su cita ni su estado: eso pertenece al borrador previo a la confirmación.

## Tabla regla → campo

Reglas de `score_offer` de Profesión en el commit `c6c72a9`. Los valores del piloto no se publican.

Origen de cada valor:

- **Cliente:** lo confirma la persona.
- **Sector:** calibración que prepara PathfinderSRC para una profesión y se copia al perfil. Las de demo-01 y demo-02 son provisionales e inventadas; no se han contrastado con ofertas reales.
- **Motor:** constante igual para todos.

| Regla del motor | Campo del perfil | Origen | Si es desconocido |
|---|---|---|---|
| Peso de competencias, experiencia, parecido y título | `scoring.weights` (suma 100) | Sector | Bloquea |
| **1.** Grupos de competencias con signo | `skills.*`, `scoring.skills.base_factor`, `avoid_penalty`, `avoid_max_terms` | Cliente (`target`, `base`, `avoid`) y sector (`neutral`, sinónimos y puntos) | Bloquea, salvo `neutral` y sinónimos |
| **2.** Mínimo de tecnologías entre las que se reparte | `scoring.skills.min_terms` | Sector | Bloquea |
| **3.** Puntos por años pedidos | `scoring.experience.points_by_years`; un año no listado vale 0. Sin requisito detectado: `unknown_points` | Sector | Bloquea |
| **4.** Años máximos: por encima, descarte directo | `preferences.max_required_years` | Cliente | No se aplica |
| **5.** Dos umbrales de salario: descarte por debajo y puntos extra por encima | `preferences.salary.minimum`, `salary.target`, `scoring.salary_bonus` | Cliente (importes) y sector (puntos) | No se aplica |
| **6.** Familias de roles, en orden de prioridad | `roles.families`. Son objetivo las familias que reconocen algún puesto de `preferences.target_roles` | Sector (familias) y cliente (puestos) | Bloquea si la fuente exige familia y no hay familias. Sin puestos buscados, no se exige |
| Encaje parcial y palabras señal | `roles.partial`, `roles.signals` | Sector | No se aplica |
| **6.** Exclusión dura, y nota fija que recibe | `preferences.excluded_roles`, `scoring.excluded_score` | Cliente (roles) y sector (nota) | No se aplica; la nota fija sí bloquea |
| **6.** Exclusión blanda, que cede ante ciertos términos | `roles.soft_excluded`, `roles.soft_excluded_unless` | Sector | No se aplica |
| Descarte directo por palabras del título, como las de nivel júnior | `roles.knockout` | Sector | No se aplica |
| Puntos por título: completos o parciales | `roles.title_target`, `roles.title_related`, `scoring.title_related_points` | Sector | Bloquea, salvo `title_related` |
| **7.** Corte de lead por fuente | `scoring.sources.<fuente>.lead_from`; el corte de revisar es común: `scoring.review_from` | Sector | Bloquea |
| **7.** Diferencias entre fuentes: exigir familia objetivo y trato del encaje parcial | `require_target_family`, `partial_role` | Sector | Bloquea |
| **8.** Ubicaciones excluidas | `preferences.excluded_locations`, `preferences.locations` | Cliente | No se aplica |
| Modalidades aceptadas: las demás se descartan | `preferences.work_modes` | Cliente | No se aplica |
| **9.** Dos antigüedades: una solo avisa y otra baja un lead a revisar | `scoring.freshness.notice_after_days`, `no_lead_after_days` | Sector | No se aplica |
| **10.** Peso de las decisiones anteriores | `scoring.history.full_weight_since`, `earlier_weight` | Cliente (fecha) y sector (peso) | Todas pesan igual |
| **11.** Condiciones de «a futuro» | `scoring.sources.<fuente>.future`, `scoring.future_triggers` | Sector | Bloquea si la fuente lo activa |
| Años de experiencia sin la palabra «experiencia»: vocabulario del sector | `scoring.experience.domain_terms` | Sector | Solo se usa el vocabulario general |
| Vigencia dudosa: un lead marcado como posiblemente cerrado baja a revisar | Sin campo: igual para todos | Motor | No aplica |

Fuentes admitidas: `manual`, `email` y `api`. Una fuente sin configurar no puntúa; no hereda los cortes de otra.

### Precisiones que debe respetar el motor

- **Ubicaciones:** las excluidas afectan a ofertas presenciales e híbridas, no a las remotas. Si el mismo texto cita una ubicación aceptada, gana la aceptada. La regla no depende de si el cliente acepta trabajo presencial.
- **Años:** «más de N» supera el máximo como N+1, pero puntúa como N.
- **Salario:** solo suma si es un mínimo garantizado, no un tope. El descarte mira el tope publicado. Son euros brutos anuales.
- **A futuro:** además del disparador, siguen fijas en el motor las condiciones de Profesión: título o salario objetivo con competencias detectadas, sin descarte por modalidad, título o salario.
- **Nota al descartar:** un descarte directo nunca queda por encima de `review_from - 1`.

### Fuera del perfil

- **Lógica del motor, igual para todos:** lectura de salarios, años y modalidad en el texto (español e inglés), y normalización de títulos.
- **`nota_antes`:** la fórmula antigua de Profesión no decide nada; no se incluye.
- **Decisiones automáticas posteriores** («descartada por motor»): no son parte de `score_offer`.

## Importar el perfil del dashboard

| `perfil.json` del dashboard | Perfil v1 |
|---|---|
| `objetivo` | `preferences.objective` |
| `salario_min` | `preferences.salary.target` |
| `anos_max` | `preferences.max_required_years` |
| `corte_lead` | `scoring.sources.api.lead_from` |
| `rumbo`, `base`, `resta`, `neutro` | `skills.target`, `base`, `avoid`, `neutral` |

Pese a su nombre, `salario_min` contiene en el generador el salario que da puntos extra, no el que descarta, y `corte_lead` el de la fuente API. Los campos vacíos quedan desconocidos. El dashboard no exporta el resto, así que un perfil importado no puede puntuar hasta completarlo.

## Versiones

- `schema_version` es obligatorio y vale `1`.
- Dentro de v1 solo se añaden campos opcionales cuya ausencia conserva el comportamiento anterior.
- Quitar, renombrar o cambiar el significado de un campo exige `schema_version: 2` y su conversión desde v1.
- Un campo que no está en el contrato es un error, no se ignora.
- Todos los `clientes/demo-*/perfil.json` se validan en las pruebas.
