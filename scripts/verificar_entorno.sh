#!/usr/bin/env bash
# Comprueba que las herramientas del proyecto están instaladas.
# Ejecutar DENTRO de Ubuntu (WSL):  ./scripts/verificar_entorno.sh
fallos=0

comprobar() {
  local nombre="$1"; shift
  if salida=$("$@" 2>&1); then
    printf '[ OK ] %-12s %s\n' "$nombre" "$(echo "$salida" | head -n 1)"
  else
    printf '[FALTA] %-12s no se pudo ejecutar: %s\n' "$nombre" "$*"
    fallos=$((fallos + 1))
  fi
}

comprobar python  python3 --version
comprobar venv    python3 -c "import venv; print('módulo venv disponible')"
comprobar git     git --version
comprobar docker  docker --version
comprobar compose docker compose version
comprobar daemon  docker info --format 'Docker Engine {{.ServerVersion}} en ejecución'
comprobar kubectl kubectl version --client
comprobar kind    kind version
comprobar terraform terraform version
comprobar curl    curl --version
comprobar jq      jq --version

echo
if [ "$fallos" -eq 0 ]; then
  echo "Todo listo: el entorno está completo."
else
  echo "Faltan $fallos herramienta(s). Revisa el capítulo 2."
  exit 1
fi
