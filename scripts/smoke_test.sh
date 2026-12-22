#!/usr/bin/env bash
# Prueba de humo: comprueba que la API responde y que puede usar la base de datos.
# Uso: ./scripts/smoke_test.sh [URL_BASE]     (por defecto http://localhost:8000)
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"
echo "Probando ${BASE_URL} ..."

curl -fsS "${BASE_URL}/salud"; echo
curl -fsS "${BASE_URL}/listo"; echo
curl -fsS "${BASE_URL}/version"; echo

# Crear, leer y borrar una tarea: demuestra que la API escribe y lee en PostgreSQL.
ID=$(curl -fsS -X POST "${BASE_URL}/tareas" \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"prueba de humo"}' \
  | python3 -c 'import sys, json; print(json.load(sys.stdin)["id"])')
curl -fsS "${BASE_URL}/tareas/${ID}" > /dev/null
curl -fsS -X DELETE "${BASE_URL}/tareas/${ID}" -o /dev/null

echo "OK: la API responde y se comunica con la base de datos."
