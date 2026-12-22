# Imagen base oficial de Python, versión "slim" (más pequeña que la completa).
FROM python:3.13-slim

# Versión de la aplicación; se puede cambiar al construir con --build-arg.
ARG APP_VERSION=1.0.0
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /code

# Primero solo las dependencias: Docker reutiliza esta capa en caché
# mientras requirements.txt no cambie, y las reconstrucciones son rápidas.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código de la aplicación.
COPY app ./app

# Usuario sin privilegios: si alguien vulnera la app, no tendrá permisos de root.
RUN useradd --create-home --uid 10001 appuser
USER 10001

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
