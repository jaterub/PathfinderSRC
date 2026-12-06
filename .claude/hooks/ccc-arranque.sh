#!/bin/sh
# Hook SessionStart: compara las piezas del proyecto con CCC y muestra solo lo que no esta al dia.
CCC="${CCC_HOME:-$HOME/Documents/Projects/ccc-ai}"
[ -f "$CCC/taller/instalador/ccc_sync.py" ] || { echo "CCC: no encontrado en $CCC (define CCC_HOME)"; exit 0; }
uv run --no-project python "$CCC/taller/instalador/ccc_sync.py" compare --proyecto . | grep -v "^al_dia" || echo "CCC: todas las piezas al dia"
