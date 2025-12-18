# Etapa 1: Base (Dependencias comunes)
FROM python:3.11-slim AS base
WORKDIR /app

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instalación de dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Etapa 2: Testing (Ejecución de pruebas unitarias)
FROM base AS test
COPY . .

# Ejecutar pytest pasando variables dummy en línea para evitar SecretsUsedInArgOrEnv
# La key debe empezar con AIza para pasar validación de librería googlemaps
RUN GOOGLE_MAPS_API_KEY=AIzaDummyKeyForTests \
    JWT_SECRET_KEY=dummy_secret_for_tests \
    pytest

# Etapa 3: Release (Imagen final para producción)
FROM base AS release
COPY . .

# Crear usuario no root (seguridad)
RUN useradd -m myuser
USER myuser

EXPOSE 8080

# Comando de inicio
CMD ["gunicorn", "-c", "gunicorn_conf.py", "run:app"]
