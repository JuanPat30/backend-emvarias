import os

# Configuración de Gunicorn para Cloud Run
# Documentación: https://docs.gunicorn.org/en/stable/settings.html

# Puerto: Cloud Run inyecta la variable PORT (default 8080)
port = os.getenv('PORT', '8080')
bind = f"0.0.0.0:{port}"

# Concurrencia
# Para contenedores CPU-bound, workers = 1 es típico en Cloud Run si se escala horizontalmente el contenedor.
# Si hay mucha I/O, se pueden usar threads.
workers = int(os.getenv('GUNICORN_WORKERS', '1'))
threads = int(os.getenv('GUNICORN_THREADS', '8'))

# Timeout
# Cloud Run tiene su propio timeout, pero Gunicorn no debe matar procesos antes.
# 0 deshabilita el timeout de gunicorn para dejar que Cloud Run maneje el ciclo de vida.
timeout = 0

# Logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'
