import os
from dotenv import load_dotenv

# Cargar variables desde .env
load_dotenv()

class Config:
    """Clase base de configuración."""
    API_TITLE = "Emvarias GeoSpatial Intelligence API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.1"
    
    # Credenciales y Variables Operativas
    GOOGLE_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')
    KPI_LATENCY = int(os.getenv('KPI_MAX_LATENCY_MINUTES', 8))

    # Auth
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default_secret_key')
    AUTH_USERNAME = os.getenv('AUTH_USERNAME', 'admin')
    AUTH_PASSWORD = os.getenv('AUTH_PASSWORD', 'admin')
    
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
