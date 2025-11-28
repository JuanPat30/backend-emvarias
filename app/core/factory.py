from app.services.location import LocationEnrichmentService
from app.services.path import PathCorrectionService
from app.services.audit import RouteAuditService
from app.services.visualization import VisualizationLayerService
from app.core.interfaces import IGeoService

class ServiceFactory:
    """
    Patrón Factory para instanciar los servicios de negocio.
    Centraliza la creación de objetos.
    """
    
    @staticmethod
    def get_service(service_type: str) -> IGeoService:
        if service_type == 'enrichment':
            return LocationEnrichmentService()
        elif service_type == 'path_correction':
            return PathCorrectionService()
        elif service_type == 'audit':
            return RouteAuditService()
        elif service_type == 'visualization':
            return VisualizationLayerService()
        else:
            raise ValueError(f"Tipo de servicio '{service_type}' no soportado.")