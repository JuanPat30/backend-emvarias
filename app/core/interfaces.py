from abc import ABC, abstractmethod

class IGeoService(ABC):
    """
    Interfaz base para todos los servicios geoespaciales.
    Garantiza que cada servicio implemente un método de procesamiento estándar.
    """
    @abstractmethod
    def process(self, data: dict) -> dict:
        pass