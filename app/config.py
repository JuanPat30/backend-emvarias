import os
from dotenv import load_dotenv

# Cargar variables desde .env
load_dotenv()

def get_env(key, default=None):
    """Obtiene una variable de entorno y elimina espacios en blanco."""
    val = os.getenv(key, default)
    if val and isinstance(val, str):
        return val.strip()
    return val

class Config:
    """Clase base de configuración."""
    API_TITLE = "Emvarias GeoSpatial Intelligence API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.1"
    
    # Credenciales y Variables Operativas
    GOOGLE_API_KEY = get_env('GOOGLE_MAPS_API_KEY')
    KPI_LATENCY = int(get_env('KPI_MAX_LATENCY_MINUTES', 8))

    # Auth
    JWT_SECRET_KEY = get_env('JWT_SECRET_KEY', 'default_secret_key')
    AUTH_USERNAME = get_env('AUTH_USERNAME', 'admin')
    AUTH_PASSWORD = get_env('AUTH_PASSWORD', 'admin')
    
    if not GOOGLE_API_KEY:
        raise ValueError("No se encontró GOOGLE_MAPS_API_KEY en las variables de entorno.")

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config_by_name = dict(
    dev=DevelopmentConfig,
    development=DevelopmentConfig,
    prod=ProductionConfig
)
