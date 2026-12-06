# infra/arranque

Operativa común de arranque para todos los proyectos. Origen: piloto en Bear, 6-dic-2026.

| Archivo en el proyecto | Qué hace | Cuándo corre |
|---|---|---|
| `.claude/hooks/ccc-arranque.sh` | Compara las piezas de `.claude/piezas.json` con CCC y muestra solo lo que falta o está desfasado | Al abrir Claude Code (`SessionStart`) |
| `.githooks/pre-push` | Pasa `tests/` con uv; si fallan, cancela el push | Antes de cada `git push`, con cualquier CLI |

## Activación (una vez por proyecto y por clon)
1. Bajada: `ccc_sync.py bajada --proyecto <ruta> --piezas infra/arranque --apply`.
2. `git config core.hooksPath .githooks`
3. En `.claude/settings.json`, `hooks.SessionStart` con el comando `sh .claude/hooks/ccc-arranque.sh` (ver `alta-dccc`, paso 5b).
4. Si CCC no está en `~/Documents/Projects/ccc-ai`, definir la variable de entorno `CCC_HOME`.

## Requisitos
- `uv` instalado. Entorno del proyecto solo con `uv add` / `uv run` y `uv.lock`; nada de `pip install`.
- En Windows, PowerShell 7 (ver lección `2026-12-06-bom-powershell`).
