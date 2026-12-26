# TrackRadar

## Instrucciones de trabajo de SRC

Lee solo lo que el encargo indique. Si no indica nada:

- [Check canónico de SRC](./CONTEXTO.md#check-canónico): tareas, avance y evidencias de SRC.
- Solo si el encargo delega trabajo o lo retoma de otra sesión: [procedimiento común de Coordinación de CCC](https://github.com/jaterub/CCC-AI/blob/68f0339d254b952cad1cb607b1643a269b5de721/direccion/COORDINACION.md).

[![Documenter · Del anuncio al Radar: mapa visual de las diez etapas](./docs/documenter/portada-radar.svg)](https://jaterub.github.io/PathfinderSRC/documenter/flujo-radar.html)

**Documenter:** mapa de captación, evaluación y decisiones. [Explorar el HTML interactivo](https://jaterub.github.io/PathfinderSRC/documenter/flujo-radar.html) · [Mapa de extracción del motor](./motor/README.md).

## Documenter · recorrido explicado

<details open>
<summary><strong>▶ Ver el flujo del Radar (vista previa desplegable)</strong></summary>
<p>De LinkedIn y Gmail a la puntuación contra el CV y la decisión humana.</p>
<table>
<thead><tr><th>Fase</th><th>Entrada o proceso</th><th>Resultado</th></tr></thead>
<tbody>
<tr><td>1 · Captación</td><td>5 lotes LinkedIn + Gmail</td><td>JSON de capturas, alertas y eventos</td></tr>
<tr><td>2 · Datos</td><td><code>ofertas_raw.csv</code> + descripciones por ID + <code>master_cv.md</code></td><td>Ofertas y perfil preparados para comparar</td></tr>
<tr><td>3 · Motor</td><td><code>score_radar.py</code></td><td>Tecnologías 45 + experiencia 25 + parecido 20 + título V1 10 (salario +10, máximo 100); restricciones posteriores</td></tr>
<tr><td>4 · Panel</td><td><code>radar.csv</code> + <code>metricas.md</code></td><td>Lead / revisar / descartar y tus decisiones <code>ok</code> / <code>razon</code></td></tr>
</tbody>
</table>
<p><strong>Prototipo completo:</strong> <a href="https://jaterub.github.io/PathfinderSRC/documenter/flujo-radar.html">HTML interactivo de Documenter</a> · <a href="./docs/documenter/retrospectiva.xml">Retrospectiva XML</a>.</p>
</details>

> **Alcance de la prueba:** GitHub renderiza el HTML básico del README (tabla y desplegable), pero no ejecuta su CSS ni JavaScript interactivo. La versión interactiva del HTML se abre en GitHub Pages. No hay agente Documenter activado.


## Estructura pública del producto

El código extraído de la aplicación está organizado así:

| Ruta | Contenido |
|---|---|
| [api/](./api/) | API FastAPI: `/health`, `/register`, `/login` y `/me` |
| [migrations/](./migrations/) | Migraciones Alembic; de momento, solo la tabla `users` |
| [motor/](./motor/) | Modelos y validación del perfil, generador del dashboard y mapa de la extracción pendiente |
| [interfaz/](./interfaz/) | Plantilla HTML/CSS/JavaScript del dashboard v4, sin datos incrustados |
| [clientes/demo-01/](./clientes/demo-01/) | CV de demostración sin identificadores directos y alcance del ejemplo |
| [pruebas/](./pruebas/) | API, seguridad, base de datos, perfil, dashboard y privacidad |
| [Contrato técnico](./docs/contrato.md) | Entradas, salidas, privacidad y criterios de extracción |
| [Ingeniería inversa de v4](./docs/ingenieria-inversa-v4.md) | Flujo, dependencias y nota de flexibilidad por cliente |
| [.github/workflows/ci.yml](./.github/workflows/ci.yml) | Pruebas con PostgreSQL 17 y la versión de Python de [.python-version](./.python-version) |

**Estado:** funcionan el registro, el login, la persistencia de usuarios y la validación del perfil; la plantilla y el render del dashboard están extraídos. Pendiente: puntuación de ofertas, uso del perfil por el motor, almacenamiento de perfiles y evaluaciones, conexión de la interfaz con la API, búsquedas y alertas, y despliegue. El avance se consulta en el [check canónico](./CONTEXTO.md#check-canónico). El mapa de Documenter describe el prototipo de origen; sus rutas de datos y código no implican que toda la aplicación esté ya migrada.

Para ejecutar las comprobaciones desde la raíz del repositorio:

```sh
uv run --locked python -m pytest pruebas -q
```

Sin `PATHFINDER_TEST_DB=1` y una base de datos de pruebas, las que necesitan PostgreSQL se omiten; la CI sí las ejecuta.

Los datos de clientes reales permanecen privados. `clientes/ID*/` está ignorado y prohibido en el índice Git por la comprobación de privacidad.

## Backend · Docker Compose

Requisitos: Docker Desktop iniciado con contenedores Linux y Docker Compose con soporte para `--wait`. Ejecuta desde la raíz del repositorio.

Copia `.env.example` a `.env` si todavía no existe y establece `POSTGRES_PASSWORD` con un valor privado. No publiques ni sobrescribas las credenciales existentes.

### Despliegue

```powershell
docker compose build api
docker compose up -d --wait db
docker compose run --rm --no-deps api /app/.venv/bin/alembic upgrade head
docker compose up -d --wait api
```

Detente si falla algún comando. Alembic aplica las migraciones explícitamente; arrancar FastAPI no crea las tablas.

### Verificación

```powershell
(Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -UseBasicParsing).StatusCode
docker compose exec -T api /app/.venv/bin/python -c "from api.database import get_engine; from sqlalchemy import text; c = get_engine().connect(); print(c.execute(text('SELECT COUNT(*) FROM users')).scalar()); c.close()"
```

Se espera HTTP 200 y un recuento de usuarios (0 en una base recién migrada). `/health` no consulta PostgreSQL: la segunda comprobación valida la conexión y la tabla.

Swagger: [http://localhost:8000/docs](http://localhost:8000/docs). En Docker Desktop, consulta **Containers → Logs / Terminal** y **Volumes**. Dentro de PostgreSQL, `psql -U pathfinder -d pathfinder` y `\dt` permiten comprobar las tablas; `\q` sale.

### Red y persistencia

- Windows: API en `127.0.0.1:8000`, PostgreSQL en `127.0.0.1:5433`.
- Entre contenedores: la API utiliza `db:5432`, no `localhost`.
- El volumen `postgres_data` conserva los datos al recrear contenedores y con `docker compose down` sin `--volumes`. Cambiar la contraseña en `.env` no actualiza automáticamente una base ya inicializada.
- Para un piloto desde cero sin afectar al original, usa un nombre de proyecto distinto (`-p`) y una copia temporal completa de `compose.yml` sin ambos bloques `ports`. Usa esa copia con `-f` y `--project-directory` apuntando a la raíz en **todos** los comandos. Verifica con `config` que no publica puertos (no muestres la configuración que contiene secretos). Repite el despliegue y verifica HTTP desde el interior de la API y la consulta SQL. Retira solo el piloto con `down --volumes`, su etiqueta de imagen y el YAML temporal. Nunca borres el volumen habitual.

## Autenticacion

- `POST /register`: registro de usuarios.
- `POST /login`: emision de JWT.
- `GET /me`: acceso protegido mediante Bearer Token.
- Passwords: Argon2id y validacion con zxcvbn.
- Caducidad JWT: 15 minutos por defecto, configurable entre 1 y 60 mediante `TOKEN_EXPIRATION_MINUTES`.

### Secretos

Para Docker, generar una clave independiente si el archivo no existe:

    uv run --locked python -c "import secrets; from pathlib import Path; Path('.env.jwt-secret').open('x').write(secrets.token_urlsafe(32))"

En desarrollo local, configurar `JWT_SECRET` en `.env` con una clave aleatoria independiente.

Docker Compose monta `.env.jwt-secret` en `/run/secrets/jwt_secret`.
Nunca publicar estos archivos ni las claves.

Reconstruir la API:

    docker compose up -d --build --wait api

Desde Swagger, registrar un usuario, iniciar sesion, introducir el token en Authorize y ejecutar `/me`.

Validacion automatizada:

    uv run --locked python -m pytest pruebas -q

Pendientes de produccion: HTTPS, limitacion de intentos, recuperacion de acceso,
revocacion de sesiones, rotacion de claves,
deteccion de contrasenas comprometidas y permisos restrictivos de secretos.
