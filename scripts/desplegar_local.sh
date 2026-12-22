#!/usr/bin/env bash
# Atajo para reconstruir TODO en el clúster kind local (útil tras recrearlo con Terraform).
# Uso:  export POSTGRES_PASSWORD='tu-clave' ; ./scripts/desplegar_local.sh [VERSION]
# Esto es un despliegue MANUAL de apoyo; la automatización real está en .github/workflows.
set -euo pipefail

VERSION="${1:-1.0.0}"
CLUSTER="tareas"
CTX="kind-${CLUSTER}"
: "${POSTGRES_PASSWORD:?Exporta POSTGRES_PASSWORD antes de ejecutar este script}"

k() { kubectl --context "$CTX" "$@"; }

echo "==> Construyendo imagen tareas-api:${VERSION}"
docker build -t "tareas-api:${VERSION}" --build-arg "APP_VERSION=${VERSION}" .

echo "==> Cargando la imagen en el clúster kind"
kind load docker-image "tareas-api:${VERSION}" --name "$CLUSTER"

echo "==> Namespace, ConfigMap y Secret"
k apply -f k8s/00-namespace.yaml -f k8s/10-configmap.yaml
k -n tareas create secret generic postgres-secret \
  --from-literal=POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  --dry-run=client -o yaml | k apply -f -

echo "==> PostgreSQL"
k apply -f k8s/20-postgres-pvc.yaml -f k8s/21-postgres-deployment.yaml -f k8s/22-postgres-service.yaml
k -n tareas rollout status deployment/postgres --timeout=180s

echo "==> API (versión ${VERSION})"
sed "s#image: tareas-api:[^[:space:]]*#image: tareas-api:${VERSION}#" k8s/30-api-deployment.yaml | k apply -f -
k apply -f k8s/31-api-service.yaml
k -n tareas rollout status deployment/api --timeout=180s

echo "Listo. Prueba con: kubectl --context ${CTX} -n tareas port-forward svc/api 8000:80"
