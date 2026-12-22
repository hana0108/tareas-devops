# Sistema de gestión de tareas: API REST con Python, Docker, Kubernetes, Terraform y CI/CD

![CI](https://github.com/hana0108/tareas-devops/actions/workflows/ci.yml/badge.svg)

API REST (FastAPI + PostgreSQL) usada como proyecto de aprendizaje DevOps: se empaqueta en contenedores con Docker,
se despliega en Kubernetes (kind), el clúster local se crea con Terraform y todo el ciclo
(pruebas, imagen, publicación y despliegue) se automatiza con GitHub Actions.

## Arquitectura

```mermaid
flowchart LR
    Dev[Desarrollador] -->|git push| GH[GitHub]
    GH --> CI[GitHub Actions: CI]
    CI -->|publica imagen| GHCR[(GHCR)]
    GHCR -->|imagen sha-xxxxxxx| CD[Runner propio: CD]
    CD -->|kubectl set image| K8S
    subgraph K8S[Clúster kind creado con Terraform]
        SVC[Service api] --> P1[Pod api]
        SVC --> P2[Pod api]
        P1 --> DBS[Service postgres]
        P2 --> DBS
        DBS --> DB[Pod PostgreSQL]
        DB --> PVC[(PersistentVolumeClaim)]
    end
```

| Componente | Tecnología | Carpeta |
|---|---|---|
| API REST | Python 3.13, FastAPI, SQLAlchemy | `app/`, `tests/` |
| Base de datos | PostgreSQL 17 | `docker-compose.yml`, `k8s/` |
| Contenedores | Docker, Docker Compose | `Dockerfile`, `docker-compose.yml` |
| Orquestación | Kubernetes (kind v0.33.0, K8s v1.36) | `k8s/`, `kind/` |
| Infraestructura como código | Terraform + proveedor `tehcyx/kind` | `terraform/` |
| CI/CD | GitHub Actions + GHCR | `.github/workflows/` |

## Requisitos

Windows 11 con WSL2 y Ubuntu 24.04 (o Linux nativo), Docker Desktop, Git, Python 3, kubectl, kind y Terraform.
Comprobación rápida: `./scripts/verificar_entorno.sh`.

## Ejecución rápida con Docker Compose

```bash
cp .env.example .env            # y cambia POSTGRES_PASSWORD
docker compose up -d --build
./scripts/smoke_test.sh         # comprueba la API y la base de datos
# Documentación interactiva: http://localhost:8000/docs
docker compose down             # detiene (los datos se conservan en el volumen)
```

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/tareas` | Crear tarea |
| GET | `/tareas` | Listar tareas |
| GET | `/tareas/{id}` | Consultar una tarea |
| PUT | `/tareas/{id}` | Reemplazar una tarea |
| PATCH | `/tareas/{id}` | Modificar campos |
| DELETE | `/tareas/{id}` | Eliminar una tarea |
| GET | `/salud` | Liveness (el proceso vive) |
| GET | `/listo` | Readiness (la base de datos responde) |
| GET | `/version` | Versión desplegada |

## Pruebas

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && pytest -v
```

## Kubernetes con Terraform

```bash
cd terraform && terraform init && terraform apply        # crea el clúster kind "tareas"
cd .. && export POSTGRES_PASSWORD='una-clave' && ./scripts/desplegar_local.sh 1.0.0
kubectl -n tareas port-forward svc/api 8000:80
```

Terraform gestiona **solo el clúster**. Las aplicaciones se despliegan con manifiestos YAML (`kubectl`),
porque es la herramienta adecuada para ese trabajo.

## Pipeline CI/CD

| Workflow | Dónde corre | Qué hace |
|---|---|---|
| `ci.yml` | Servidores de GitHub | Lint, pytest, validación de Terraform, construcción y publicación de la imagen en GHCR, despliegue de prueba en un kind temporal |
| `cd-local.yml` | Runner propio (mi máquina) | Actualiza el Deployment del clúster local con la imagen publicada, verifica el rollout y revierte si falla |

Rollback: `kubectl -n tareas rollout undo deployment/api`.

## Variables de entorno y secretos

| Variable | Dónde se define | Valor |
|---|---|---|
| `POSTGRES_PASSWORD` | `.env` (Compose) / Secret de Kubernetes | **Nunca se sube al repositorio** |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_HOST`, `POSTGRES_PORT` | `.env` / ConfigMap | Ver `.env.example` y `k8s/10-configmap.yaml` |
| `APP_VERSION` | `--build-arg` en la imagen | Se muestra en `/version` |
| `GITHUB_TOKEN` | Automático en GitHub Actions | Permisos mínimos por job |

## Evidencias de funcionamiento

Capturas y salidas de comandos en [`docs/evidencias/`](docs/evidencias/).

## Problemas encontrados y soluciones

Ver [`docs/problemas-y-soluciones.md`](docs/problemas-y-soluciones.md).

## Reproducir el proyecto desde cero

1. Instalar herramientas (WSL2, Docker Desktop, kubectl, kind, Terraform).
2. `git clone git@github.com:hana0108/tareas-devops.git && cd tareas-devops`
3. Ejecutar las pruebas (sección *Pruebas*).
4. Levantar con Docker Compose (sección *Ejecución rápida*) y ejecutar `./scripts/smoke_test.sh`.
5. Crear el clúster con Terraform y desplegar con `scripts/desplegar_local.sh`.
6. Hacer `git push` y comprobar los workflows en la pestaña *Actions*.
