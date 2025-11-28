# Usar una imagen base oficial de Python ligera
FROM python:3.10-slim

# Establecer variables de entorno para optimizar Python en Docker
# Evita la creación de archivos .pyc
ENV PYTHONDONTWRITEBYTECODE=1
# Asegura que los logs de Python se envíen directamente al terminal (stdout/stderr)
ENV PYTHONUNBUFFERED=1

# Establecer el directorio de trabajo dentro del contenedor
WORKDIR /app

# Instalar dependencias del sistema necesarias
# (gcc y libpq-dev pueden ser necesarios para ciertas librerías geoespaciales como Shapely si no hay wheel binario)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar el archivo de requerimientos primero para aprovechar la caché de Docker
COPY requirements.txt .

# Instalar las dependencias de Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código de la aplicación
COPY . .

# Crear un usuario no-root por seguridad y cambiar a él
RUN useradd -m appuser
USER appuser

# Exponer el puerto definido en la aplicación (5000 por defecto)
EXPOSE 5000

# Comando para ejecutar la aplicación
# Nota: En producción real, se recomendaría usar Gunicorn en lugar de run.py directo
CMD ["python", "run.py"]