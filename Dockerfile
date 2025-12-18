FROM python:3.11-slim

WORKDIR /app

# Optimización: Variables de entorno para Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# Asegura que Google Cloud SDK pueda encontrar credenciales si se montan
# NOTA: GOOGLE_APPLICATION_CREDENTIALS debe ser provisto en tiempo de ejecución (runtime)

# Optimización de caché de capas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear usuario no root (seguridad)
RUN useradd -m myuser
USER myuser

EXPOSE 8080

# Comando optimizado para Cloud Run usando archivo de configuración
# Se usa gunicorn_conf.py para gestionar timeouts y workers de forma centralizada
CMD ["gunicorn", "-c", "gunicorn_conf.py", "run:app"]
